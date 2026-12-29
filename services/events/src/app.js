const { makeApp } = require('../../../shared/http');
module.exports = makeApp({
  name: 'events', internal: require('./routes/internal'), prefix: '/api/events',
  router: require('./routes/events'), specification: require('../openapi.json')
});
