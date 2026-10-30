'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const B=require('./base705.cjs'),V=__dirname+'/reused611/vendor',O=V+'/results/marathon31_delayed_commit_20261030';
const R=require(V+'/scripts/related_text_models_20261025.cjs'),Books=require(V+'/scripts/repetition_structure_20261029.cjs');
const P=require(V+'/scripts/fingerprint_catalogue_20261029.cjs'),Core=require(O+'/core.cjs'),Null=require(O+'/block_null.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=B.same,sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const SPEC={F2:[2,5],F3:[3,4],F5:[5,3],F6:[6,2],P3:[3,0],P5:[5,0]};
const pair=ids(9).map(()=>Array(9).fill(0));let z=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
function children(g,t){const out=[],seen=new Set();for(const i of g)if(!seen.has(i)){const h=g.filter(j=>j===i||pair[i][j]>t);h.forEach(j=>seen.add(j));out.push(h);}return out;}
function arity(){let max=0,rows=[];for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){const g=ids(9).filter(j=>j===i||pair[i][j]>=t);g.forEach(j=>done.add(j));let c=children(g,t);if(c.length>1){rows.push({t,members:g,children:c});max=Math.max(max,c.length);}}}return {max,rows};}
function frequencies(){let out={en:[],fi:[]};for(const b of Books.load()){let a=out[b.language];for(let j=0;j<b.alphabet.length;j++)a[j]=(a[j]||1);for(const c of b.text)a[b.alphabet.indexOf(c)]++;}return out;}
function huffman(freq,A){let serial=0,nodes=freq.map((f,a)=>({weight:f,serial:serial++,letter:a}));while((nodes.length-1)%(A-1))nodes.push({weight:0,serial:serial++,letter:-1});
 while(nodes.length>1){nodes.sort((a,b)=>a.weight-b.weight||a.serial-b.serial);const c=nodes.splice(0,A);nodes.push({weight:c.reduce((s,x)=>s+x.weight,0),serial:serial++,children:c});}return nodes[0];}
let FREQ;
function code(id,language,trial){FREQ=FREQ||frequencies();const [A,w]=SPEC[id],freq=FREQ[language],r=B.rand('code',id,language,trial),table=Array(freq.length);
 if(w){const all=B.F.shuffle(ids(A**w),r);for(let a=0;a<table.length;a++){let n=all[a],v=Array(w);for(let j=w-1;j>=0;j--){v[j]=n%A;n=Math.floor(n/A);}table[a]=v;}}
 else{const root=huffman(freq,A);function visit(n,p){if(!n.children){if(n.letter>=0)table[n.letter]=p;return;}const labels=B.F.shuffle(ids(A),r);n.children.forEach((c,j)=>visit(c,p.concat(labels[j])));}visit(root,[]);}
 const trie=[{next:{},letter:null,prefix:[]}];table.forEach((v,a)=>{let n=0;for(const d of v){if(trie[n].next[d]===undefined){trie[n].next[d]=trie.length;trie.push({next:{},letter:null,prefix:trie[n].prefix.concat(d)});}n=trie[n].next[d];}trie[n].letter=a;});
 const mean=table.reduce((s,v,a)=>s+v.length*freq[a],0)/freq.reduce((s,x)=>s+x,0);return {id,A,w,language,table,trie,mean};}
function encode(c,letters){return letters.flatMap(a=>c.table[a]);}
function decode(c,digits){let n=0,letters=[];for(const d of digits){n=c.trie[n].next[d];if(n===undefined)throw Error('illegal code digit');if(c.trie[n].letter!==null){letters.push(c.trie[n].letter);n=0;}}return {letters,terminal_prefix:c.trie[n].prefix};}
function recode(c,f){return encode(c,f.letters).concat(f.terminal_prefix);}
function treePrefix(c,preferred){const memo=new Map();let states=0;
 function options(g,t,n){const key=g.join(',')+';'+t+';'+n;if(memo.has(key))return memo.get(key);states++;if(t===25){memo.set(key,[[]]);return [[]];}
  const gs=children(g,t),ds=Object.keys(c.trie[n].next).map(Number),out=[];
  function visit(k,used,as){if(k===gs.length){out.push(as.slice());return;}for(const d of ds)if(!used.has(d)){const raw=c.trie[n].next[d],nn=c.trie[raw].letter===null?raw:0;if(options(gs[k],t+1,nn).length){used.add(d);as.push(d);visit(k+1,used,as);as.pop();used.delete(d);}}}visit(0,new Set(),[]);memo.set(key,out);return out;
 }
 if(!options(ids(9),0,0).length)return {legal:false,states};const out=ids(9).map(()=>[]);
 function emit(g,t,n){if(t===25)return;const gs=children(g,t);let best=null,bscore=-1;for(const v of options(g,t,n)){let s=0;gs.forEach((h,j)=>s+=h.reduce((u,i)=>u+(preferred[i][t]===v[j]),0));if(s>bscore){best=v;bscore=s;}}
  gs.forEach((h,j)=>{const d=best[j],raw=c.trie[n].next[d],nn=c.trie[raw].letter===null?raw:0;h.forEach(i=>out[i].push(d));emit(h,t+1,nn);});}
 emit(ids(9),0,0);return {legal:true,out,states};}
