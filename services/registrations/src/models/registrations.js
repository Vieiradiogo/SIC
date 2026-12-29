const mongoose = require('mongoose');
const schema = new mongoose.Schema({
  userId: { type: mongoose.Schema.Types.ObjectId, required: true },
  eventId: { type: mongoose.Schema.Types.ObjectId, required: true },
  recipient: String,
  outbox: [{_id:false,status:String,message:String}],
  retryAt: Date,
  status: { type: String, enum: ['pending', 'confirmed', 'cancelling', 'cancelled'], default: 'pending' }
}, { timestamps: true, versionKey: false });
schema.index({ userId: 1, eventId: 1 }, { unique: true });
module.exports = mongoose.model('Registration', schema);
