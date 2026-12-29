const mongoose = require('mongoose');
const schema = new mongoose.Schema({
  passwordHash: {type: String, required:true, select:false},
  name: { type: String, required: true, trim: true, minlength: 2, maxlength: 120 },
  email: { type: String, required: true, trim: true, lowercase: true,
    maxlength: 254, // limite da coluna recipient em Notificações
    match: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, unique: true }
}, { timestamps: true, versionKey: false });
module.exports = mongoose.model('User', schema);
