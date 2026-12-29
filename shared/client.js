const fail = (status, message) => Object.assign(new Error(message), { status });
async function call(service, path, options = {}) {
  const base = process.env[service.toUpperCase() + '_URL'] || 'http://' + service + ':3000';
  try {
    const response = await fetch(base + path, {signal: AbortSignal.timeout(2500), ...options});
    const body = response.status === 204 ? null : await response.json();
    if (!response.ok) throw fail(response.status, body.error || 'Pedido recusado.');
    return body;
  } catch (err) {
    if (err.status && err.status < 500) throw err;
    throw fail(503, 'Serviço indisponível: ' + service);
  }
}
async function authenticate(req, res, next) {
  req.user = await call('users', '/api/users/me', {headers:{authorization:req.get('authorization') || ''}});
  next();
}
module.exports = {call, fail, authenticate};
