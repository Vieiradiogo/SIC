#!/bin/sh
# Liga a aplicação em Docker Swarm num só computador. Pode ser repetido sem perder dados.
set -eu
cd "$(dirname "$0")/.."
[ -f .env ] || { echo 'Falta o ficheiro .env. Executar: python3 scripts/configure.py'; exit 1; }
. ./.env
export REGISTRY=local TAG=v1

echo '1/5 Parar a versão Compose (usa a mesma porta; os dados ficam guardados)'
docker compose stop

echo '2/5 Ativar o modo Swarm'
[ "$(docker info --format '{{.Swarm.LocalNodeState}}')" = active ] || docker swarm init >/dev/null

echo '3/5 Construir as imagens'
sh scripts/images.sh

echo '4/5 Guardar os segredos e lançar os serviços'
segredo() {
  docker secret inspect "$1" >/dev/null 2>&1 || printf %s "$2" | docker secret create "$1" - >/dev/null
}
for svc in users events registrations; do
  segredo "campus_${svc}_mongo_url" "mongodb://mongo1,mongo2,mongo3/campus_$svc?replicaSet=rs0"
done
segredo campus_users_jwt_secret "$JWT_SECRET"
segredo campus_postgres_password "$POSTGRES_PASSWORD"
# Dois endereços: a aplicação usa sempre o que aceita escritas.
segredo campus_notifications_database_url "postgresql+psycopg://campus:$POSTGRES_PASSWORD@/notifications?host=postgres1:5432&host=postgres2:5432&target_session_attrs=read-write&connect_timeout=3"
docker stack deploy --detach=true --resolve-image never -c stack.yml -c stack.local.yml campus

echo '5/5 Juntar os três MongoDB e esperar que tudo fique pronto'
juntar='try { rs.status().ok } catch (e) { rs.initiate({_id: "rs0", members: [
  {_id: 0, host: "mongo1:27017"}, {_id: 1, host: "mongo2:27017"}, {_id: 2, host: "mongo3:27017"}]}).ok }'
prontos() {
  id=$(docker ps -q -f label=com.docker.swarm.service.name=campus_mongo1)
  [ -n "$id" ] && docker exec "$id" mongosh --quiet --eval "$juntar" >/dev/null 2>&1 &&
    ! docker stack services campus --format '{{.Replicas}}' | grep -qvE '^([0-9]+)/\1( |$)'
}
tentativas=60
until prontos; do
  tentativas=$((tentativas - 1))
  if [ "$tentativas" -eq 0 ]; then
    echo 'Há serviços por arrancar. Ver: docker service ps --no-trunc <serviço>'
    docker stack services campus
    exit 1
  fi
  sleep 3
done
docker stack services campus --format 'table {{.Name}}\t{{.Replicas}}'
echo 'Pronto: http://127.0.0.1:8080/api/events/docs/'
