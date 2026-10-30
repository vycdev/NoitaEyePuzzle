// Exposed644 source regeneration only; never generates a661 fresh group.
const fs=require('fs'),W=require('./worker661.cjs');
const B=require('./reused611/vendor/scripts/repetition_structure_20261029.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const t of jobs){const {base:b}=W.base(t,'main'),book=B.load()[t%9],events=b.baseline_events||[];let conflicts=[],overflows=[];
 const ext=events.map(e=>({...e,tokens:Array.from(book.text.slice(e.source,e.source+e.tokens.length+3),x=>book.alphabet.indexOf(x))}));
 for(let i=0;i<ext.length;i++){
  const e=ext[i];if(e.at+e.tokens.length>b.pt[e.body].length)overflows.push({body:e.body,at:e.at,length:e.tokens.length});
  for(let j=0;j<i;j++){let q=ext[j];if(e.body!==q.body)continue;
   for(let at=Math.max(e.at,q.at);at<Math.min(e.at+e.tokens.length,q.at+q.tokens.length);at++)if(e.tokens[at-e.at]!==q.tokens[at-q.at])conflicts.push({body:e.body,at,first:j,second:i});
  }
 }
 fs.writeSync(fd,JSON.stringify({trial:t,pt:b.pt,source_hash:b.source_hash,events,conflicts,overflows})+'\n');
}fs.closeSync(fd);
