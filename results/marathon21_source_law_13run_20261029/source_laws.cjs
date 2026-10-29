'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),L=require('./laws.cjs'),path=require('path'),ROOT=path.resolve(__dirname,'../..');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const wordCache=new Map(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function wordStarts(book){if(wordCache.has(book.path))return wordCache.get(book.path);let starts=[],re=/(?:^| )([A-ZÄÖÅ]+) ([A-ZÄÖÅ]+)(?= )/g,m;
 while((m=re.exec(book.text))!==null){const off=m[0][0]===' '?1:0,a=m[1],b=m[2],at=m.index+off;if(a.length===b.length&&a.length>=1&&a.length<=6&&a[0]!==b[0]&&at+48<book.text.length)starts.push({at,width:a.length+1});re.lastIndex=m.index+off+a.length;}
 wordCache.set(book.path,starts);return starts;}
function make(law,base,trial){const book=Books.load()[trial%9],r=E.rng('source-donor',trial,law),words=law==='WORD'?wordStarts(book):null,reject={same_first:0,opening_tree:0};
 for(let attempt=1;attempt<=100000;attempt++){
  const pick=words?words[r.below(words.length)]:{at:r.below(book.text.length-48+1)},donor=Array.from(book.text.slice(pick.at,pick.at+48),c=>book.alphabet.indexOf(c));let other;
  if(law==='WORD'){const n=pick.width;other=donor.slice(n,2*n).concat(donor.slice(0,n),donor.slice(2*n));}
  else other=L.transform(law,donor,book.alphabet.length);
  if(donor[0]===other[0]){reject.same_first++;continue;}
  const pt=base.pt.map(s=>s.slice());pt[0].splice(24,48,...donor);pt[1].splice(24,48,...other);
  if(!same(tree(pt),R.PREFIX)){reject.opening_tree++;continue;}
  return {pt,source_law:law,source_plan:{pair:[0,1],anchor:24,length:48,donor_start:pick.at,word_width:pick.width||null,attempts:attempt,rejections:reject,eligible_starts:words?words.length:book.text.length-48+1,source_choice_bits:Math.ceil(Math.log2(words?words.length:book.text.length-48+1)),law_tag_bits:4,not_key_conditioned:true},baseline_source_hash:base.source_hash};
 }throw Error('source-only structural cap');}
module.exports={make};
