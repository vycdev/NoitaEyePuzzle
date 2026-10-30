'use strict';
const fs=require('fs'),path=require('path');
const root=path.join(__dirname,'generated/factory');
const books=require(root+'/scripts/repetition_structure_20261029.cjs').load();
fs.writeFileSync(process.argv[2],JSON.stringify(books.map(({id,language,alphabet,text})=>({id,language,alphabet,text}))),{flag:'wx'});
