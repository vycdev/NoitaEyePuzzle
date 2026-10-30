'use strict';
const fs=require('fs'),crypto=require('crypto'),F=require('./constructions599.cjs'),M=require('./machines599.cjs');
const cells=['SND_0','WEAVE_2','BRIDGE_2','LIFT_2'],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ids=F.ids;
function words(A,n){let out=[[]],level=[[]];for(let i=0;i<n;i++){level=level.flatMap(w=>ids(A).map(a=>w.concat(a)));out.push(...level);}return out;}
function main(){let specs=[],rows=[],total={cases:0,characters:0,doubles:0,paths:0,postsettle_ticks:0,bank_checks:0,relabelling_violations:0,deck_map_changes:0};
 for(const N of [7,8,9])for(const id of cells){const[family,d]=id.split('_'),k=F.make(family,+d,2,599000000,N),h=crypto.createHash('sha256');let cases=0,characters=0,doubles=0;
  for(const U of [k.S,...k.actions])if(k.rail.some(p=>k.rail.includes(U[p])))throw Error('universal no-double failure');
  const queues=words(3,k.d).filter(q=>q.length===k.d).map(q=>q.map(a=>a-1));
  for(const q of queues)for(const w of words(2,9)){
   const start={D:ids(N),q,h:[],last:-1},z=M.codec(k,w,false,start),dec=M.codec(k,z.out,true,start);if(!same(dec.out,w))throw Error('decode');
   const dbl=z.out.slice(1).filter((v,i)=>v===z.out[i]).length;if(dbl)throw Error('double');
   h.update(JSON.stringify([z.out,z.guards,z.selected_guards])+'\n');cases++;characters+=w.length;doubles+=dbl;
  }
  specs.push(k);rows.push({id,N,cases,characters,doubles,sha256:h.digest('hex')});total.cases+=cases;total.characters+=characters;
  for(const left of words(2,2))for(const right of words(2,2))for(const w of words(2,k.d+3).filter(w=>w.length===k.d+3)){
   let l=M.codec(k,left).state,r=M.codec(k,right).state,sigma;
   for(let j=0;j<w.length;j++){
    if(j===k.d){sigma=ids(N);for(let p=0;p<N;p++)sigma[l.D[p]]=r.D[p];if(!same(l.q,r.q))throw Error('not settled');}
    if(j>=k.d){const bl=M.bank(k,l),br=M.bank(k,r);total.bank_checks+=2;total.relabelling_violations+=bl.faces.filter((v,a)=>sigma[v]!==br.faces[a]).length;}
    const a=M.tick(k,l,w[j]),b=M.tick(k,r,w[j]);
    if(j>=k.d){total.postsettle_ticks++;total.relabelling_violations+=+(sigma[a.value]!==b.value);total.deck_map_changes+=a.state.D.filter((v,p)=>sigma[v]!==b.state.D[p]).length;}
    l=a.state;r=b.state;
   }total.paths++;
  }
 }
 fs.writeFileSync(__dirname+'/generated/tiny_specs.json',JSON.stringify(specs));fs.writeFileSync(__dirname+'/generated/tiny_first.json',JSON.stringify(rows));fs.writeFileSync(__dirname+'/TOY_FIRST.json',JSON.stringify(total,null,2)+'\n');
 if(total.relabelling_violations||total.deck_map_changes)throw Error('covariance finding');
}
if(require.main===module)main();module.exports={words};
