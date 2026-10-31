'use strict';
const fs=require('fs'),path=require('path'),R=path.resolve(__dirname,'../..'),p=R+'/notes/RETURN_TIE_STATISTIC_20261031.md';let s=fs.readFileSync(p,'utf8');
const words=['earlier','end','final','ended','Unedited','and','from','reproduces','All','all','owner','threads','quoted','Exactly','has','events','share','adds','in','reaches','old','had','under','froze','cell','are','with','FRAME','The','near','within','sides','Of','nominal','at','before','exactly','include','both','leaves','equality','triple','rates','but','the','lag','maps','into','tie','among','only','code'];
for(const w of words)s=s.replace(new RegExp('\\b'+w+'(?=[0-9])','g'),w+' ');
s=s.replace(/(\d)(minutes|resamples|simulations)\b/g,'$1 $2').replace(/\[ ([^\]\n]+) \]/g,'[$1]').replace(/\bis\.(\d)/g,'is .$1').replace(/\bin\{/g,'in {').replace(/\bpath\{/g,'path {').replace(/<=\.35/g,'<= .35').replace(/>=\.60/g,'>= .60');fs.writeFileSync(p,s);
let md=R+'/results/return_tie_statistic_20261031/REPRODUCE.md',r=fs.readFileSync(md,'utf8');let a=r.indexOf('Read-only replay commands'),b=r.indexOf('Scripts and artifacts');if(a<0||b<0)throw Error('section');r=r.slice(0,a)+`Read-only replay commands preserve the frozen receipts, use a fresh 900-second replay window, and put receipts in a separate new child. They retain every scientific parameter, sample and repair state. Run these from the repository root in a non-login shell:

\`\`\`
node --single-threaded --v8-pool-size=1 results/return_tie_statistic_20261031/launch758.cjs replay758.py:seeds:seed_review_2
node --single-threaded --v8-pool-size=1 results/return_tie_statistic_20261031/launch758.cjs replay758.py:tables:table_review_2
\`\`\`

Use another unused child name for another replay. replay758.py changes only delivery clock/output destinations, never features, fitting, gates, the Eye evaluation or the original receipts. The seed replay regenerates8 complete balanced packets and independently recounts16 synthetic feature tables. The table checker refits models and rebuilds14 primary/late tables, including the real finalizer and exact-count supplement, with canonical JSON equality; it reuses the single stored Eye feature evaluation. late758.py and late_delivery758.cjs have their own completed empty-directory comparisons for later descriptive tables. Original scripts protect existing fresh/replay directories from overwrite. The all-table wrapper must find the original ignored bulk listed in GENERATED_MANIFEST; if it is unavailable, regenerate public sources and fresh758 packets under the original pinned laws and seeds in an isolated output tree, preserving existing artifacts.

`+r.slice(b);fs.writeFileSync(md,r);console.log('Report prose and replay instructions finalized.');
