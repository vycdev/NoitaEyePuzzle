'use strict';
// Independent canonical maximal bijective alignments. Half-open intervals.
function detect(S){
 const cuts=S.map((s,i)=>{let m=0;for(let j=0;j<i;j++){let t=0;while(t<s.length&&t<S[j].length&&s[t]===S[j][t])t++;m=Math.max(m,t)}return m});
 let H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let d=1-S[i].length;d<S[j].length;d++){
  let lo=Math.max(0,-d,cuts[i],cuts[j]-d),hi=Math.min(S[i].length,S[j].length-d);if(hi-lo<24)continue;
  let f=new Map(),g=new Map(),n=new Map(),end=lo,last=-1,eq=0;
  for(let start=lo;start<hi;start++){
   while(end<hi){let x=S[i][end],y=S[j][end+d];if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break;f.set(x,y);g.set(y,x);n.set(x,(n.get(x)||0)+1);eq+=+(x===y);end++}
   let len=end-start, strength=len-n.size;
   if(end!==last&&len>=24&&eq*4<=len&&strength>=3)H.push({i,j,start,end,other_start:start+d,other_end:end+d,length:len,strength});
   last=end;let x=S[i][start],y=S[j][start+d],v=n.get(x)-1;if(v)n.set(x,v);else{n.delete(x);f.delete(x);g.delete(y)}eq-=+(x===y);
  }
 }
 return {cuts,H};
}
module.exports={detect};
