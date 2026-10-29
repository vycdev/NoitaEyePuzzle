'use strict';
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process'),{finalize}=require('./exporter.cjs');
const path='results/saved_bank_symmetry_redteam_20261029/generated/finalizer_rehearsal.jsonl';
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function make(packets,opts={}){let data=packets.map(x=>JSON.stringify(x)+'\n').join('');let footer={type:'footer',packets:packets.length,rows:packets.reduce((n,x)=>n+x.runs.length,0),content_sha256:hash(data),discrepancies:0,...opts};return data+JSON.stringify(footer)+'\n'}
const row={pair:[0,1],offset:0,start:1,length:24};const p={type:'packet',identity:'fixture/232000000',runs:[row]};const expected=[p.identity],checks={};
function test(name,data,exit,want){fs.writeFileSync(path,data);try{finalize(path,expected,exit);if(!want)throw Error('unexpected acceptance '+name);checks[name]='accepted'}catch(e){if(want||e.message.startsWith('unexpected'))throw e;checks[name]=e.message}}
let valid=make([p]);test('success',valid,0,true);test('writer_exit',valid,7,false);test('incomplete_writer',valid.split('\n')[0]+'\n',5,false);test('missing_packet',make([]),0,false);test('duplicate_packet',make([p,p]),0,false);test('duplicate_row',make([{...p,runs:[row,row]}]),0,false);test('truncated_jsonl',valid.slice(0,-1),0,false);test('hash_mismatch',make([p],{content_sha256:'bad'}),0,false);test('discrepancy',make([p],{discrepancies:1}),0,false);
const child=cp.spawnSync(process.execPath,[require.resolve('./exporter.cjs'),'writer-incomplete',path],{stdio:'inherit'});try{finalize(path,expected,child.status);throw Error('incomplete accepted')}catch(e){if(e.message!=='writer exit')throw e;checks.actual_incomplete_writer_exit=child.status}
fs.writeFileSync('results/saved_bank_symmetry_redteam_20261029/FINALIZER_TESTS.json',JSON.stringify({status:'PASS',checks},null,2)+'\n');console.log(checks);
