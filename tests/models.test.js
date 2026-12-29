const test = require('node:test');
const assert = require('node:assert/strict');
const { pickBody } = require('../shared/http');
const User = require('../services/users/src/models/users');
const Event = require('../services/events/src/models/events');
const Registration = require('../services/registrations/src/models/registrations');
test('Recusa operadores MongoDB e campos não autorizados na entrada', () => {
  assert.throws(() => pickBody({ $set: { role: 'admin' } }, ['name']), /Campos não permitidos/);
  assert.throws(() => pickBody([], ['name']), /objeto JSON/);
  assert.throws(() => pickBody({}, ['name']), /vazio/);
});
test('Email inválido não passa a validação de utilizador', () => {
  assert.ok(new User({ name: 'Pessoa Exemplo', email: 'sem-arroba' }).validateSync());
  const longo = new User({ name: 'Pessoa Exemplo', email: 'a'.repeat(250) + '@example.test', passwordHash: 'x' });
  assert.ok(longo.validateSync().errors.email);
});
test('Capacidade deve ser inteira e positiva; data deve ser válida', () => {
  const base = { owner:'507f1f77bcf86cd799439011', title: 'Evento', startsAt: '2027-01-15', capacity: 10, location: 'Sala 1' };
  assert.equal(new Event(base).validateSync(), undefined);
  for (const bad of [{ capacity: 0 }, { capacity: 1.5 }, { startsAt: 'ontem' }])
    assert.ok(new Event({ ...base, ...bad }).validateSync());
});
test('Inscrições começam pendentes e recusam identificadores malformados', () => {
  const valid = new Registration({ userId: '507f1f77bcf86cd799439011', eventId: '507f1f77bcf86cd799439012' });
  assert.equal(valid.status, 'pending');
  assert.equal(valid.validateSync(), undefined);
  assert.ok(new Registration({ userId: 'x', eventId: 'y' }).validateSync());
});
