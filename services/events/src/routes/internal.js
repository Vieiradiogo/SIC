const router = require('express').Router();
const service = require('../services/events');
router.put('/:id/seats/:key', async (req,res) => {
  res.json({title: await service.reserve(req.params.id,req.params.key)});
});
router.delete('/:id/seats/:key', async (req,res) => {
  await service.release(req.params.id,req.params.key);
  res.status(204).end();
});
router.get('/links/:id', async (req,res) => {
  const exists = await require('../services/events').hasLinks(req.params.id);
  res.json({exists:!!exists});
});
module.exports = router;
