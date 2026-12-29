const router = require('express').Router();
router.get('/links/:id', async (req,res) => {
  const exists = await require('../services/registrations').hasLinks(req.params.id);
  res.json({exists:!!exists});
});
module.exports = router;
