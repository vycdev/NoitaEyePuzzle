'use strict';
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process'),C=require('./census.cjs');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function identity(x){return [x.id,x.language,x.stage,x.trial].join('/')}
function write(path,packets,inject=''){
 let fd=fs.openSync(path,'w'),rows=0,n=0,content='';
 try{for(const p of packets){let r=C.packetRows(p);let record={type:'packet',identity:identity(p.x),characters:r.characters,runs:r.rows};let line=JSON.stringify(record)+'\n';fs.writeSync(fd,line);content+=line;rows+=r.rows.length;n++;}
  if(inject==='incomplete')return 5;
  let footer=JSON.stringify({type:'footer',packets:n,rows,content_sha256:hash(content),discrepancies:0})+'\n';fs.writeSync(fd,footer);
 }finally{fs.closeSync(fd)}return 0;
}
function finalize(path,expected,exit){
 if(exit!==0)throw Error('writer exit');let data=fs.readFileSync(path,'utf8');if(!data.endsWith('\n'))throw Error('truncated JSONL');
 let lines=data.slice(0,-1).split('\n');let objs=lines.map(x=>JSON.parse(x));let footer=objs.pop();if(footer.type!=='footer')throw Error('missing footer');
 let packets=objs.filter(x=>x.type==='packet');if(packets.length!==objs.length)throw Error('bad row');
 let ids=packets.map(x=>x.identity);if(new Set(ids).size!==ids.length)throw Error('duplicate packet');
 let seenRows=new Set();for(const p of packets)for(const r of p.runs){let key=[p.identity,...r.pair,r.offset,r.start,r.length].join('/');if(seenRows.has(key))throw Error('duplicate row');seenRows.add(key)}
 if(!C.equal([...ids].sort(),[...expected].sort()))throw Error('missing or unexpected packet');
 if(footer.packets!==packets.length||footer.rows!==seenRows.size)throw Error('row count');
 if(footer.discrepancies!==0)throw Error('discrepancy');if(footer.content_sha256!==hash(lines.slice(0,-1).join('\n')+'\n'))throw Error('hash mismatch');
 return {status:'PASS',packets:packets.length,rows:seenRows.size,bytes:Buffer.byteLength(data),sha256:hash(data),writer_exit:exit,footer};
}
function run(path,mode){let child=cp.spawnSync(process.execPath,[__filename,'writer',path,mode],{stdio:'inherit',env:{...process.env,OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1'}});let expected=JSON.parse(fs.readFileSync('results/saved_bank_symmetry_census_20261029/SELECTOR.json')).filter((x,i,a)=>mode==='full'||a.filter((y,j)=>j<i&&y.id===x.id&&y.language===x.language).length<2).map(identity);
 let seal=finalize(path,expected,child.status);fs.writeFileSync(path+'.seal.json',JSON.stringify(seal,null,2)+'\n');console.log(JSON.stringify(seal));}
if(require.main===module){let [mode,path,which]=process.argv.slice(2);if(mode==='writer-incomplete'){process.exitCode=write(path,C.packets().slice(0,1),'incomplete')}else if(mode==='writer'){let p=C.packets();if(which==='pilot'){let count={};p=p.filter(z=>{let k=z.x.id+'/'+z.x.language;count[k]=(count[k]||0)+1;return count[k]<=2})}process.exitCode=write(path,p)}else if(mode==='run')run(path,which);else throw Error('mode')}
module.exports={write,finalize,identity};