function source(id,trial,b,unscaled=false){const language=trial%9<3?'en':'fi',c=code(id,language,trial),raw=P.source(trial,0),letters=raw.pt.map(s=>s.slice()),scale=unscaled?1:c.mean;
 // Same632 memberships/donor choices/fork-child draws. Convert every duration
 // and placement to letter coordinates; lengths are then exact tick frames.
 const events=b.baseline_events||b.events||[],applied=[];
 for(const e of events){const at=Math.max(1,Math.round(e.at/c.mean)),len=Math.max(1,Math.round(e.tokens.length/scale));letters[e.body].splice(at,len,...e.tokens.slice(0,len));applied.push({body:e.body,requested_tick:e.at,letter_at:at,letter_duration:len,donor:e.source,original_duration:e.tokens.length});}
 for(const e of b.edits||[]){const at=Math.max(0,Math.round(e.at/c.mean)),len=Math.max(1,Math.round(e.L/scale));for(const i of e.members)letters[i].splice(at,len,...e.tokens.slice(0,len));}
 const preferred=letters.map(s=>encode(c,s)),prefix=treePrefix(c,preferred);if(!prefix.legal)return {legal:false,id,trial,language,code:c,reason:'ILLEGAL_SOURCE: code automaton cannot realize published tick tree',states:prefix.states};
 const frames=[],pt=prefix.out.map((s,i)=>{const f=decode(c,s);let out=s.slice(),cursor=f.letters.length;
  if(f.terminal_prefix.length){const matching=c.table.map((v,a)=>({v,a})).filter(x=>f.terminal_prefix.every((d,j)=>x.v[j]===d));const q=matching.find(x=>x.a===letters[i][cursor])||matching[0];out.push(...q.v.slice(f.terminal_prefix.length));cursor++;}
  out.push(...encode(c,letters[i].slice(cursor)));out=out.slice(0,R.LENGTHS[i]);if(out.length!==R.LENGTHS[i])throw Error('short source');const frame=decode(c,out);if(!same(recode(c,frame),out))throw Error('code roundtrip');frames.push(frame);return out;});
 if(!same(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('coded tree');
 return {legal:true,code:c,pt,frames,book:b.book,language,source_receipt:{mean:c.mean,unscaled,tree_states:prefix.states,events:applied,tree_forced_ticks:25,endpoint:'complete letters plus legal terminal proper prefix'}};}
function codedKey(A,b,trial){const core=Core.key('RA12',{...b.key,read:b.key.read.slice(0,A)},trial);return B.key('K0',core,A,trial);}
function packet(id,trial,stage,b,core,unscaled=false){if(id==='K0'||id==='R_6_3')return B.packet({id,trial,stage},b,core);
 const p=source(id,trial,b,unscaled);if(!p.legal)return p;const k=codedKey(p.code.A,b,trial),enc=p.pt.map(s=>B.M.codec(k,s)),S=enc.map(x=>x.out);
 for(let i=0;i<9;i++)if(!same(B.M.codec(k,S[i],true).out,p.pt[i]))throw Error('deck roundtrip');
 return {id,trial,stage,control:false,key:k,output_class_F:k.output_class_F,pt:p.pt,S,H:B.canonical(S),book:b.book,language:p.language,guards:enc.reduce((s,x)=>s+x.guards,0),selected_guards:enc.reduce((s,x)=>s+x.selected_guards,0),code:p.code,frames:p.frames,source_receipt:p.source_receipt,source_hash:sha(p.pt),key_hash:sha(k)};}
function run(src,dst){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=-1,b,core;for(const q of jobs){if(Date.now()>Date.parse('2026-10-30T16:15:25Z'))throw Error('research deadline');if(q.trial!==last){({base:b,core}=B.base(q.trial,q.stage));last=q.trial;}const p=packet(q.id,q.trial,q.stage,b,core,q.unscaled);fs.writeSync(fd,JSON.stringify(p)+'\n');if(p.legal===false)continue;if(q.null){const n=Null.draw(p);fs.writeSync(fd,JSON.stringify({id:q.id+'_NULL',parent_id:q.id,trial:q.trial,stage:q.stage,control:true,S:n.S,H:B.canonical(n.S),null_receipt:n.null_receipt,output_class_F:p.output_class_F,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}}fs.closeSync(fd);}
module.exports={SPEC,arity,frequencies,code,encode,decode,recode,source,codedKey,packet,treePrefix,B,R,Null,ids,same,sha};if(require.main===module)run(...process.argv.slice(2));
