'use strict';
const fs=require('fs'),path=require('path'),X=require('./recount.cjs');
const root=__dirname, gen=path.join(root,'generated'), hist='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/forced_plaintext_skeleton_20261030/generated';
const copy=x=>JSON.parse(JSON.stringify(x));
function insist(x,m){if(!x)throw Error(m)}
function rehashedFault(name,mutate,validate,obj){const q=copy(obj);mutate(q);const envelope={value:q,sha256:X.hash(JSON.stringify(q))};insist(envelope.sha256===X.hash(JSON.stringify(envelope.value)),'rehash');let caught=false;try{validate(envelope.value)}catch(e){caught=true}insist(caught,'missed '+name);return name;}
async function main(){let packet=(await X.readPackets(path.join(hist,'pilot1','packets.jsonl'),1))[0];const original=copy(packet),known=copy(X.row(packet));
 const validatePacket=p=>{insist(p.trial===original.trial,'seed');X.row(p);};
 let faults=[];faults.push(rehashedFault('seed',q=>q.trial++,validatePacket,packet));faults.push(rehashedFault('packet',q=>q.S[0][50]=(q.S[0][50]+1)%83,validatePacket,packet));faults.push(rehashedFault('key',q=>{[q.key.deck[0],q.key.deck[1]]=[q.key.deck[1],q.key.deck[0]]},validatePacket,packet));
 // Synthetic planted copy with token assertions and a modified event tests the plant audit.
 let planted=(await X.readPackets(path.join(hist,'pilot1','packets.jsonl'))).find(p=>p.level===5);faults.push(rehashedFault('plant',q=>q.events[0].tokens[0]++,p=>X.row(p),planted));
 const clean=r=>{let y=copy(r);delete y.packet;return y;};
 const checkRow=r=>insist(X.eq(clean(r),clean(X.row(original))),'recomputed row');
 for(const [name,mut] of [['score',q=>q.max++],['union',q=>q.at97.all++]])faults.push(rehashedFault(name,mut,checkRow,known));
 let demo={values:[96,96,97,420,421],rank:97,denominator:867,repair:421,prose:'rank 97; repair 421; denominator 867'};
 const validateDemo=q=>{let sorted=q.values.slice().sort((a,b)=>a-b),rank=sorted[2];insist(q.rank===rank,'rank');insist(q.denominator===1027-X.OPEN.reduce((a,b)=>a+b+1,0),'denominator');insist(q.repair===421,'repair');insist(q.prose===`rank ${rank}; repair ${q.repair}; denominator ${q.denominator}`,'prose')};
 validateDemo(demo);for(const [n,mut] of [['rank',q=>q.rank++],['repair',q=>q.repair++],['denominator',q=>q.denominator++],['prose',q=>q.prose+='x']])faults.push(rehashedFault(n,mut,validateDemo,demo));
 // Serialized independent packet enters both detectors, row, mock comparison, prose, and empty rebuild.
 const fixture={packet,expected:clean(known),demo};fs.mkdirSync(path.join(gen,'fixture'),{recursive:true});fs.writeFileSync(path.join(gen,'fixture','input.json'),JSON.stringify(fixture));
 function build(dst){fs.mkdirSync(dst,{recursive:false});const f=JSON.parse(fs.readFileSync(path.join(gen,'fixture','input.json'))),r=clean(X.row(f.packet));insist(X.eq(r,f.expected),'fixture comparison');validateDemo(f.demo);let statement=`trial ${r.trial}: max ${r.max}, union ${r.at97.all}, rank ${f.demo.rank}, repair ${f.demo.repair}, denominator ${f.demo.denominator}`;let out={row:r,mock_comparison:true,prose:statement};fs.writeFileSync(path.join(dst,'result.json'),JSON.stringify(out));return out;}
 for(const dir of ['fixture-build','fixture-rebuild']){const d=path.join(gen,dir);if(fs.existsSync(d))fs.rmSync(d,{recursive:true});}let a=build(path.join(gen,'fixture-build')),b=build(path.join(gen,'fixture-rebuild'));insist(X.eq(a,b),'empty fixture rebuild');
 // The same numerical finalizer is used on a serialized, score-independent fixture cohort.
 const one=(all,plant)=>({all,post:all,plant,plant_post:plant});let groups=[];for(let l of X.LEVELS)for(let j=0;j<8;j++)groups.push({level:l,repeat:{all:5,post:5},scores:[],H:[],at97:one(l?4:5,l?4:0),at421:one(l?4:5,l?4:0)});
 const cal=Array.from({length:1999},(_,i)=>({max:i<1980?96:97}));
 function fixtureReport(g){let v=X.numericalReport(cal,g,g);return {numbers:v,prose:`rank ${v.rank}, threshold ${v.threshold}, repair ${v.repair}, validity ${v.pilot1.verdict}, power10 ${v.pilot1.power10}, power20 ${v.pilot1.power20}`};}
 const before=fixtureReport(groups);groups[8].at97.all=5;const after=fixtureReport(groups);insist(before.numbers.pilot1.verdict==='UNPOWERED'&&after.numbers.pilot1.verdict==='ESTIMATOR_INVALID','sensitivity');insist(before.prose!==after.prose,'prose sensitivity');
 const fakeReport={input:{cal,groups},output:after};function validateReport(q){insist(X.eq(fixtureReport(q.input.groups),q.output),'report recomputation')};validateReport(fakeReport);
 for(const [n,mut] of [['computed_rank',q=>q.output.numbers.rank++],['computed_repair',q=>q.output.numbers.repair=999],['computed_prose',q=>q.output.prose+='x']])faults.push(rehashedFault(n,mut,validateReport,fakeReport));
 const D=require('./comparator.cjs'),s0=Array.from({length:72},(_,i)=>i%17),s1=s0.map(v=>(v+24)%83),s2=s0.map(v=>(v+45)%83),detfixture=[s0,s1,s2];const independent=X.detect(detfixture), comparator=D.detect(detfixture);insist(X.eq(X.canon(independent.H),X.canon(comparator.H))&&independent.H.length>2,'detector fixture');
 const direct={pt:[s0,s0,s0],events:[]},pass=independent.H[0],u=X.measures(direct,[pass],0),dupe=X.measures(direct,[pass,pass],0);insist(u.all===dupe.all&&dupe.equal===2*u.equal,'duplicate unions');

 // Build full 40-row cohorts from the fixed five selected real packets in each stage.
 const calibration=(await X.readPackets(path.join(hist,'calibration','packets.jsonl'),1))[0], selected={};for(const stage of ['pilot1','pilot2']){let ps=await X.readPackets(path.join(hist,stage,'packets.jsonl'));selected[stage]=X.LEVELS.map(l=>ps.find(p=>p.level===l));}
 const pipelineInput={calibration,selected};fs.writeFileSync(path.join(gen,'fixture','pipeline.json'),JSON.stringify(pipelineInput));
 function realPipeline(dst){fs.mkdirSync(dst);let data=JSON.parse(fs.readFileSync(path.join(gen,'fixture','pipeline.json'))), c=X.row(data.calibration),calrows=Array.from({length:1999},()=>c);let cohorts={};for(const stage of ['pilot1','pilot2']){cohorts[stage]=[];for(const p of data.selected[stage]){let r=X.row(p);r.packet=p;for(let j=0;j<8;j++)cohorts[stage].push(r);}}let result=X.numericalReport(calrows,cohorts.pilot1,cohorts.pilot2);let out={result,prose:X.prose(result),comparison:{mock_rank_matches:result.rank===c.max,independent_rows:80}};fs.writeFileSync(path.join(dst,'report.json'),JSON.stringify(out));return out;}
 for(const name of ['pipeline-build','pipeline-rebuild']){const d=path.join(gen,name);if(fs.existsSync(d))fs.rmSync(d,{recursive:true});}let rb=realPipeline(path.join(gen,'pipeline-build')),rr=realPipeline(path.join(gen,'pipeline-rebuild'));insist(X.eq(rb,rr),'pipeline rebuild');insist(Number.isInteger(rb.result.repair),'repair computed');
 const receipt={utc:new Date().toISOString(),faults,serialized_packet_through_detectors_row_mock_prose_empty_rebuild:true,coverage_change:{before:4,after:5,verdict_before:before.numbers.pilot1.verdict,verdict_after:after.numbers.pilot1.verdict,prose_before:before.prose,prose_after:after.prose},detector_fixture_passages:independent.H.length,actual_serialized_pipeline_rebuild:true,fixture_repair:rb.result.repair,limitations:'Fixture cohorts use explicit synthetic mock values; full-corpus calculations are separately recomputed.'};fs.writeFileSync(path.join(root,'PREPARATION.json'),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify(receipt));}
main().catch(e=>{console.error(e.stack);process.exitCode=1});
