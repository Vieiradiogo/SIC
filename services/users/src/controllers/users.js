const service = require('../services/users');
const { pickBody } = require('../../../../shared/http');
const fields = ["name", "email"];
module.exports = {
  list: async (req, res) => res.json([req.user]),
  login: async (req, res) => res.json(await service.login(pickBody(req.body, ['email','password']))),
  get: async (req, res) => {
    const item = await service.get(req.params.id);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.json(item);
  },
  create: async (req, res) => {
    const item = await service.create(pickBody(req.body, [...fields,'password']));
    res.location(`/api/users/${item._id}`).status(201).json(item);
  },
  update: async (req, res) => {
    const item = await service.update(req.params.id, pickBody(req.body, fields));
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.json(item);
  },
  remove: async (req, res) => {
    const item = await service.remove(req.params.id);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.status(204).end();
  }
};
