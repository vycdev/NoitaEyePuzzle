'use strict';
const ids=n=>Array.from({length:n},(_,i)=>i);
function transform(id,x,A){
 const y=x.slice();
 function swap(a,b,n){for(let k=0;k<n;k++)[y[a+k],y[b+k]]=[y[b+k],y[a+k]];}
 if(id==='AS2'){swap(0,1,1);swap(8,9,1);}
 else if(id==='ROT4'){for(const at of [0,8])y.splice(at,4,...y.slice(at+1,at+4),y[at]);}
 else if(id==='WORD')swap(0,2,2);
 else if(id==='MOVE8')y.splice(0,8,...x.slice(2,8),...x.slice(0,2));
 else if(id==='DIST12')swap(0,10,2);
 else if(id==='BLOCK8')swap(0,4,4);
 else if(id==='REV4')for(const at of [0,8])y.splice(at,4,...y.slice(at,at+4).reverse());
 else if(id==='ANAG4')for(const at of [0,8])y.splice(at,4,...y.slice(at,at+4).sort((a,b)=>a-b));
 else if(id==='SUB2'){y[0]=(x[0]+1)%A;y[8]=(x[8]+1)%A;}
 else if(id==='SHARED'||id==='REFRAIN')for(let i=0;i<8;i++)y[i]=(x[i]+1)%A;
 else if(id==='ECHO')for(let i=0;i<12;i++)y[i]=(x[i]+1)%A;
 else throw Error(id);
 return y;
}
function toyPair(id,w,A){
 const ix=[0,1,2,3,1,2,0,3,2,3,1,0,3,1,0,2,1,3,2,0,2,1,3,0,1];
 let donor=ix.map(i=>w[i]);
 if(id==='REFRAIN')for(let i=21;i<25;i++)donor[i]=donor[i-13];
 if(id==='WORD'){
  if(w[0]===A-1||w[2]===A-1||w[0]===w[2])return null;
  donor.splice(0,4,w[0],A-1,w[2],A-1);
 }
 const y=transform(id,donor,A);if(donor[0]===y[0])return null;
 const prefix=ids(24).map(i=>w[(i+1)%4]);
 return [prefix.concat(donor),prefix.concat(y)];
}
module.exports={transform,toyPair};
