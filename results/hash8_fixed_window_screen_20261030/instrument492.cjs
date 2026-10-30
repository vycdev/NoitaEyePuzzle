'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),C=require('./detector.cjs'),D=require('./closure/scripts/marathon8b_detector_20261029.cjs');
const rows=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse).filter(p=>p.id==='K0'),fd=fs.openSync(process.argv[3],'wx'),OPEN=[24,24,24,5,9,5,20,20,20];
for(const p of rows){let S=p.S.map(a=>a.slice()),placed=false;for(let t=55;t<85&&!placed;t++){let src=S[0].slice(t,t+13);if(src[0]!==S[1][t-1]&&src[12]!==S[1][t+13]){S[1].splice(t,13,...src);placed=true;}}if(!placed)throw Error('cannot plant');let r=E.rng('kill',p.trial),K=p.S.map(a=>a.slice());for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<K[i].length;t++){let c=r.below(82);if(c>=K[i][t-1])c++;K[i][t]=c;}
for(const [id,A] of [['RUN13',S],['KILL',K]]){let H=C.detect(A).H;if(JSON.stringify(H)!==JSON.stringify(D.detect(A).canonical))throw Error('detector');fs.writeSync(fd,JSON.stringify({...p,id,control:true,key:undefined,pt:undefined,S:A,H})+'\n');}}
fs.closeSync(fd);
