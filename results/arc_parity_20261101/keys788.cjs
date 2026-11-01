process.stderr.write('788_KEY_NODE_ENTRY\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';const fs=require('fs'),crypto=require('crypto');
const P='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030',M=require(P+'/machine740.cjs'),V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030',TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs');
const [src,dst,pins]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),out=fs.openSync(dst,'wx'),ids=n=>Array.from({length:n},(_,i)=>i);
function beat(){const c=process.cpuUsage();if(process.env.HEARTBEAT_PATH)fs.writeFileSync(process.env.HEARTBEAT_PATH,String((c.user+c.system)/1e6));}beat();
function orbitOrder(S,start){let seen=new Set(),out=[],cycles=[];for(const root of [start,...ids(S.length)]){if(seen.has(root))continue;let c=[],v=root;do{seen.add(v);c.push(v);out.push(v);v=S[v];}while(v!==root);cycles.push(c);}return {out,cycles};}
function dial(base,trial,nf,nn){
 const k={...base,id:'K0A',core_pairs:[],core_attempts:[],actions:[]},o=orbitOrder(base.S,base.read[0]),F=base.regionF,N=base.regionN,WF=o.out.filter(x=>F.includes(x)).slice(0,nf),WN=o.out.filter(x=>N.includes(x)).slice(0,nn),W=WF.concat(WN),r=Core.rng('core8',trial),crosses=[];
 for(let a=0;a<base.read.length;a++){
  let U,T,ps,attempt=0,draws=[];
  do{if(++attempt>100000)return {not_built:true,reason:'core8 cap',letter:a,trial,nf,nn,attempt};T=ids(83);ps=[];draws=[];
   for(let j=0;j<8;j++){const x=W[r.below(W.length)],cross=r.below(1e9)/1e9<.015673386,pool=WF.includes(x)?(cross?WN:WF):(cross?WF:WN),ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);draws.push(cross);[T[x],T[y]]=[T[y],T[x]];}
   U=T.map(p=>base.S[p]);
  }while(base.read.some(p=>U[p]===base.read[a]));
  k.actions.push(U);k.core_pairs.push(ps);k.core_attempts.push(attempt);crosses.push(draws);
 }
 k.dial={WF,WN,sizes:[nf,nn],order:o.out,cycles:o.cycles,crosses};
 let z=M.key('K0',k,base.read.length,trial);z.dial=k.dial;return z;
}
function mapfree(q){const Source=require('../marathon42_20261031/source781.cjs'),Old=require('../marathon37_20261030/source743.cjs'),bs=Old.Books.load(),lang=q.index%2===0?'en':'fi',pool=bs.filter(b=>b.language===lang),book=pool[Math.floor(q.index/2)%pool.length],bi=bs.indexOf(book),out={};for(const [name,law]of [['LF','RECORD_LEMMA_FIELDS'],['LP','BASELINE']]){let st=q.trial*18+bi,drop=[];for(let attempt=0;attempt<10000;attempt++,st+=9){const s=Source.make(law,st),bad=Source.bad24(s.pt);if(!bad.length){out[name]={...s,dropped:drop};break;}drop.push({trial:st,hash:s.source_hash,bad});}if(!out[name])throw Error('mapfree cap');}return out;}
for(let i=0;i<jobs.length;i++){const q=jobs[i],base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),core=Core.key('RA12',base,q.trial),keys=Object.fromEntries(['K0','R_6_3','IRREG_R6_3'].map(a=>[a,M.key(a,core,q.A,q.trial)]));keys.K0A=q.skip_dials?{not_built:true,reason:'law previously hit frozen cap; no key selection'}:dial(base,q.trial,14,13);keys.K0A21=q.skip_dials?{not_built:true,reason:'law previously hit frozen cap; no key selection'}:dial(base,q.trial,21,20);const sources=q.mapfree?mapfree(q):{};fs.writeSync(out,JSON.stringify({...q,keys,sources})+'\n');if(i%8===0)beat();}fs.closeSync(out);beat();fs.writeFileSync(pins,JSON.stringify(Object.keys(require.cache).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')})),null,2)+'\n');
