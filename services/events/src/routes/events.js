const router = require('express').Router();
const c = require('../controllers/events');
router.post('/graphql', require('../controllers/graphql'));
router.get('/', c.list);

router.get('/:id', c.get);
router.use(require('../../../../shared/client').authenticate);
router.post('/', c.create);
router.patch('/:id', c.update);
router.delete('/:id', c.remove);
module.exports = router;
