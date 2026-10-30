'use strict';
// Exact named-definition extraction, avoiding historical modules' broad imports.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),vm=require('vm');
const ROOT=path.resolve(__dirname,'../..'),ids=n=>Array.from({length:n},(_,i)=>i);
const sha=x=>crypto.createHash('sha256').update(typeof x==='string'||Buffer.isBuffer(x)?x:JSON.stringify(x)).digest('hex');
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n)}}}
function tagged(...tags){return rng(crypto.createHash('sha256').update(JSON.stringify(tags)).digest().readUInt32LE())}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('exact mismatch')};
const R={ids,shuffle,sample:(a,n,r)=>shuffle(a,r).slice(0,n),eq,assert:(v,m)=>{if(!v)throw Error(m)},A:{rng},LENGTHS:[98,102,117,101,136,123,118,119,113],PREFIX:[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20],lcp:(a,b)=>{let t=0;while(t<Math.min(a.length,b.length)&&a[t]===b[t])t++;return t}};
const OPEN=[24,24,24,5,9,5,20,20,20],reads=[];
function read(file){let p=path.resolve(ROOT,file);if(p.includes('/scratch/')||/step370|marathon22|\/data\/derived\//i.test(p))throw Error('forbidden');reads.push(p);return fs.readFileSync(p,'utf8')}
function extract(file,start,end){const t=read(file),a=t.indexOf(start),b=t.indexOf(end,a);if(a<0||b<0)throw Error('extract');return t.slice(a,b)}
const context={R,ids,shuffle,rand:(...tags)=>tagged(109000000,...tags),K:{makeKey:(m,A,trial)=>({read:shuffle(ids(83),rng(202610290543+400000000+trial*109)).slice(0,A)})}};
vm.createContext(context);vm.runInContext(extract('results/marathon18_late_resync_20261029/tc109.cjs','function makeKey(','\nfunction codec(')+'\nthis.makeKey=makeKey;',context);
const old={rng:(...tags)=>tagged(271000000,...tags),ids};vm.createContext(old);vm.runInContext(extract('results/marathon18_late_resync_20261029/encoders.cjs','function key(','\nfunction engine(')+'\nthis.key=key;',old);
function key(reader,trial,A){const b=context.makeKey({m:16,level:3,c:.015673386,trial},A);let k=old.key('RA12',b,trial);return {...k,id:reader,H:reader==='LF4'?3:0,coeff:[1,1,1],K:0}}
let books;
function load(){if(books)return books;const proto=JSON.parse(read('results/fingerprint_catalogue_20261029/PROTOCOL.json'));books=proto.source.books.map(b=>{const root=process.env.NOITA_DATA_ROOT||'/Users/vycdev/code/NoitaEyePuzzle',p=path.resolve(root,b.path),raw=fs.readFileSync(p);reads.push(p);if(sha(raw)!==b.sha256)throw Error('book pin');let text=raw.toString('utf8'),a=text.search(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(a>=0)text=text.slice(a+text.slice(a).indexOf('\n')+1);a=text.search(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(a>=0)text=text.slice(0,a);text=text.toUpperCase().replace(b.language==='en'?/[^A-Z]+/g:/[^A-ZÄÖÅ]+/g,' ').trim();return {...b,actual_path:p,text,alphabet:b.language==='en'?'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '}});return books}
function natural(trial,rate=0){const b=load()[trial%9],r=rng(202610292314+300000000+trial*107),A=b.alphabet.length,start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x)),pt=R.LENGTHS.map(n=>base.slice(0,n)),pair=ids(9).map(()=>Array(9).fill(0));let k=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){const parent=ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));const groups=[],done=new Set();for(let a of parent)if(!done.has(a)){const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g)}if(groups.length>1){const letters=R.sample(ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>pt[j][t]=letters[q]))}else if(parent.length>1){const v=pt[parent[0]][t];parent.forEach(j=>pt[j][t]=v)}}}
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<rate){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a}
 return {pt,book:{id:b.book,language:b.language,start},alphabet:b.alphabet,base}
}
function historical(trial){const p=natural(trial,12),b=load()[trial%9],r=rng(202610290103+500000000+trial*137),rr=rng(202610290201+700000000+trial*151),originalL=24+r.below(17),source=r.below(b.text.length-originalL),L=Math.min(originalL,30),tokens=Array.from(b.text.slice(source,source+L),x=>b.alphabet.indexOf(x)),events=[];
 for(let i=0;i<9;i++){const on=r.below(1000000)<600000;if(on){const at=OPEN[i]+1+r.below(p.pt[i].length-OPEN[i]-originalL);if(![1,2].includes(i))events.push({phrase:0,body:i,at,source,tokens})}}
 [1,2].forEach((body,k)=>{const lo=OPEN[body]+1,hi=p.pt[body].length-L-[30,35][k],at=lo+rr.below(hi-lo+1);for(const pos of [at,at+[30,35][k]])events.push({phrase:0,body,at:pos,source,tokens})});for(const e of events)p.pt[e.body].splice(e.at,L,...tokens);return {...p,events}
}
// Single derived source: remove optional independent edits; preserve every quote
// in the fixed high-dose catalogue plan, including all four cross offsets.
function derived(trial){const p=natural(trial,0),motif=p.base.slice(210,240),events=[];for(let i=0;i<9;i++)for(const at of i===4?[29,64]:[26,56]){p.pt[i].splice(at,30,...motif);events.push({body:i,at,tokens:motif})}eq(p.pt.flatMap((s,i)=>p.pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);return {...p,events,law:'PROTECTED_QUOTE_COMPLETION',source_parameters:{extra_substitution_rate:0,quote_length:30,copies_per_body:2,quote_source_offset:210,ordinary_starts:[26,56],carrier_body:4,carrier_starts:[29,64],copy_distances:[30,35]}}}
function enc(k,seq){let d=k.deck.slice(),h=[0,0,0],last=-1,out=[];const A=k.read.length,spare=ids(83).find(i=>!k.read.includes(i));for(const a of seq){let q=k.read[k.id==='LF4'?((h[0]+h[1]+h[2]-a)%A+A)%A:a];if(d[q]===last)q=spare;const c=d[q];if(c===last)throw Error('double');out.push(c);last=c;d=k.actions[a].map(p=>d[p]);h=[h[1],h[2],a]}return out}
module.exports={ROOT,ids,sha,rng,tagged,shuffle,R,OPEN,read,extract,load,key,natural,historical,derived,enc,reads};
