const Model = require('../models/events');
const {fail} = require('../../../../shared/client');
const count = {$size:{$ifNull:['$seats',[]]}};
function view(item) {
  if (!item) return null;
  const {seats = [], ...data} = item;
  return {...data,available:data.capacity - seats.length};
}
async function change(owner,id,filter,data) {
  const match = {_id:id,owner,...filter};
  const item = data ? await Model.findOneAndUpdate(match,data,{returnDocument:'after',runValidators:true}).lean()
                    : await Model.findOneAndDelete(match).lean();
  if (!item && await Model.exists({_id:id,owner})) throw fail(409,'Existem vagas reservadas.');
  return view(item);
}
module.exports = {
  hasLinks: owner => Model.exists({owner}),
  list: async () => (await Model.find().sort({startsAt:1}).limit(100).lean()).map(view),
  get: async id => view(await Model.findById(id).lean()),
  create: async (owner,data) => view((await Model.create({...data,owner})).toObject()),
  update(owner,id,data) {
    if ('capacity' in data && !Number.isInteger(data.capacity)) throw fail(400,'Capacidade inválida.');
    return change(owner,id,'capacity' in data ? {$expr:{$lte:[count,data.capacity]}} : {},data);
  },
  remove: (owner,id) => change(owner,id,{$expr:{$eq:[count,0]}}),
  async reserve(id,key) {
    const item = await Model.findOneAndUpdate({_id:id,$or:[
      {seats:key}, {startsAt:{$gt:new Date()}, $expr:{$lt:[count,'$capacity']}}
    ]},{$addToSet:{seats:key}},{returnDocument:'after'});
    if (item) return item.title;
    if (!await Model.exists({_id:id})) throw fail(404,'Evento inexistente.');
    throw fail(409,'Evento iniciado ou esgotado.');
  },
  release: (id,key) => Model.updateOne({_id:id},{$pull:{seats:key}})
};
