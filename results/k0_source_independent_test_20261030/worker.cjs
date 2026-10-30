'use strict';
// Definition-only imports. All ciphertext/source exports belong to step379.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),O=__dirname,ROOT=path.resolve(O,'../..'),raw=fs.readFileSync,seen=new Set();
const closure=JSON.parse(raw(ROOT+'/results/marathon22_s2_late_returns_20261030/INPUT_CLOSURE.json'));
const MAIN='/Users/vycdev/code/NoitaEyePuzzle',allow=new Set();
for(const q of closure.files){allow.add(path.resolve(q.path));if(q.path.startsWith(MAIN+'/'))allow.add(ROOT+q.path.slice(MAIN.length));}
for(const p of ['results/marathon18_late_resync_20261029/tc109.cjs','results/marathon18_late_resync_20261029/source.cjs','results/lf_family_joint_card_20261029/encoders.cjs','results/sparse_delay_chart_20261029/encoders.cjs'])allow.add(ROOT+'/'+p);
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(O+'/')&&!allow.has(s))throw Error('outside exact definition/corpus closure '+s);seen.add(s);}return raw.call(this,p,...args);};
const TC=require(ROOT+'/results/marathon18_late_resync_20261029/tc109.cjs'),E=require(ROOT+'/results/marathon18_late_resync_20261029/encoders.cjs'),T=require('./source_271.cjs'),L=require(ROOT+'/results/lf_family_joint_card_20261029/encoders.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function core4(b,trial){const r=E.rng('step379-core4',trial),actions=[],core_pairs=[],attempts=[];
 for(let a=0;a<b.read.length;a++){
  let U,ps,t,attempt=0;
  do{if(++attempt>100000)throw Error('core4 rejection cap');t=ids(83);ps=[];
   for(let j=0;j<4;j++){const x=r.below(83),cross=r.below(1e9)/1e9<.015673386,pool=b.regionF.includes(x)?(cross?b.regionN:b.regionF):(cross?b.regionF:b.regionN),ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[t[x],t[y]]=[t[y],t[x]];}
   U=t.map(p=>b.S[p]);
  }while(b.read.some(p=>U[p]===b.read[a]));
  actions.push(U);core_pairs.push(ps);attempts.push(attempt);
 }return {...b,actions,core_pairs,core_attempts:attempts};
}
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
for(let i=0;i<jobs.length;i++){
 if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];let pt=q.pt,A=q.A,base,k;
 if(q.source==='heavy'){
  const p=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386});pt=p.pt;A=p.key.read.length;base=p.key;
 }else if(q.fixture_key)base=q.fixture_key;
 else base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},A);
 if(q.fixture_key)k={...base,id:q.family,H:q.family==='LF4'?3:q.family==='LF3'?2:0};
 else if(q.family==='TB3')k={...base,id:'TB3',H:0};
 else{k=q.prior===4?core4(base,q.trial):E.key('RA12',base,q.trial);k={...k,id:q.family,H:q.family==='LF4'?3:q.family==='LF3'?2:0};}
 k.coeff=Array(k.H).fill(1);const S=[],trace=[];
 for(const text of pt){const z=L.engine(k).codec(text);const replay=L.engine(k).codec(z.out,true);if(JSON.stringify(replay.out)!==JSON.stringify(text))throw Error('roundtrip');S.push(z.out);trace.push({guards:z.guards});}
 fs.writeSync(fd,JSON.stringify({trial:q.trial,source:q.source,prior:q.prior,family:q.family,phase:q.phase,pt,key:k,S,trace,source_hash:sha(pt),key_hash:sha(k)})+'\n');
 if((i+1)%64===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
}fs.closeSync(fd);
fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),packets:jobs.length},null,2)+'\n',{flag:'wx'});
