'use strict';
const fs=require('fs'),P=__dirname,V=P+'/generated/closure/vendor',B=require(V+'/scripts/repetition_structure_20261029.cjs');
fs.writeFileSync(P+'/generated/books.json',JSON.stringify(B.load()));
