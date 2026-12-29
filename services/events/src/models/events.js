const mongoose = require('mongoose');
const schema = new mongoose.Schema({
  owner: {type: mongoose.Schema.Types.ObjectId, required:true},
  seats: {type:[String],default:[]},
  title: { type: String, required: true, trim: true, minlength: 3, maxlength: 160 },
  startsAt: { type: Date, required: true },
  capacity: { type: Number, required: true, min: 1, max: 100000, validate: Number.isInteger },
  location: { type: String, required: true, trim: true, maxlength: 200 }
}, { timestamps: true, versionKey: false });
module.exports = mongoose.model('Event', schema);
