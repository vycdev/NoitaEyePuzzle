const D=require('./detector.cjs'),fs=require('fs');process.stdout.write(JSON.stringify(D.detect(JSON.parse(fs.readFileSync(0,'utf8'))).canonical));
