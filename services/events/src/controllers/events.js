const service = require('../services/events');
const { pickBody } = require('../../../../shared/http');
const fields = ["title", "startsAt", "capacity", "location"];
module.exports = {
  list: async (_req, res) => res.json(await service.list()),
  get: async (req, res) => {
    const item = await service.get(req.params.id);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.json(item);
  },
  create: async (req, res) => {
    const item = await service.create(req.user._id, pickBody(req.body, fields));
    res.location(`/api/events/${item._id}`).status(201).json(item);
  },
  update: async (req, res) => {
    const item = await service.update(req.user._id, req.params.id, pickBody(req.body, fields));
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.json(item);
  },
  remove: async (req, res) => {
    const item = await service.remove(req.user._id, req.params.id);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.status(204).end();
  }
};
