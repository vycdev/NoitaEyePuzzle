'use strict';
const ids=n=>Array.from({length:n},(_,i)=>i);
function initial(k){return {D:k.deck.slice(),q:Array(k.d).fill(-1),h:[],last:-1};}
function bank(k,s){
 const A=k.read.length,m=k.kind==='RAIL'?Math.floor(s.D.length/2):A;
 const shift=k.kind==='K0'?0:k.kind==='LF4'?s.h.reduce((x,a)=>x+a,0):s.q.reduce((x,a)=>x+(a<0?0:a+1),0);
 const sites=ids(A).map(a=>k.kind==='RAIL'?2*((a+shift)%m):k.read[k.kind==='LF4'?((shift-a)%A+A)%A:(a+shift)%A]);
 const faces=sites.map(p=>s.D[p]);const j=k.guard?faces.indexOf(s.last):-1;
 if(j>=0)faces[j]=s.D[k.spare];
 if(new Set(faces).size!==A||(k.guard&&faces.includes(s.last)))throw Error('noninvertible bank');
 return {faces,sites,guard:j>=0,guard_index:j};
}
function tick(k,s,v,decode=false){
 const b=bank(k,s),a=decode?b.faces.indexOf(v):v;
 if(a<0||a>=k.read.length)throw Error('symbol');const c=b.faces[a];
 const old=k.kind==='K0'||k.kind==='LF4'?a:s.q[0],U=old<0?k.S:k.actions[old];
 return {value:decode?a:c,guard:+b.guard,selected_guard:+(b.guard_index===a),state:{D:U.map(p=>s.D[p]),q:k.d?s.q.slice(1).concat(a):[],h:k.kind==='LF4'?s.h.concat(a).slice(-3):[],last:c}};
}
function codec(k,seq,decode=false,start=null){let s=start||initial(k),out=[],guards=0,selected_guards=0;
 for(const v of seq){const z=tick(k,s,v,decode);out.push(z.value);guards+=z.guard;selected_guards+=z.selected_guard;s=z.state;}
 return {out,guards,selected_guards,state:s};}
module.exports={initial,bank,tick,codec};
