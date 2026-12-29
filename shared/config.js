const fs = require('node:fs');
module.exports = key => {
  const path = '/run/secrets/' + key;
  return fs.existsSync(path) ? fs.readFileSync(path,'utf8').trim() : process.env[key];
};
