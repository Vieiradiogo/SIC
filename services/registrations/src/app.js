const { makeApp } = require('../../../shared/http');
module.exports = makeApp({
  name: 'registrations', internal: require('./routes/internal'), prefix: '/api/registrations',
  router: require('./routes/registrations'), specification: require('../openapi.json')
});
