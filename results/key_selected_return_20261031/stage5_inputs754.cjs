'use strict';
const fs=require('fs'),S=require('../sticky_class_dose_20261030/source748.cjs');
let books=S.Books.load(),out=[];for(const b of books){const counts=Array(b.alphabet.length).fill(0);for(const c of b.text)counts[b.alphabet.indexOf(c)]++;out.push({book:b.book,language:b.language,alphabet:b.alphabet,sha256:b.sha256,characters:b.text.length,pi:counts.map(n=>n/b.text.length)});}fs.writeFileSync(process.argv[2],JSON.stringify(out));
