process.stderr.write('786_NODE_ENTRY\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),Module=require('module');
const D=__dirname,L1='/Users/vycdev/code/NoitaEyePuzzle',OLD=L1+'/results/marathon37_20261030/generated/closure/vendor',PFILE=OLD+'/scripts/fingerprint_catalogue_20261029.cjs';
function expose(file,extra,transform=x=>x){const m=new Module(file,module);m.filename=file;m.paths=Module._nodeModulePaths(path.dirname(file));require.cache[file]=m;m._compile(transform(fs.readFileSync(file,'utf8'))+'\n'+extra,file);return m.exports;}
const PF=expose(PFILE,'module.exports.bindBooks=x=>books=x;');
const Old=require(L1+'/results/marathon37_20261030/source743.cjs'),Books=Old.Books,rawBooks=Books.load(),originalLoad=Books.load;
const SourceOld=require(L1+'/results/marathon42_20261031/source781.cjs');
let active=rawBooks;
Books.load=()=>active;PF.bindBooks(rawBooks);
const srcFile=L1+'/results/marathon42_20261031/source781.cjs';
const tm=new Module(srcFile+'.786',module);tm.filename=srcFile+'.786';tm.paths=Module._nodeModulePaths(path.dirname(srcFile));
let code=fs.readFileSync(srcFile,'utf8').replace("require('../marathon37_20261030/source743.cjs')",'require('+JSON.stringify(L1+'/results/marathon37_20261030/source743.cjs')+')');
code=code.replace('function lex(book){if(cache.has(book.book))return cache.get(book.book);','function lex(book){if(book.word_units)return Array.from(book.text,(text,at)=>({text,at}));if(cache.has(book.book))return cache.get(book.book);');
code=code.replace('781000000,...tag','786000000,...tag').replace('function words(n){return','function words(n){n*=book.token_scale||1;return').replace('function passage(n){let','function passage(n){n*=book.token_scale||1;let');
tm._compile(code,tm.filename);const Token=tm.exports;
const TOK=new Map();
function tokenBooks(V){if(TOK.has(V))return TOK.get(V);const z=rawBooks.map(b=>{const words=SourceOld.lex(b).map(w=>w.text.trim().toLocaleLowerCase('fi-FI')),freq=new Map(),first=new Map();words.forEach((w,i)=>{freq.set(w,(freq.get(w)||0)+1);if(!first.has(w))first.set(w,i);});const vocab=[...freq.keys()].sort((a,b)=>freq.get(b)-freq.get(a)||first.get(a)-first.get(b)).slice(0,V),index=new Map(vocab.map((w,i)=>[w,i])),units=words.filter(w=>index.has(w)),alphabet=Array.from({length:V},(_,i)=>String.fromCharCode(256+i)).join(''),text=units.map(w=>alphabet[index.get(w)]).join(''),mean=units.reduce((n,w)=>n+w.length,0)/units.length,scale=Math.round(mean);return {...b,text,alphabet,word_units:true,V,vocab,counts:vocab.map(w=>freq.get(w)),total_words:words.length,retained:units.length,mean_letters:mean,token_scale:scale};});TOK.set(V,z);return z;}
function bind(V){active=V?tokenBooks(V):rawBooks;PF.bindBooks(active);}
function make(law,trial,V=0){bind(V);const s=(V?Token:SourceOld).make(law,trial),b=active[trial%9];return {...s,A:b.alphabet.length,book:b.book,language:b.language,token_scale:V?b.token_scale:1,V:V||null};}
const MP=L1+'/results/eye_map_source_20261030',Mach=require(MP+'/machine740.cjs'),TC=require(MP+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs'),Core=require(MP+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030/core.cjs');
function keys(A,trial){const base=TC.makeKey({m:16,level:3,c:.015673386,trial},A),core=Core.key('RA12',base,trial);return Object.fromEntries(['K0','R_6_3','IRREG_R6_3'].map(a=>[a,Mach.key(a,core,A,trial)]));}
function beat(){if(process.env.CPU786_PATH)fs.writeFileSync(process.env.CPU786_PATH,String((process.cpuUsage().user+process.cpuUsage().system)/1e6));}
const [mode,input,output]=process.argv.slice(2);const jobs=input?JSON.parse(fs.readFileSync(input)):[];
if(fs.existsSync(D+'/generated/RETIRE_FIRST_COHORT')&&input&&/pilot|main/.test(input))throw Error('RETIRED_PROTOCOL: complete boundary rehearsal and redraw every study cohort; preserve this attempt without credit');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
if(mode==='books'){fs.writeFileSync(output,JSON.stringify({books:rawBooks,word_books:Object.fromEntries([41,82,83].map(V=>[V,tokenBooks(V)]))}));}
else if(mode==='adapter'){
 const out=[];process.env.EDIT_NAMESPACE='781000000';bind(0);
 for(const j of jobs){const original=SourceOld.make('BASELINE',j.trial),adapted=Token.make('BASELINE',j.trial);Old.R.eq(original,adapted);Old.R.eq(adapted.pt,j.pt);out.push({trial:j.trial,exact_source_bytes:JSON.stringify(original)===JSON.stringify(adapted),pt:adapted.pt,source_hash:sha(adapted)});beat();}fs.writeFileSync(output,JSON.stringify(out));
}else{
 const fd=fs.openSync(output,'wx');
 const af=fs.openSync(output+'.attempts.jsonl','wx');
 for(const j of jobs){let trial=j.trial,ss={},attempts=0,failed={};
  if(mode==='sources'){
   for(const v of (j.sources||[])){
    let t=trial;
    for(;;){const s=make(v.law,t,v.V),bad=Token.bad24(s.pt);fs.writeSync(af,JSON.stringify({index:j.index,cell:v.id,trial:t,accepted:!bad.length,source_hash:sha(s),bad})+'\n');attempts++;beat();
     if(!bad.length){ss[v.id]=s;break;}failed[v.id]=(failed[v.id]||0)+1;t+=9;
    }
   }
  }else if(mode==='accepted'){
   for(;;){ss={};const bad={};for(const v of j.sources||[]){ss[v.id]=make(v.law,trial,v.V);const z=Token.bad24(ss[v.id].pt);if(z.length){bad[v.id]=z;failed[v.id]=(failed[v.id]||0)+1;}}
    fs.writeSync(af,JSON.stringify({index:j.index,trial,accepted:!Object.keys(bad).length,bad,hashes:Object.fromEntries(Object.entries(ss).map(([a,s])=>[a,sha(s)]))})+'\n');attempts++;beat();if(!Object.keys(bad).length)break;trial+=9;
   }
  }else for(const v of (j.sources||[]))ss[v.id]=make(v.law,trial,v.V);
  const kk={};for(const A of (j.alphabets||[]))kk[A]=keys(A,trial);fs.writeSync(fd,JSON.stringify({...j,trial,sources:ss,keys:kk,internal_attempts:attempts,internal_failures:failed})+'\n');beat();
 }fs.closeSync(fd);fs.closeSync(af);
}
fs.writeFileSync(output+'.pins.json',JSON.stringify(Object.keys(require.cache).filter(p=>fs.existsSync(p)).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')})),null,2)+'\n');beat();
