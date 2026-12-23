const fs = require('fs');
const path = require('path');

const files = ['index.html', 'play.html', 'order.html'];
const missing = files.filter((name) => !fs.existsSync(path.join(__dirname, name)));
if (missing.length) {
  console.error('Missing static site file(s): ' + missing.join(', '));
  process.exit(1);
}
console.log('Static site ready: ' + files.join(', ') + ' present');
