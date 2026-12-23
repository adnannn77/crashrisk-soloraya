const https = require('https');

const data = JSON.stringify({
  name: 'Test Label',
  color: '#FFFFFF'
});

const options = {
  hostname: 'reminder-app-8q6m.vercel.app',
  port: 443,
  path: '/api/labels',
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Content-Length': data.length
  }
};

const req = https.request(options, res => {
  console.log(`statusCode: ${res.statusCode}`);
  res.on('data', d => {
    process.stdout.write(d);
  });
});

req.on('error', error => {
  console.error(error);
});

req.write(data);
req.end();
