'use strict';
const fs=require('fs'),readline=require('readline'),assert=require('assert'),{factory}=require('./factory.cjs'),{group}=require('./export.cjs');
// Independent physical implementation: decode by inverse face locations, then
// update by assigning card at each destination; verify guard predicate each tick.
function inspect(key,plain,cipher,w){let deck=key.deck.slice(),history=Array(w-1).fill(0),last=-1,guards=0;
 for(let t=0;t<plain.length;t++){
  const p=deck.indexOf(last),guard=p>=0&&key.read.includes(p), visible=deck.slice();if(guard){const spare=deck.findIndex((_,i)=>!key.read.includes(i));[visible[p],visible[spare]]=[visible[spare],visible[p]];guards++;}
  const loc=visible.indexOf(cipher[t]),q=key.read.indexOf(loc),sum=history.reduce((a,b)=>a+b,0);assert(q>=0,'cipher outside bank');const letter=w===1?q:((sum-q)%key.read.length+key.read.length)%key.read.length;
  assert.strictEqual(letter,plain[t],'inverse');const expect=w===1?letter:((sum-letter)%key.read.length+key.read.length)%key.read.length;assert.strictEqual(visible[key.read[expect]],cipher[t],'guarded emission');
  const next=Array(83);for(let dest=0;dest<83;dest++)next[dest]=deck[key.actions[letter][dest]];deck=next;last=cipher[t];if(w>1){history.shift();history.push(letter);}
 }return guards;}
async function main(){const file=process.argv[2];let i=0,guard={wrong:0,core:0},unsafe={wrong:0,core:0};let start=Date.now();const rl=readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity});for await(const line of rl){let g=JSON.parse(line);assert.strictEqual(g.rep,i);assert.deepStrictEqual(g,group(g.ns,i),'seed replay');const A=g.lang?30:27,k=factory(g.ns+i,A),seen=new Set();
 for(const prior of ['wrong','core'])for(let a=0;a<A;a++){
 const key=k[prior], rec=key.provenance[a], n=prior==='wrong'?16:8;assert.strictEqual(rec.pairs.length,n);assert(rec.attempts>=1);const T=Array.from({length:83},(_,i)=>i),partial=T.slice();
 rec.pairs.forEach(([x,y],j)=>{assert(x>=0&&x<83&&y>=0&&y<83&&x!==y);[T[x],T[y]]=[T[y],T[x]];if(j<8)[partial[x],partial[y]]=[partial[y],partial[x]];});
 assert(!key.read.some(p=>k.S[T[p]]===key.read[a]),'accepted full recipe violates rejection rule');assert.deepStrictEqual(partial.map(p=>k.S[p]),key.actions[a],'action recipe');
 if(key.read.some(p=>key.actions[a][p]===key.read[a]))unsafe[prior]++;
 }
 for(const row of g.rows){const id=[row.cell,row.reader,row.prior].join('/');assert(!seen.has(id),'duplicate');seen.add(id);const b=g.cells.find(c=>c.name===row.cell).b,w={K0:1,LF3:3,LF4:4}[row.reader],key=k[row.prior];let n=inspect(key,g.a,row.x,w)+inspect(key,b,row.y,w);assert.strictEqual(n,row.guards);guard[row.prior]+=n;}
 assert.strictEqual(seen.size,42);i++;if(i%100===0)process.stderr.write(`${i} validated\n`);
 }console.log(JSON.stringify({groups:i,pairs:i*42,guard_ticks:guard,guard_unsafe_actions:unsafe,seconds:(Date.now()-start)/1000}));}
if(require.main===module)main().catch(e=>{console.error(e);process.exit(1)});module.exports={inspect};
