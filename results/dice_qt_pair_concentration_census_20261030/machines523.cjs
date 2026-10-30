'use strict';
// Native encoder stores only group coordinates. No 83-card state evolution.
const fs=require('fs'),crypto=require('crypto');
function codec(k,seq,decode=false,start=null){
 let s=(start||k.initial).slice(),out=[];
 for(const v of seq){
  let a=v;
  if(decode){a=-1;for(let b=0;b<k.A;b++){const j=k.route[b],g=k.voices[j],c=k.D[g.offset+g.mul[s[j]][k.read[b]]];if(c===v){if(a>=0)throw Error('noninjective');a=b;}}}
  if(a<0||a>=k.A)throw Error('letter');
  const j=k.route[a],g=k.voices[j],c=k.D[g.offset+g.mul[s[j]][k.read[a]]];out.push(decode?a:c);
  s=s.map((x,j)=>k.voices[j].mul[x][k.steps[a][j]]);
 }
 return {out,state:s};
}
function exhaustive(src,dst){
 const specs=JSON.parse(fs.readFileSync(src)),out=[];
 for(const q of specs){const h=crypto.createHash('sha256');let calls=0,characters=0;
  function visit(word,depth,s){const z=codec(q.key,word,false,s);h.update(JSON.stringify(z.out)+'\n');calls++;characters+=word.length;
   if(depth)for(let a=0;a<q.key.A;a++)visit(word.concat(a),depth-1,s);}
  for(const s of q.starts)visit([],q.depth,s);
  out.push({tag:q.tag,calls,characters,sha256:h.digest('hex')});
 }fs.writeFileSync(dst,JSON.stringify(out,null,2)+'\n');
}
module.exports={codec};if(require.main===module)exhaustive(...process.argv.slice(2));
