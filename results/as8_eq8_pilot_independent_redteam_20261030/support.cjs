'use strict';
// Canonical spans supplied by the shared detector. Enumerate positional triangles.
function support(S,H){let best=0,conflicts=0,triangles=0;let lists=new Map();for(const h of H){if(h.i>=h.j)throw Error('noncanonical edge');let key=h.i+','+h.j;if(!lists.has(key))lists.set(key,[]);lists.get(key).push(h);}
for(let a=0;a<S.length;a++)for(let b=a+1;b<S.length;b++)for(let c=b+1;c<S.length;c++)for(const e of lists.get(a+','+b)||[])for(const f of lists.get(a+','+c)||[])for(const g of lists.get(b+','+c)||[]){let d=e.other_start-e.start,z=f.other_start-f.start,w=g.other_start-g.start;if(d+w!==z)continue;let lo=Math.max(e.start,f.start,g.start-d),hi=Math.min(e.end,f.end,g.end-d);if(lo>=hi)continue;let m=new Map(),n=new Map(),p=new Map();for(const [x,y] of e.arrows)m.set(x,y);for(const [x,y] of f.arrows)n.set(x,y);for(const [x,y] of g.arrows)p.set(x,y);let labels=new Set(S[a].slice(lo,hi)),bad=0;for(const x of labels)if(!m.has(x)||!n.has(x)||!p.has(m.get(x))||p.get(m.get(x))!==n.get(x))bad++;conflicts+=bad;if(!bad)best=Math.max(best,labels.size);triangles++;}
return {best,conflicts,triangles,flag:best>=25&&conflicts===0};}
module.exports={support};
