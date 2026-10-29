const assert=require('assert'),T=require('./toys.cjs');
const x=Array.from({length:49},(_,i)=>i),y=x.slice();assert.deepEqual(T.events(x,y),[0,0]);
for(let i=24;i<28;i++)y[i]+=100;for(let i=32;i<36;i++)y[i]+=100;assert.deepEqual(T.events(x,y),[1,1]);y[40]+=100;assert.deepEqual(T.events(x,y),[0,0]);
let a=Array.from({length:19},(_,i)=>i),b=a.slice();b[0]=99;assert.deepEqual(T.events(a,b),[0,1]);b[13]=99;assert.deepEqual(T.events(a,b),[0,0]);
let seen=false;for(let j=0;j<32;j++){let U=T.bank(5,4,j),seq=[0,1,2,3,0,1,2,3],v=T.pull(seq,U,5,4,true);assert.deepEqual(T.decode(v.out,U,5,4,true),seq);if(v.active>v.changed)seen=true}assert(seen);assert.equal(T.pair('WORD',[0,0,1,1],2),null);console.log('toy controls pass');
