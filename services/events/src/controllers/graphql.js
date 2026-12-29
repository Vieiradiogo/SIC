const {buildSchema,graphql} = require('graphql');
const service = require('../services/events');
const schema = buildSchema(`
  type Event { id: ID!, title: String!, startsAt: String!, location: String!, capacity: Int!, available: Int! }
  type Query { events: [Event!]!, event(id: ID!): Event }
`);
const format = item => item && ({...item,id:String(item._id),startsAt:item.startsAt.toISOString()});
const rootValue = {
  events: async () => (await service.list()).map(format),
  event: async ({id}) => format(await service.get(id))
};
module.exports = async (req,res) => {
  const {query,variables,operationName} = req.body || {};
  if (typeof query !== 'string' || query.length > 2000) return res.status(400).json({error:'Query inválida.'});
  const result = await graphql({schema,source:query,rootValue,variableValues:variables,operationName});
  res.status(result.errors && !('data' in result) ? 400 : 200).json(result);
};
