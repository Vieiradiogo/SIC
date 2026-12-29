# CampusEventos

Aplicação para publicar eventos académicos, reservar lugares e receber avisos. Cada evento tem um número limitado de vagas e a aplicação garante que a última vaga nunca é atribuída a duas pessoas.

É uma API feita com microserviços, sem interface gráfica própria. Usa-se pelas páginas Swagger, no browser, ou pelo Postman.

Projeto da unidade curricular Serviços e Interfaces para a Cloud · ESMAD · 2026/27

## Como está organizado

| Serviço | O que faz | Tecnologias |
|---|---|---|
| Utilizadores | Contas, login com JWT e perfil | Node.js, Express, MongoDB |
| Eventos | Eventos e vagas, em REST e GraphQL | Node.js, Express, MongoDB |
| Inscrições | Reservar e cancelar lugares | Node.js, Express, MongoDB |
| Notificações | Avisos de cada utilizador | Python, FastAPI, PostgreSQL |

O NGINX é o ponto de entrada único e encaminha cada pedido para o serviço certo.

```mermaid
flowchart LR
  C[Cliente] --> G[NGINX]
  G --> U[Utilizadores]
  G --> E[Eventos]
  G --> R[Inscrições]
  G --> N[Notificações]
  E -->|Identidade| U
  R -->|Identidade| U
  N -->|Identidade| U
  U -->|Verificar relações| E
  U -->|Verificar relações| R
  R -->|Reservar ou libertar| E
  R -.->|Enviar aviso| N
  U --> DU[(MongoDB)]
  E --> DE[(MongoDB)]
  R --> DR[(MongoDB)]
  N --> DN[(PostgreSQL)]
```

## Pôr a funcionar

É preciso ter o [Docker Desktop](https://www.docker.com/products/docker-desktop/) aberto e o Python 3 instalado. A porta 8080 tem de estar livre.

**1. Obter o projeto**

```sh
git clone https://github.com/Vieiradiogo/SIC.git
cd SIC
```

**2. Criar as palavras-passe locais.** Só na primeira vez. O comando cria o ficheiro `.env`, que não deve ser partilhado.

```sh
python3 scripts/configure.py
```

**3. Ligar a aplicação.** A primeira vez demora mais, porque descarrega e constrói as imagens.

```sh
docker compose up -d --build
```

**4. Confirmar que está tudo a correr**

```sh
docker compose ps
```

Para desligar sem perder os dados, usar `docker compose down`. Se algo falhar, consultar `docker compose logs --tail=80`.

## Usar no browser

Cada serviço tem uma página Swagger onde é possível ver e experimentar todas as operações.

| Serviço | Página |
|---|---|
| Utilizadores | http://127.0.0.1:8080/api/users/docs/ |
| Eventos | http://127.0.0.1:8080/api/events/docs/ |
| Inscrições | http://127.0.0.1:8080/api/registrations/docs/ |
| Notificações | http://127.0.0.1:8080/api/notifications/docs |

Para experimentar uma operação, abrir a linha, escolher **Try it out** e depois **Execute**.

1. **Criar conta:** em Utilizadores, `POST /api/users`.
2. **Entrar:** `POST /api/users/login`. Copiar o `token` da resposta, que é válido durante uma hora.
3. **Autorizar:** nas páginas dos outros serviços, escolher **Authorize** e colar o token.
4. **Criar um evento:** em Eventos, `POST /api/events`. Copiar o `_id` da resposta.
5. **Fazer a inscrição:** em Inscrições, `POST /api/registrations`, com o `_id` do evento em `eventId`.
6. **Ver o aviso:** em Notificações, `GET /api/notifications`. Pode demorar alguns segundos a aparecer.
7. **Cancelar:** em Inscrições, `PATCH /api/registrations/{id}` com `{"status": "cancelled"}`. A vaga volta a ficar livre.

## Usar no Postman

Importar o ficheiro [docs/postman.json](docs/postman.json) e correr os pedidos pela ordem em que aparecem. O token e os identificadores são guardados automaticamente e os dados de teste são eliminados no fim.

## Consultar por GraphQL

O serviço de Eventos também aceita consultas GraphQL, em que o cliente escolhe os campos que quer receber.

```sh
curl http://127.0.0.1:8080/api/events/graphql \
  -H 'Content-Type: application/json' \
  -d '{"query":"{ events { id title startsAt available } }"}'
```

## Correr em Docker Swarm

No Swarm há duas réplicas de cada serviço e do NGINX, três MongoDB e dois PostgreSQL. Se uma réplica falhar, a outra responde e o Swarm cria uma substituta. Em macOS ou Linux, depois de criar o `.env`:

```sh
sh scripts/swarm.sh
```

O comando desliga a versão anterior sem apagar os dados, ativa o modo Swarm no Docker e liga tudo. As bases de dados do Swarm são separadas e começam vazias. A porta 8080 fica acessível na rede local, por isso convém usar uma rede de confiança.

**Ver as réplicas**

```sh
docker stack services campus
```

**Aumentar e reduzir a escala**

```sh
docker service scale campus_events=3
docker service scale campus_events=2
```

**Simular a falha de um serviço.** O primeiro comando termina uma réplica de Eventos e o segundo mostra a substituta.

```sh
docker kill $(docker ps -q -f name=campus_events | head -1)
docker service ps campus_events
```

**Trocar o PostgreSQL principal.** O MongoDB recupera sozinho, mas no PostgreSQL a troca é manual. Com o `postgres1` como principal, desligá-lo, promover a cópia e voltar a ligá-lo como cópia. Fazer os três passos seguidos.

```sh
docker service scale campus_postgres1=0
docker exec $(docker ps -q -f name=campus_postgres2) psql -U campus -d notifications -c 'select pg_promote()'
docker service scale campus_postgres1=1
```

**Voltar à versão normal.** Os dados do Swarm ficam guardados. Esperar alguns segundos entre os dois comandos.

```sh
docker stack rm campus
docker compose up -d
```

Com um só computador, a aplicação para se ele se desligar. Num cluster com várias máquinas usa-se apenas o `stack.yml`, com as imagens publicadas num registo (`scripts/images.sh --push`), os segredos criados no Swarm e bases de dados replicadas externas.

## Testes

Com a aplicação ligada, este teste faz o percurso completo, incluindo a disputa da última vaga.

```sh
python3 tests/smoke.py --base-url http://127.0.0.1:8080
```

Testes dos modelos e das notificações, com Node.js 22 e Python 3.12 ou superiores:

```sh
npm ci --ignore-scripts
npm test
python3 -m venv .venv
.venv/bin/python -m pip install -r services/notifications/requirements-dev.txt
.venv/bin/python -m pytest -q tests/notifications_test.py
```

## Pastas

| Pasta ou ficheiro | Conteúdo |
|---|---|
| `services/` | Código dos quatro serviços, em rotas, controladores, serviços e modelos |
| `gateway/` | Configuração do NGINX |
| `shared/` | Código comum aos serviços Node.js |
| `scripts/` | Comandos de apoio |
| `tests/` | Testes |
| `docs/postman.json` | Coleção Postman |
| `compose.yaml` | Versão normal, com Docker Compose |
| `stack.yml` e `stack.local.yml` | Versão Docker Swarm |
