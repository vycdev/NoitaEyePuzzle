'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),arms=['AS8','LC8','EQ8','CW8'];
function* words(A,n,p=[]){if(!n){yield p;return;}for(let a=0;a<A;a++)yield* words(A,n-1,p.concat(a));}
function* perms(xs,p=[]){if(!xs.length){yield p;return;}for(let i=0;i<xs.length;i++)yield* perms(xs.slice(0,i).concat(xs.slice(i+1)),p.concat(xs[i]));}
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('mismatch');};
function physical(k,seq,decode=false){
 let pos=E.inv(k.deck),h=[],last=-1,out=[];
 for(const v of seq){const a=decode?k.read.indexOf(pos[v]):v,c=decode?v:pos.indexOf(k.read[a]);if(a<0||c===last)throw Error('physical');out.push(decode?a:c);const inv=E.inv(E.action(k,h,a));pos=pos.map(p=>inv[p]);h=h.concat(a).slice(-8);last=c;}
 return {out,state:{D:E.inv(pos),h,last}};
}
let z={status:'PASS',scope:'Two deterministic legal toy keys per N5-N7/A2-A3. All length10 words (therefore every prefix to length10); every N! face relabelling times all contexts length0..2 and next inputs; every length8 context times all adjacent-transposition label generators and next inputs. The Cartesian product of all histories and all permutations is covered by generator proof, not claimed explicitly enumerated. No all-key quantifier.',cells:[],totals:{words:0,roundtrip_characters:0,full_permutation_covariance:0,generator_covariance:0,ejection_checks:0},arms:{}};
for(let id of arms)z.arms[id]={survives:true};
for(let N of [5,6,7])for(let A of [2,3])for(let law of [0,1]){
 const r=E.rng('toy',N,A,law),S=E.ids(N).map(i=>(i+1+law)%N),read=E.ids(A),deck=E.ids(N),tapes=E.ids(A).map(()=>E.ids(8).map(()=>{let x=r.below(N),y=r.below(N-1);if(y>=x)y++;return [x,y];}));
 let core={deck,read,S,core_pairs:tapes};core.actions=tapes.map((t,a)=>E.eject(core,E.compose(S,E.pull(N,t)),a));
 for(let id of arms){
  const k=E.key(id,core,386000000+100*N+10*A+law);let cell={N,A,law,id,words:0,characters:0,permutation_covariance:0,generator_covariance:0};
  for(const w of words(A,10)){
   const a=E.codec(k,w),b=physical(k,w);eq(a.out,b.out);eq(a.state,b.state);eq(E.codec(k,a.out,true).out,w);eq(physical(k,a.out,true).out,w);
   if(a.guards!==0)throw Error('candidate guard');cell.words++;cell.characters+=w.length;
  }
  const small=[...words(A,0),...words(A,1),...words(A,2)];
  for(const sigma of perms(E.ids(N)))for(const h of small)for(let a=0;a<A;a++){
   const s={D:deck,h,last:-1},t={D:deck.map(x=>sigma[x]),h,last:-1},x=E.tick(k,s,a),y=E.tick(k,t,a);
   eq(y.value,sigma[x.value]);eq(y.state.D,x.state.D.map(v=>sigma[v]));eq(y.state.h,x.state.h);cell.permutation_covariance++;
  }
  for(const h of words(A,8))for(let a=0;a<A;a++){
   const u=E.action(k,h,a);if(k.read.some(p=>u[p]===k.read[a]))throw Error('eject');z.totals.ejection_checks++;
   for(let j=0;j<N-1;j++){
    const sigma=E.ids(N);[sigma[j],sigma[j+1]]=[sigma[j+1],sigma[j]];
    const D=deck.slice().reverse(),s={D,h,last:D[0]},t={D:D.map(x=>sigma[x]),h,last:sigma[D[0]]};
    // Emission can equal arbitrary supplied last; use last sentinel because this
    // is covariance on arbitrary decks, not a reachable-state no-double test.
    s.last=-1;t.last=-1;const x=E.tick(k,s,a),y=E.tick(k,t,a);eq(y.value,sigma[x.value]);eq(y.state.D,x.state.D.map(v=>sigma[v]));cell.generator_covariance++;
   }
  }
  z.cells.push(cell);z.totals.words+=cell.words;z.totals.roundtrip_characters+=cell.characters;z.totals.full_permutation_covariance+=cell.permutation_covariance;z.totals.generator_covariance+=cell.generator_covariance;
 }
 process.stderr.write(JSON.stringify({N,A,law,done:true})+'\n');
}
fs.writeFileSync(process.argv[2],JSON.stringify(z,null,2)+'\n');
