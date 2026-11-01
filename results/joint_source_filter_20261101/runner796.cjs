const fd=fs.openSync(process.argv[3],'wx');let n=0;
for(const job of cfg.jobs){
 if(!['BASELINE','CIRCULATION_URN','RECORD_LEMMA_FIELDS'].includes(job.law))throw Error('law allowlist');
 const q=make(job.law,job.trial);if(q.book!==job.book||q.language!==job.language)throw Error('book join');
 if(job.expected_hash!==null&&q.source_hash!==job.expected_hash)throw Error('historical hash mismatch');
 const bad=bad24(q.pt);
 if(job.expected_bad!==undefined&&Boolean(bad.length)!==job.expected_bad)throw Error('bad-law mismatch');
 if(job.expected_violations!==null&&job.expected_violations!==undefined&&JSON.stringify(bad)!==JSON.stringify(job.expected_violations))throw Error('historical run witness mismatch');
 fs.writeSync(fd,JSON.stringify({job,source:q,original_violations:bad})+'\n');
 if(++n%2048===0)console.log('796_REPLAY_PROGRESS',n);
}fs.closeSync(fd);console.log('796_REPLAY_DONE',n);
