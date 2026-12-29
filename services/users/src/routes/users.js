const router = require('express').Router();
const c = require('../controllers/users');
const service = require('../services/users');
router.post('/', c.create);
router.post('/login', c.login);
router.use(async (req, res, next) => {
  req.user = await service.current(req.get('authorization'));
  next();
});
router.get('/me', (req,res) => res.json(req.user));
router.get('/', c.list);
router.param('id', (req,res,next,id) => {
  if (id !== String(req.user._id)) return res.status(403).json({error:'Perfil privado.'});
  next();
});
router.get('/:id', c.get);
router.patch('/:id', c.update);
router.delete('/:id', c.remove);
module.exports = router;
