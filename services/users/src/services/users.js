const Model = require('../models/users');
const jwt = require('jsonwebtoken');
const crypto = require('node:crypto');
const derive = require('node:util').promisify(crypto.scrypt);
const {fail,call} = require('../../../../shared/client');
const secret = require('../../../../shared/config')('JWT_SECRET');
if (!secret || secret.length < 32) throw Error('Defina JWT_SECRET com pelo menos 32 caracteres.');
const issuer = 'campus-users';
const invalid = () => fail(401, 'Credenciais inválidas ou expiradas.');
module.exports = {
  get: id => Model.findById(id).lean(),
  async create({name,email,password}) {
    if (typeof password !== 'string' || password.length < 10 || password.length > 128)
      throw fail(400,'Use entre 10 e 128 caracteres na palavra-passe.');
    const salt = crypto.randomBytes(16).toString('hex');
    const key = await derive(password, salt, 64);
    const user = await Model.create({name,email,passwordHash:salt + ':' + key.toString('hex')});
    return Model.findById(user._id).lean();
  },
  async login({email,password}) {
    if (typeof email !== 'string' || typeof password !== 'string' || password.length > 128) throw invalid();
    const user = await Model.findOne({email:email.trim().toLowerCase()}).select('+passwordHash');
    const [salt,hash] = (user?.passwordHash || 'unused:').split(':');
    const key = await derive(password, salt, 64);
    if (!hash || !crypto.timingSafeEqual(key,Buffer.from(hash,'hex'))) throw invalid();
    return {token:jwt.sign({},secret,{subject:String(user._id),issuer,expiresIn:'1h'})};
  },
  async current(header) {
    let payload;
    try {
      payload = jwt.verify(/^Bearer (\S+)$/i.exec(header)[1],secret,{issuer,algorithms:['HS256']});
    } catch { throw invalid(); }
    const user = await Model.findById(payload.sub).lean();
    if (!user) throw invalid();
    return user;
  },
  update: (id,data) => Model.findByIdAndUpdate(id,data,{returnDocument:'after',runValidators:true}),
  async remove(id) {
    const refs = await Promise.all(['events','registrations'].map(s=>call(s,'/internal/links/'+id)));
    if (refs.some(r=>r.exists)) throw fail(409,'Remova os seus eventos e inscrições antes de eliminar a conta.');
    return Model.findByIdAndDelete(id);
  }
};
