'use strict';
// Write-behind deck: output now, commit the input from d ticks ago afterwards.
const fs=require('fs'),crypto=require('crypto');
function initial(k){return {D:k.D.slice(),q:Array(k.d).fill(-1)};}
function tick(k,s,a){
 const m=Math.floor(k.N/2),q=k.pipeline?s.q.reduce((z,x)=>z+(x<0?0:x+1),0)%m:0;
 const out=s.D[2*((a+q)%m)],old=s.q[0],U=old<0?k.S:k.actions[old];
 return {out,state:{D:U.map(p=>s.D[p]),q:s.q.slice(1).concat(a)}};
}
function codec(k,seq,decode=false,start=null){let s=start||initial(k),out=[];
 for(const v of seq){let a=v;if(decode){const m=Math.floor(k.N/2),q=k.pipeline?s.q.reduce((z,x)=>z+(x<0?0:x+1),0)%m:0;a=Array.from({length:k.A},(_,a)=>a).find(a=>s.D[2*((a+q)%m)]===v);}
  if(!Number.isInteger(a)||a<0||a>=k.A)throw Error('bad symbol');const z=tick(k,s,a);out.push(decode?a:z.out);s=z.state;}
 return {out,state:s};}
function controls(src,dst){const specs=JSON.parse(fs.readFileSync(src)),rows=[];
 for(const s of specs){const h=crypto.createHash('sha256');let calls=0,characters=0;
  function walk(w,left){const z=codec(s.key,w,false,s.start).out;h.update(JSON.stringify(z)+'\n');calls++;characters+=w.length;if(left)for(let a=0;a<s.key.A;a++)walk(w.concat(a),left-1);}
  walk([],s.depth);rows.push({tag:s.tag,calls,characters,sha256:h.digest('hex')});}
 fs.writeFileSync(dst,JSON.stringify(rows,null,2)+'\n');}
module.exports={initial,tick,codec};if(require.main===module)controls(...process.argv.slice(2));
