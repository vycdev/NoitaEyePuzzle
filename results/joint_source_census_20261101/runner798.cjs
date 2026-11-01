const clock798=()=>Number(process.hrtime.bigint())/1e9;
const cold798=clock798();Books.load();for(const b of Books.load())lex(b);
const coldSeconds798=clock798()-cold798;
const fd=fs.openSync(process.argv[3],'wx');let n=0,generation798=0,observation798=0,serialization798=0;
for(const job of cfg.jobs){
 if(!['BASELINE','CIRCULATION_URN','RECORD_LEMMA_FIELDS'].includes(job.law))throw Error('law allowlist');
 let stamp798=clock798();const q=make(job.law,job.trial);generation798+=clock798()-stamp798;if(q.book!==job.book||q.language!==job.language)throw Error('book join');
 if(job.expected_hash!==null&&q.source_hash!==job.expected_hash)throw Error('historical hash mismatch');
 stamp798=clock798();const bad=bad24(q.pt);observation798+=clock798()-stamp798;
 if(job.expected_bad!==undefined&&Boolean(bad.length)!==job.expected_bad)throw Error('bad-law mismatch');
 if(job.expected_violations!==null&&job.expected_violations!==undefined&&JSON.stringify(bad)!==JSON.stringify(job.expected_violations))throw Error('historical run witness mismatch');
 stamp798=clock798();fs.writeSync(fd,JSON.stringify({job,source:q,original_violations:bad})+'\n');serialization798+=clock798()-stamp798;
 if(++n%2048===0)console.log('798_REPLAY_PROGRESS',n);
}fs.closeSync(fd);console.log('798_REPLAY_DONE',n);
fs.writeFileSync(process.argv[3]+'.timing.json',JSON.stringify({input_jobs:cfg.jobs.length,output_sources:n,cold_book_lex_seconds:coldSeconds798,warm_generation_seconds:generation798,warm_observation_seconds:observation798,serialization_seconds:serialization798,one_persistent_node_process:true}));
