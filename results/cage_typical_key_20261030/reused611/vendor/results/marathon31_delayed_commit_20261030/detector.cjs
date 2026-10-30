// Step172 independent aligned-strip bijection detector. Builtins only, one serial worker.
'use strict';
const fs = require('fs'), readline = require('readline');
function prefix(a,b) { let k=0; while(k<Math.min(a.length,b.length)&&a[k]===b[k]) ++k; return k; }
function detect(S) {
  const cuts=S.map((s,i)=>S.slice(0,i).reduce((m,t)=>Math.max(m,prefix(s,t)),0));
  const result=[];
  // Only canonical directions are needed; reverse windows carry the same masks.
  for(let i=0;i<S.length;++i) for(let j=i+1;j<S.length;++j) {
    const a=S[i],b=S[j];
    for(let delta=1-a.length;delta<b.length;++delta) {
      const begin=Math.max(cuts[i],cuts[j]-delta,0,-delta), end=Math.min(a.length,b.length-delta);
      if(end-begin<24) continue;
      const f=Array(83).fill(-1),g=Array(83).fill(-1),multiplicity=Array(83).fill(0);
      let right=begin, previousEnd=-1, kinds=0, equal=0;
      for(let left=begin;left<end;++left) {
        for(;right<end;++right) {
          const x=a[right],y=b[right+delta];
          if((f[x]!==-1&&f[x]!==y)||(g[y]!==-1&&g[y]!==x)) break;
          if(multiplicity[x]===0){ f[x]=y; g[y]=x; ++kinds; }
          ++multiplicity[x]; if(x===y) ++equal;
        }
        const size=right-left;
        if(right!==previousEnd) {
          if(size>=24&&equal*4<=size&&size-kinds>=3) {
            const arrows=[];for(let x=0;x<83;++x)if(f[x]!==-1)arrows.push([x,f[x]]);
            result.push({i,j,start:left,end:right,other_start:left+delta,other_end:right+delta,
              offset:delta,length:size,strength:size-kinds,distinct:kinds,literal_equalities:equal,arrows});
          }
          previousEnd=right;
        }
        const x=a[left],y=b[left+delta];
        if(--multiplicity[x]===0){f[x]=-1;g[y]=-1;--kinds;}
        if(x===y)--equal;
      }
    }
  }
  return {cuts,H:result};
}
async function main(){
  const [src,dst]=process.argv.slice(2);
  if(!src.includes('/canonical_saved_card_census_20261029/generated/')||!dst.includes('/canonical_saved_card_census_20261029/generated/'))throw Error('task-local IO only');
  const fd=fs.openSync(dst,'w'),lines=readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity});
  let n=0;
  for await(const line of lines){if(!line)continue;const q=JSON.parse(line);fs.writeSync(fd,JSON.stringify({uid:q.uid,...detect(q.S)})+'\n');++n;}
  fs.closeSync(fd);process.stderr.write(JSON.stringify({detected:n})+'\n');
}
if(require.main===module)main().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1;});
module.exports={detect};
