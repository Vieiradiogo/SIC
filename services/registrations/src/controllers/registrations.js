const service = require('../services/registrations');
const { pickBody } = require('../../../../shared/http');

module.exports = {
  list: async (req, res) => res.json(await service.list(req.user._id)),
  get: async (req, res) => {
    const item = await service.get(req.user._id, req.params.id);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.json(item);
  },
  create: async (req, res) => {
    const item = await service.create(req.user, pickBody(req.body, ['eventId']).eventId);
    res.location(`/api/registrations/${item._id}`).status(item.status === 'pending' ? 202 : 201).json(item);
  },
  update: async (req, res) => {
    const item = await service.update(req.user._id, req.params.id, pickBody(req.body, ['status']).status);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.json(item);
  },
  remove: async (req, res) => {
    const item = await service.remove(req.user._id, req.params.id);
    if (!item) return res.status(404).json({ error: 'Registo não encontrado.' });
    res.status(204).end();
  }
};
