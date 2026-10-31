process.stderr.write('767_REFERENCE_IMPORT_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
const fs=require('fs'),crypto=require('crypto'),path=require('path'),readline=require('readline');
const P=path.resolve(__dirname,'../whole_window_source_20261031'),source=require(P+'/source757.cjs'),pack=require(P+'/laws757.cjs');
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
async function main(){for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){let q=JSON.parse(line);process.stdout.write(JSON.stringify({source_sha256:sha(P+'/source757.cjs'),pack_sha256:sha(P+'/laws757.cjs'),source_imported:typeof source.literal==='function',pack_imported:typeof pack.make==='function',whole_final_text_check:q.source?pack.check(q.source):null})+'\n');}}main();
