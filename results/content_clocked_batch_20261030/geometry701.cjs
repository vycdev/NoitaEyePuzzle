'use strict';
// Source-only structural covariates: no output labels, ciphertext or detector.
function addresses(pt,A,dir,m){let q=0,h=0,z=0,out=[],states=[{q,h,z}];for(const a of pt){out.push((q+h+a)%83);z=(z+a)%m;let close=dir==='UP'?a>=h:a<=h;q=(q+A+(close?z:0))%83;if(close)z=0;h=a;states.push({q,h,z});}return {out,states};}
function same(a,b){return a.q===b.q&&a.h===b.h&&a.z===b.z;}
function measure(pt,A,id){const dir=id.startsWith('UP')?'UP':'DOWN',m=id.endsWith('24')?24:2,paths=pt.map(s=>addresses(s,A,dir,m)),events=[];
 for(let i=0;i<pt.length;i++)for(let j=i+1;j<pt.length;j++)for(let at=0;at+49<=Math.min(pt[i].length,pt[j].length);at++){
  // Exact plaintext fork geometry; each four-position ciphertext fork may end
  // in a shared plaintext trigger. Internal close schedules are unrestricted.
  const common=[...Array(24).keys(),28,29,30,31,...Array.from({length:13},(_,t)=>36+t)];
  if(!common.every(t=>pt[i][at+t]===pt[j][at+t]))continue;
  const u=paths[i],v=paths[j];// Count all symbolic mask-compatible fork windows, including a rejoin
  // completed by the first common closing input. Requiring full equality
  // before that input was unnecessarily restrictive.
  const closed=same(u.states[at+32],v.states[at+32])&&same(u.states[at+49],v.states[at+49]);
  if(![24,25,26,27,32,33,34,35].every(t=>u.out[at+t]!==v.out[at+t]))continue;
  if(!common.every(t=>u.out[at+t]===v.out[at+t]))continue;
  events.push({pair:[i,j],position:at,fully_closed:closed});
 }
 return {primary:events.filter(e=>e.pair[0]===0&&e.pair[1]===1&&e.position===0).length,any:events.length,closed:events.filter(e=>e.fully_closed).length,events};
}
module.exports={addresses,measure};
