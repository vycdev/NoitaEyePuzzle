const fs=require('fs'),W=require('./generated/worker621.cjs');
const packets=fs.readFileSync(__dirname+'/generated/controls/packets_final.jsonl','utf8').trim().split('\n').map(JSON.parse);let p=packets.find(x=>x.id==='R_6_3'),out=[];
for(let i=0;i<9;i++){let pt=p.pt.map(x=>x.slice()),at=60;pt[i][at]=(pt[i][at]+1)%p.key.read.length;const S=pt.map(x=>W.M.codec(p.key,x).out),H=W.canonical(S);if(JSON.stringify(S[i])===JSON.stringify(p.S[i]))throw Error('insensitive');out.push({...p,id:'BODY_'+i,pt,S,H,guards:0,selected_guards:0});}
fs.writeFileSync(__dirname+'/generated/controls/sensitivity.json',JSON.stringify(out));
