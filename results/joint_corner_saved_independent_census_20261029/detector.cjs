'use strict';
// Independent bijection-window implementation, supplied synthetic arrays only.
function prefix(a,b){let k=0;while(k<a.length&&k<b.length&&a[k]===b[k])k++;return k;}
function detect(S){
 const cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>prefix(a,b))));const hits=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const a=S[i],b=S[j];
  for(let d=1-a.length;d<b.length;d++){
   let left=Math.max(cuts[i],cuts[j]-d,0,-d),stop=Math.min(a.length,b.length-d);if(stop-left<24)continue;
   let end=left,previous=-1, eq=0, distinct=0;
   const forward=new Map(),reverse=new Map(),freq=new Map();
   for(let start=left;start<stop;start++){
    while(end<stop){let x=a[end],y=b[end+d];
     if((forward.has(x)&&forward.get(x)!==y)||(reverse.has(y)&&reverse.get(y)!==x))break;
     if(!freq.has(x)){forward.set(x,y);reverse.set(y,x);freq.set(x,0);distinct++;}
     freq.set(x,freq.get(x)+1);eq+=x===y;end++;
    }
    let len=end-start;
    if(end>previous&&len>=24&&4*eq<=len&&len-distinct>=3){
     hits.push({i,j,start,end,other_start:start+d,other_end:end+d,offset:d,length:len,strength:len-distinct,distinct,literal_equalities:eq,arrows:[...forward].sort((p,q)=>p[0]-q[0])});
    }
    previous=Math.max(previous,end);
    let x=a[start],y=b[start+d],v=freq.get(x)-1;eq-=x===y;
    if(v===0){freq.delete(x);forward.delete(x);reverse.delete(y);distinct--;}else freq.set(x,v);
   }
  }
 }
 return {cuts,hits};
}
module.exports={detect};
