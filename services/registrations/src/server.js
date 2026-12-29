const mongoose = require('mongoose');
const app = require('./app');
async function start() {
  const uri = require('../../../shared/config')('MONGO_URL');
  if (!uri) throw new Error('Defina MONGO_URL. Consulte o README.');
  await mongoose.connect(uri, { serverSelectionTimeoutMS: 5000 });
  await mongoose.model('Registration').init();
  const recover = require('./services/registrations').recover;
  setInterval(() => recover().catch(e => console.warn(e.message)), 5000).unref();
  const server = app.listen(Number(process.env.PORT || 3000), process.env.HOST || '127.0.0.1', () =>
    console.log('registrations: pronto'));
  const stop = () => server.close(async () => { await mongoose.disconnect(); process.exit(0); });
  process.on('SIGTERM', stop); process.on('SIGINT', stop);
}
start().catch(err => { console.error(err.message); process.exit(1); });
