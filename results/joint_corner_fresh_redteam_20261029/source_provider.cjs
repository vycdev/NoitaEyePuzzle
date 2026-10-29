'use strict';
// The sole intentionally shared scientific component: historical 121 base source.
const Q=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/s2_robust_null_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/repetition_structure_20261029.cjs');
for(const t of process.argv.slice(2).map(Number)){
 const p=Q.source(t,'A'), b=B.load()[t%9];
 process.stdout.write(JSON.stringify({trial:t,base:p,book_text:b.text})+'\n');
}
