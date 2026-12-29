const { makeApp } = require('../../../shared/http');
module.exports = makeApp({
  name: 'users', prefix: '/api/users',
  router: require('./routes/users'), specification: require('../openapi.json')
});
