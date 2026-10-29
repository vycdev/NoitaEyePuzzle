'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),T=require('./toy.cjs'),I=require('./toy_inverse.cjs');
const arms=['CG8','R25','R375','R50','R625','R75','R875','TOP50','RARE50','K0','LF4'],cells=[[6,2,[6,4]],[7,3,[5,3,2]],[8,4,[4,3,2,1]],[9,4,[4,3,2,1]]],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),OUT=__dirname;
function put(n,z){fs.writeFileSync(OUT+'/'+n,JSON.stringify(z,null,2)+'\n');}
function weighted(k,pattern,forced,weights,independent=false){
 const xs=[],map=new Map(),cache=[],BASE=1000000;
 function add(x){const s=JSON.stringify(x);if(map.has(s))return map.get(s);const i=xs.length;if(i>=BASE)throw Error('single-state cap');xs.push(x);map.set(s,i);cache.push([]);return i;}
 const init=add(E.initial(k));function tick(i,a){if(cache[i][a])return cache[i][a];const v=(independent?I:E).step(k,xs[i],a);return cache[i][a]={i:add(v.x),c:v.c};}
 let d=new Map([[init*BASE+init,1n]]),den=1n,peak=1;
 for(let t=0;t<pattern.length;t++){
  const pairs=[];for(let a=0;a<weights.length;a++)for(let b=0;b<weights.length;b++)if((a!==b)===forced[t])pairs.push([a,b,BigInt(forced[t]?weights[a]*weights[b]:weights[a])]);
  // Common-input law p, not p^2 conditioned equal; mismatch law p_a*p_b |a!=b.
  den*=pairs.reduce((s,x)=>s+x[2],0n);const out=new Map();
  for(const[z,n]of d){const i=Math.floor(z/BASE),j=z%BASE;for(const[a,b,w]of pairs){const l=tick(i,a),r=tick(j,b);if(pattern[t]!==null&&(l.c===r.c)!==pattern[t])continue;const v=l.i*BASE+r.i;out.set(v,(out.get(v)||0n)+n*w);}}
  d=out;peak=Math.max(peak,d.size);if(d.size>3000000)throw Error('pair cap');
 }
 let num=0n;for(const n of d.values())num+=n;return {numerator:String(num),denominator:String(den),probability:Number(num)/Number(den),peak_pair_states:peak,single_states:xs.length};
}
function formula(k,w){
 let good=0n,total=0n;for(let a=0;a<w.length;a++)for(let b=0;b<w.length;b++)if(a!==b){const v=BigInt(w[a]*w[b]);total+=v;if(!k.gate.includes(a)&&!k.gate.includes(b))good+=v;}
 // Enumerate all2^13 category strings, aggregate weighted ordered-pair paths.
 let all=0n,pass=0n;for(let m=0;m<(1<<13);m++){let v=1n;for(let t=0;t<13;t++)v*=m>>t&1?total-good:good;all+=v;if(m===0)pass+=v;}
 const W=BigInt(w.reduce((s,x)=>s+x,0)),h=BigInt(w.reduce((s,x,a)=>s+(k.gate.includes(a)?0:x),0)),c=w.reduce((s,x)=>s+BigInt(x*x),0n),h2=w.reduce((s,x,a)=>s+(k.gate.includes(a)?0n:BigInt(x*x)),0n);
 if(total!==W*W-c||good!==h*h-h2||all!==total**13n||pass!==good**13n)throw Error('q13 exact formula');
 return {q_numerator:String(good),q_denominator:String(total),q:Number(good)/Number(total),q13_numerator:String(pass),q13_denominator:String(all),q13:Number(pass)/Number(all),category_paths:8192};
}
function main(){
 const mode=process.argv[2],cache=new Map(),out=[];
 for(const id of arms){const rec={id,cells:[]};for(const[N,A,w]of cells){
  const k=E.toyKey(id,N,A),sig=JSON.stringify([N,A,k.H,k.actions]);
  if(mode==='covariance'){
   let z=cache.get(sig);if(!z){z=T.covariance(id,N,A);cache.set(sig,z);}
   const guard=k.H?'LF4 reachable register, burn3':k.actions.every((u,a)=>k.read.every(p=>u[p]!==k.read[a]));
   if(id!=='LF4'&&(z.local_bank_mismatches||z.visited_template_conflicts||guard===false))throw Error('covariance '+id+' '+N);
   rec.cells.push({...z,universal_direct_guard_ejection:guard,exact_signature_alias:cache.get(sig)!==z?null:sig});
  }else{
   let z=cache.get(sig);if(!z){const mask=[...Array(24).fill(true),...Array(4).fill(false),...Array(4).fill(true),...Array(4).fill(false),...Array(13).fill(true)],forced=mask.map(x=>!x),pat=[...Array(4).fill(null),...Array(13).fill(true)],fd=[...Array(4).fill(true),...Array(13).fill(false)];
    const full=weighted(k,mask,forced,w),run=weighted(k,pat,fd,w),f2=weighted(k,mask,forced,w,true),r2=weighted(k,pat,fd,w,true);
    if(full.numerator!==f2.numerator||run.numerator!==r2.numerator||full.denominator!==f2.denominator||run.denominator!==r2.denominator)throw Error('inverse weighted DP');
    const short=[true,true,false,true,false,true,true,true],b=T.brute(k,short,short.map(x=>!x)),d=T.dp(k,short,short.map(x=>!x));
    if(b.numerator!==d.numerator||b.denominator!==d.denominator)throw Error('brute');
    z={mask:full,run13:run,independent_short_brute:b};cache.set(sig,z);
   }
   const f=formula(k,w);
   if(k.H===0&&z.run13.probability+1e-14<f.q**4)throw Error('persistence lower bound');
   rec.cells.push({N,A,weights:w,gate:k.gate,...z,formula:f});
  }
  process.stderr.write(JSON.stringify({mode,id,N,done:true})+'\n');
 }
 out.push(rec);put(mode==='covariance'?'COVARIANCE.json':'TOY_PROBABILITIES.json',{status:'PASS',arms:out,distinct_executed_signatures:cache.size});
 }
 if(mode!=='covariance'){
  const k=E.toyKey('CG8',9,4),z=T.dp(k,[...Array(4).fill(null),...Array(13).fill(true)],[...Array(4).fill(true),...Array(13).fill(false)]);
  if(z.probability!==68703187/134217728)throw Error('317 exact CG8 replication');put('CG8_TOY_REPLICATION.json',{status:'PASS',uniform_N9_A4_run13:z,expected:68703187/134217728});
 }
}
main();
