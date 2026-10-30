'use strict';
// Exhaust every possible aligned subinterval, including nonzero passage offsets.
const fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..');
const E=require(ROOT+'/results/marathon22_s2_late_returns_20261030/encoders.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function words(A,L){let out=[[]];for(let l=0;l<L;l++)out=out.flatMap(w=>ids(A).map(a=>w.concat(a)));return out;}
function pattern(s){const seen=[];return s.map(x=>{let j=seen.indexOf(x);if(j<0){j=seen.length;seen.push(x);}return j;}).join(',');}
function matrix(a,b){for(let i=0;i<a.length;i++)for(let j=0;j<a.length;j++)if((a[i]===a[j])!==(b[i]===b[j]))return false;return true;}
const cells=JSON.parse(fs.readFileSync(path.join(__dirname,'TOY.json'))).cells;
let groups=0,alignments=0,live=0,nonzero=0;const out=[];
for(const c of cells){
 const prefixes=words(c.A,2),start={groups,alignments,live,nonzero};
 for(let L=0;L<=3;L++)for(const w of words(c.A,L)){
  const seq=prefixes.map(p=>E.codec(c.key,p.concat(w)).out.slice(2));
  const slices=seq.map(s=>{let z=[];for(let i=0;i<L;i++)for(let n=1;i+n<=L;n++){const a=s.slice(i,i+n);z.push({i,n,a,p:pattern(a)});}return z;});
  for(let p=0;p<seq.length;p++)for(let q=0;q<seq.length;q++)for(let r=0;r<seq.length;r++){
   groups++;
   for(const X of slices[p])for(const Y of slices[q])if(X.n===Y.n)for(const Z of slices[r])if(X.n===Z.n){
    alignments++;
    const compatible=X.p===Y.p&&Y.p===Z.p;
    if(compatible!==Boolean(matrix(X.a,Y.a)&&matrix(Y.a,Z.a)&&matrix(X.a,Z.a)))throw Error('independent kernel counter');
    if(!compatible)continue;live++;
    if(X.i!==Y.i||Y.i!==Z.i)nonzero++;
    // AB offset=Y.i-X.i, BC=Z.i-Y.i, AC=Z.i-X.i, so closure is explicit.
    for(const x of new Set(X.a)){
      const y=Y.a[X.a.indexOf(x)],via=Z.a[Y.a.indexOf(y)],direct=Z.a[X.a.indexOf(x)];
      if(via!==direct)throw Error('GEOMETRIC THEORY COUNTEREXAMPLE');
    }
   }
  }
 }
 out.push({N:c.N,A:c.A,law:c.law,arm:c.arm,groups:groups-start.groups,alignments:alignments-start.alignments,compatible:live-start.live,nonzero_offset_compatible:nonzero-start.nonzero});
}
fs.writeFileSync(path.join(__dirname,'GEOMETRIC_TOYS.json'),JSON.stringify({status:'PASS',prefix_length:2,word_lengths:[0,1,2,3],scope:'All ordered prefix triples, every common word, and every aligned contiguous subinterval of equal length, not just maximal windows. All realized closing triangle overlaps reduce to one of these subintervals.',keys:'Same24 explicit keys in TOY.json, N5-7/A2-3/LF4/K0/two laws',groups,alignments,compatible:live,nonzero_offset_compatible:nonzero,composition_conflicts:0,independent_kernel_discrepancies:0,cells:out},null,2)+'\n');
