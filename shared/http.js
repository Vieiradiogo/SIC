const express = require('express');
const mongoose = require('mongoose');
function makeApp({ name, prefix, router, internal, specification }) {
  const app = express();
  app.disable('x-powered-by');
  app.use(express.json({ limit: '100kb' }));
  app.use((req, res, next) => {
    const started = Date.now();
    const path = req.path;
    res.on('finish', () => console.log(JSON.stringify({ service: name, method: req.method,
      path, status: res.statusCode, durationMs: Date.now() - started })));
    next();
  });
  app.get(`${prefix}/health`, (_req, res) => {
    const ready = mongoose.connection.readyState === 1;
    res.status(ready ? 200 : 503).json({ service: name, status: ready ? 'ok' : 'unavailable' });
  });
  app.get(`${prefix}/openapi.json`, (_req, res) => res.json(specification));
  const swagger = require('swagger-ui-express');
  app.use(prefix + '/docs', swagger.serve, swagger.setup(specification));
  if (internal) app.use('/internal', internal);
  app.use(prefix, router);
  app.use((_req, res) => res.status(404).json({ error: 'Recurso não encontrado.' }));
  app.use((err, _req, res, _next) => {
    if (err.type === 'entity.parse.failed') return res.status(400).json({ error: 'JSON inválido.' });
    if (err.type === 'entity.too.large') return res.status(413).json({ error: 'Pedido demasiado grande.' });
    if (err.code === 11000) return res.status(409).json({ error: 'Já existe um registo com estes dados únicos.' });
    if (err.name === 'ValidationError' || err.name === 'CastError' || err.status === 400)
      return res.status(400).json({ error: err.message });
    if (err.status >= 400 && err.status <= 599) return res.status(err.status).json({error:err.message});
    console.error(JSON.stringify({ service: name, error: err.message }));
    res.status(500).json({ error: 'Erro interno do serviço.' });
  });
  return app;
}
function pickBody(body, allowed) {
  if (!body || Array.isArray(body) || typeof body !== 'object')
    throw Object.assign(new Error('O corpo deve ser um objeto JSON.'), { status: 400 });
  const invalid = Object.keys(body).filter(k => !allowed.includes(k));
  if (invalid.length) throw Object.assign(new Error(`Campos não permitidos: ${invalid.join(', ')}`), { status: 400 });
  if (!Object.keys(body).length) throw Object.assign(new Error('O corpo não pode estar vazio.'), { status: 400 });
  return body;
}
module.exports = { makeApp, pickBody };
