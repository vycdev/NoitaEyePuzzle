'use strict';
const fs=require('fs'),M=require('./machines717.cjs');const [dst]=process.argv.slice(2),out=[];
for(const n of [7,11])for(const shape of ['COVER1','COVERL','TOWER'])for(let j=0;j<2;j++){
 const trial=717010000+n*100+j,A=3,r=M.rng('toy-core',n,j),core={deck:M.shuffle(M.ids(n),r),read:[0,1,2],S:M.ids(n).map(x=>(x+1)%n),regionF:M.ids(Math.floor(n/2)),regionN:M.ids(n).slice(Math.floor(n/2))};
 const k=M.key(shape,A,4,core,trial,n),words=[];
 function go(w){words.push(w);if(w.length<5)for(let a=0;a<A;a++)go(w.concat(a));}go([]);
 const enc=words.map(w=>{const S=M.codec(k,w);if(JSON.stringify(M.codec(k,S,true))!==JSON.stringify(w))throw Error('toy decode');return {w,S};});
 let noncommuting=0,collisions=0,products=[];for(let a=0;a<A;a++)for(let b=0;b<A;b++){
  const p=M.compose(k.actions[a],k.actions[b]);products.push(JSON.stringify(p));if(JSON.stringify(p)!==JSON.stringify(M.compose(k.actions[b],k.actions[a])))noncommuting++;
 }collisions=products.length-new Set(products).size;
 out.push({n,shape,trial,k,enc,coverage:M.coverage(k),noncommuting_ordered_pairs:noncommuting,length2_product_duplicates:collisions});
}
fs.writeFileSync(dst,JSON.stringify(out)+'\n',{flag:'wx'});
