'use strict';
const fs=require('fs'),path=require('path');const root=path.resolve(__dirname,'../..');const E=require(root+'/scripts/marathon8b_encoders_20261029.cjs'),W=require(root+'/scripts/marathon8b_sampler_20261029.cjs');
const packets=fs.readFileSync(path.join(__dirname,'generated/pilot_packets.jsonl'),'utf8').trim().split('\n').slice(0,16).map(JSON.parse);let checked=0,denials=0,expiry=0,prevChecks=0;
for(const p of packets){const src=W.totalEye(p.trial,.6),k=E.key('S01',src.alphabet.length,p.trial),F=k.L.slice(0,41),pos=k.P;const penalty=p.id==='S01F'?83:0;
 for(let body=0;body<9;body++){let h=k.h,last=null,recent=[];for(let t=0;t<p.S[body].length;t++){
  const locked=new Set();for(const route of recent)if(route!==null)for(const z of [route,(route+1)%8,(route+7)%8])locked.add(z);
  const list=pos.map((x,prio)=>({x,prio,lock:locked.has(x%8)?1:0,score:8*prio+penalty*(F.includes(k.L[(x+h)%83])?0:1)}));
  const order=[];while(list.length){let best=0;for(let j=1;j<list.length;j++){const a=list[j],b=list[best];if(a.lock<b.lock || (a.lock===b.lock&&(a.score<b.score||(a.score===b.score&&(a.prio<b.prio||(a.prio===b.prio&&a.x<b.x))))))best=j;}order.push(list.splice(best,1)[0].x);}
  const bank=order.map(x=>k.L[(x+h)%83]).filter(y=>y!==last).slice(0,k.A);const y=p.S[body][t],a=bank.indexOf(y);if(a!==src.pt[body][t])throw Error('audit mismatch '+p.trial+'/'+body+'/'+t);if(last!==null){if(y===last)throw Error('double');prevChecks++;}
  let route=a%8,grant=!locked.has(route);if(!grant)denials++;recent.push(grant?route:null);if(recent.length===4){recent.shift();expiry++;}h=(h+k.step[a])%83;last=y;checked++;
 }}
}
console.log(JSON.stringify({pairs:8,packets:16,characters:checked,denied:denials,expired:expiry,previous_face_checks:prevChecks,bank_and_grant_replayed:true}));
