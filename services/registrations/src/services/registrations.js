const Model = require('../models/registrations');
const {call,fail} = require('../../../../shared/client');
const later = () => new Date(Date.now()+15000);
const seat = item => '/internal/' + item.eventId + '/seats/' + item._id;
async function reconcile(item) {
  const {_id,status} = item;
  let message, next;
  if (status === 'pending') {
    try {
      const {title} = await call('events',seat(item),{method:'PUT'});
      next = 'confirmed';
      message = 'Inscrição confirmada em ' + title;
    } catch (e) {
      // Uma resposta perdida pode esconder uma reserva realizada. Repetir com a mesma chave.
      if (e.status === 503) return item;
      if ([404,409].includes(e.status)) await Model.deleteOne({_id,status});
      throw e;
    }
  } else {
    await call('events',seat(item),{method:'DELETE'});
    next = 'cancelled';
    message = 'Inscrição cancelada no evento ' + item.eventId;
  }
  // O novo estado e a mensagem para entrega ficam no mesmo documento.
  return Model.findOneAndUpdate({_id,status},{$set:{status:next,retryAt:new Date()},$push:{outbox:{status:next,message}}},{returnDocument:'after'});
}
async function recover() {
  for (let i=0;i<30;i++) {
    const item = await Model.findOneAndUpdate({retryAt:{$lte:new Date()}},{retryAt:later()},{sort:{retryAt:1},returnDocument:'after'});
    if (!item) break;
    try {
      if (['pending','cancelling'].includes(item.status)) await reconcile(item);
      else {
        const notice = item.outbox[0];
        await call('notifications','/internal/inbox',{method:'POST',headers:{'content-type':'application/json'},
          body:JSON.stringify({owner:item.userId,registration_id:item._id,recipient:item.recipient,message:notice.message,status:notice.status})});
        await Model.updateOne({_id:item._id,status:item.status,'outbox.0.status':notice.status},
          {$pop:{outbox:-1},...(item.outbox.length>1 ? {$set:{retryAt:new Date()}} : {$unset:{retryAt:1}})});
      }
    } catch(e) { console.warn(JSON.stringify({registration:item._id,error:e.message})); }
  }
}
module.exports = {
  hasLinks: userId => Model.exists({userId}),
  recover,
  list: userId => Model.find({userId}).sort({createdAt:-1}).limit(100).lean(),
  get: (userId,_id) => Model.findOne({userId,_id}).lean(),
  async create(user,eventId) {
    if (typeof eventId !== 'string' || !/^[a-f\d]{24}$/i.test(eventId)) throw fail(400,'Evento inválido.');
    const item = await Model.create({userId:user._id,eventId,recipient:user.email,retryAt:later()});
    return reconcile(item);
  },
  async update(userId,_id,status) {
    if (status !== 'cancelled') throw fail(400,'Só é possível cancelar.');
    const item = await Model.findOneAndUpdate({userId,_id,status:'confirmed'},
      {status:'cancelling',retryAt:later()},{returnDocument:'after'});
    if (item) return reconcile(item);
    const current = await Model.findOne({userId,_id});
    if (current && current.status !== 'cancelled') throw fail(409,'A processar. Tente novamente dentro de alguns segundos.');
    return current;
  },
  async remove(userId,_id) {
    const item = await Model.findOneAndDelete({userId,_id,status:'cancelled',outbox:{$size:0}});
    if (!item && await Model.exists({userId,_id})) throw fail(409,'Cancele e aguarde a entrega da notificação.');
    return item;
  }
};
