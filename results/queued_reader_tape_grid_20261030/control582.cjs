'use strict';
const fs=require('fs'),crypto=require('crypto'),M=require('./machines582.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function words(A,n){let out=[[]],level=[[]];for(let i=0;i<n;i++){level=level.flatMap(w=>ids(A).map(a=>w.concat(a)));out.push(...level);}return out;}
function tiny(tape,d,N,guard=true){
 const read=[0,1],S=ids(N).map(i=>(i+1)%N),pairs=ids(2).map(a=>ids(8).map(j=>[(a+2*j)%N,(a+2*j+1)%N]));
 const actions=pairs.map(ps=>{let t=ids(N);for(const [x,y]of ps.slice(0,tape==='TC4'?4:tape==='TC6'?6:8))[t[x],t[y]]=[t[y],t[x]];return t.map(p=>S[p]);});
 if(tape==='RAIL'){
  const m=Math.floor(N/2),acts=ids(2).map(a=>{let t=ids(N);for(const r of [0,1]){let x=2*a+r,y=2*((a+1)%m)+r;[t[x],t[y]]=[t[y],t[x]];}return t.map(p=>S[p]);});
  return {kind:'RAIL',id:`RAIL_${d}`,deck:ids(N),read:[0,2],S,actions:acts,d,guard:false,spare:N-1};
 }
 return {kind:'QT',id:`QT_${tape}_${d}`,deck:ids(N),read,S,actions,d,guard,spare:2};
}
function exhaustive(){const specs=[],outputs=[];let cases=0,characters=0,guards=0;
 for(const N of [7,8,9])for(const tape of ['K0','TC6','TC4','RAIL'])for(const d of [2,3,4,5]){
  const k=tiny(tape,d,N),h=crypto.createHash('sha256');let count=0,chars=0,g=0;
  for(const w of words(2,9)){
   const z=M.codec(k,w);if(!same(M.codec(k,z.out,true).out,w))throw Error('tiny roundtrip');
   h.update(JSON.stringify([z.out,z.guards,z.selected_guards])+'\n');count++;chars+=w.length;g+=z.guards;
  }
  specs.push(k);outputs.push({id:k.id,N,cases:count,characters:chars,guards:g,sha256:h.digest('hex')});cases+=count;characters+=chars;guards+=g;
 }
 fs.writeFileSync(__dirname+'/generated/tiny_specs.json',JSON.stringify(specs));fs.writeFileSync(__dirname+'/generated/tiny_first.json',JSON.stringify(outputs));
 let counts={pairs:0,early_ticks:0,early_equal_with_guard:0,early_equal_without_guard:0,settled_ticks:0,settled_violations:0,condition_violations:0,deck_map_changes:0},witness=null;
 // Exhaustive binary prefixes through length2 and common continuations through d+4.
 for(const N of [7,8,9])for(const tape of ['K0','TC6','TC4','RAIL'])for(const d of [2,3,4,5])for(const guard of tape==='RAIL'?[false]:[false,true]){
  const k=tiny(tape,d,N,guard);
  for(const prefix of words(2,2))for(const common of words(2,d+4).filter(w=>w.length===d+4)){
   let l=M.codec(k,prefix).state,r=M.codec(k,prefix).state;
   let zl=M.tick(k,l,0),zr=M.tick(k,r,1);l=zl.state;r=zr.state;let sigma=null;
   for(let i=0;i<common.length;i++){
    if(i===d){sigma=ids(N);for(let p=0;p<N;p++)sigma[l.D[p]]=r.D[p];}
    const a=common[i],bl=M.bank(k,l),br=M.bank(k,r);zl=M.tick(k,l,a);zr=M.tick(k,r,a);
    if(i<d){counts.early_ticks++;if(zl.value===zr.value){if(guard){counts.early_equal_with_guard++;if(!(bl.guard_index===a&&br.guard_index===a))throw Error('early condition');}else{counts.early_equal_without_guard++;throw Error('unguarded early');}}}
    if(i>=d){
     counts.settled_ticks++;
     const p=l.D.indexOf(l.last),q=r.D.indexOf(r.last),R=new Set(k.read),condition=!k.guard||p===q||(!R.has(p)&&!R.has(q));
     const whole=bl.faces.every((c,j)=>sigma[c]===br.faces[j]);
     if(whole!==condition){counts.condition_violations++;throw Error('guard condition');}
     if(sigma[zl.value]!==zr.value){counts.settled_violations++;if(!witness)witness={N,tape,d,guard,prefix,common,common_index:i,left:l,right:r,a,left_output:zl.value,right_output:zr.value,sigma};}
     const nl=zl.state.D,nr=zr.state.D;if(nl.some((c,j)=>sigma[c]!==nr[j]))counts.deck_map_changes++;
    }
    l=zl.state;r=zr.state;
   }counts.pairs++;
  }
 }
 if(!counts.early_equal_with_guard||!counts.settled_violations||counts.deck_map_changes)throw Error('missing guard counterexample');
 const result={cases,characters,guards,counts,first_settling_counterexample:witness};fs.writeFileSync(__dirname+'/TOY_FIRST.json',JSON.stringify(result,null,2)+'\n');
}
if(require.main===module)exhaustive();module.exports={tiny,words};
