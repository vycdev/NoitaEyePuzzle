'use strict';
const fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..');
process.env.NOITA_DATA_ROOT=ROOT;
const B=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const out=B.load().map(b=>{
 const counts=Array(b.alphabet.length).fill(0);for(const c of b.text)counts[b.alphabet.indexOf(c)]++;
 return {path:b.path,language:b.language,sha256:b.sha256,alphabet:b.alphabet,n:b.text.length,counts,rank:counts.map((v,i)=>i).sort((a,b)=>counts[b]-counts[a]||a-b)};
});
const result={before_packets:true,books:out};
fs.writeFileSync(process.argv[2]||__dirname+'/generated/source_prior_replay.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
if(JSON.stringify(result)!==JSON.stringify(JSON.parse(fs.readFileSync(__dirname+'/SOURCE_PRIOR.json'))))throw Error('public-source prior replay');
console.log('PASS: all nine complete-book count/rank priors regenerate exactly');
