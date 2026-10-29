'use strict';
// Shared 304 factory/null and 271 source; local emission and source edits.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..');
const source=require('../cg8_independent_redteam_20261029/source329.cjs');
const tc=require('../cg8_independent_redteam_20261029/tc109.cjs');
const factory=require('../marathon20_mergeable_decks_20261029/encoders.cjs');
const nul=require('../marathon20_mergeable_decks_20261029/block_null.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([337000000,...tags])).digest().readUInt32LE();return n=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n)}}
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function edited(law,base,trial){let book=Books.load()[trial%9],r=rng('source-donor',trial,law),words=[];
 if(law==='WORD'){let re=/(?:^| )([A-ZÄÖÅ]+) ([A-ZÄÖÅ]+)(?= )/g,m;while((m=re.exec(book.text))!==null){let off=m[0][0]===' '?1:0,a=m[1],b=m[2],at=m.index+off;if(a.length===b.length&&a.length>=1&&a.length<=6&&a[0]!==b[0]&&at+48<book.text.length)words.push({at,width:a.length+1});re.lastIndex=m.index+off+a.length}}
 let reject={same_first:0,opening_tree:0};for(let attempt=1;attempt<=100000;attempt++){let pick=law==='WORD'?words[r(words.length)]:{at:r(book.text.length-47)},d=Array.from(book.text.slice(pick.at,pick.at+48),c=>book.alphabet.indexOf(c)),e=d.slice();
 if(law==='AS2')for(let i of [0,8])[e[i],e[i+1]]=[e[i+1],e[i]];
 if(law==='ROT4')for(let i of [0,8])e.splice(i,4,...e.slice(i+1,i+4),e[i]);
 if(law==='WORD'){let n=pick.width;e.splice(0,2*n,...d.slice(n,2*n),...d.slice(0,n))}
 if(law==='MOVE8')e.splice(0,8,...d.slice(2,8),...d.slice(0,2));
 if(law==='DIST12')e.splice(0,12,...d.slice(10,12),...d.slice(2,10),...d.slice(0,2));
 if(law==='BLOCK8')e.splice(0,8,...d.slice(4,8),...d.slice(0,4));
 if(d[0]===e[0]){reject.same_first++;continue}let pt=base.pt.map(s=>s.slice());pt[0].splice(24,48,...d);pt[1].splice(24,48,...e);if(JSON.stringify(tree(pt))!==JSON.stringify(R.PREFIX)){reject.opening_tree++;continue}return {pt,source_law:law,source_plan:{pair:[0,1],anchor:24,length:48,donor_start:pick.at,word_width:pick.width||null,attempts:attempt,rejections:reject,eligible_starts:law==='WORD'?words.length:book.text.length-47,source_choice_bits:Math.ceil(Math.log2(law==='WORD'?words.length:book.text.length-47)),law_tag_bits:4,not_key_conditioned:true},baseline_source_hash:sha(base.pt)} }throw Error('source cap')}
function enc(k,seq){let d=k.deck.slice(),last=-1,h=[0,0,0],out=[],guards=0,changed=0,A=k.read.length,spare=d.findIndex((_,i)=>!k.read.includes(i));for(let a of seq){let sites=k.read.map((_,i)=>k.id==='LF4'?k.read[((h[0]+h[1]+h[2]-i)%A+A)%A]:k.read[i]),pos=d.indexOf(last),c=d[sites[a]];if(sites.includes(pos)){guards++;if(pos===sites[a]){c=d[spare];changed++}}if(c===last)throw Error('double');out.push(c);last=c;d=k.actions[a].map(p=>d[p]);if(k.id==='LF4')h=[h[1],h[2],a]}return {out,guards,changed}}
let jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx'),prev=-1,base,basekey,lawprev,src;
for(let job of jobs){let [law,reader]=job.id.split('_');if(prev!==job.trial){let q={id:'TB3',trial:job.trial,source_trial:job.trial,key_trial:job.trial,m:16,level:3,c:.015673386,stage:job.stage};base=source.editedSource(q);basekey=tc.makeKey(q,base.alphabet.length);prev=job.trial;lawprev=null}if(lawprev!==law){src=edited(law,base,job.trial);lawprev=law}let k=factory.key(reader,basekey,job.trial),o=src.pt.map(p=>enc(k,p)),S=o.map(x=>x.out),H=D.detect(S).canonical;let z={...job,...src,reader,S,key:k,H,trace:o.map(({guards,changed})=>({guards,changed})),language:job.trial%9<3?'en':'fi',book:base.book,source_hash:sha(src.pt),base_key_hash:sha(basekey),key_hash:sha(k)};fs.writeSync(fd,JSON.stringify(z)+'\n');if(job.make_null){let v=nul.draw(z);fs.writeSync(fd,JSON.stringify({...job,id:job.id+'_NULL',parent_id:job.id,control:true,S:v.S,H:D.detect(v.S).canonical,language:z.language,book:z.book,source_hash:z.source_hash,null_receipt:v.null_receipt})+'\n')}}fs.closeSync(fd);
