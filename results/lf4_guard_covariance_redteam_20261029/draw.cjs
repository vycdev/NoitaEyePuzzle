'use strict';
// Only task-local definition factories; no historical encoder/measurement import.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),F=require('./factories.cjs');
const root=path.resolve(__dirname,'../..'),design=JSON.parse(fs.readFileSync(path.join(__dirname,'DESIGN.json')));
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function normalize(text,lang){let s=text,a=s.search(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(a>=0)s=s.slice(a+s.slice(a).indexOf('\n')+1);let b=s.search(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(b>=0)s=s.slice(0,b);return s.toUpperCase().replace(lang==='en'?/[^A-Z]+/g:/[^A-ZÄÖÅ]+/g,' ').trim();}
function select(start,n){const en=[],fi=[];for(let t=start;en.length<n/2||fi.length<n/2;t++){const v=t%9<3?en:fi;if(v.length<n/2)v.push(t);}return en.flatMap((x,i)=>[x,fi[i]]);}
function main(){const [dst,start0,n0]=process.argv.slice(2),start=+start0,n=+n0,books={};
 for(const b of design.books){const raw=fs.readFileSync(path.join(root,b.path));if(sha(raw)!==b.sha256||raw.length!==b.bytes)throw Error('book pin');books[b.language]={...b,text:normalize(raw.toString('utf8'),b.language),alphabet:design.alphabet[b.language]};}
 const fd=fs.openSync(dst,'wx');for(const trial of select(start,n)){const language=trial%9<3?'en':'fi',b=books[language],key=F.key8(trial,b.alphabet.length),pairs=[];
 for(const [j,lens] of [[0,[0,0]],[1,[3,8]],[2,[8,3]],[3,[32,32]]]){const r=F.rng(crypto.createHash('sha256').update(JSON.stringify([343000000,'natural-source',trial,j])).digest().readUInt32LE(0)),offsets=[];
 const seq=lens.concat(96).map(L=>{const at=r.below(b.text.length-L+1);offsets.push(at);return Array.from(b.text.slice(at,at+L),c=>b.alphabet.indexOf(c));});pairs.push({pair:j,lengths:lens,offsets,left:seq[0],right:seq[1],suffix:seq[2]});}
 fs.writeSync(fd,JSON.stringify({trial,language,book:b.book,alphabet:b.alphabet,normalized_book_sha256:sha(b.text),key,pairs})+'\n');}fs.closeSync(fd);
}
module.exports={select,normalize};if(require.main===module)main();
