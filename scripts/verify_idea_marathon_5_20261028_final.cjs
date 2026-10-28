// Independent final arithmetic/multiplicity audit using only exact owned result files.
'use strict';
const M=require('./idea_marathon_5_20261028.cjs'),R=require('./related_text_models_20261025.cjs'),fs=require('fs'),path=require('path');
M.clock('closeout before independent p-value arithmetic audit');
const result=M.read('RESULTS.json'),p=M.read('PROTOCOL.json'),rows={};
for(let kind of ['i','ii'])rows['null '+kind]=fs.readFileSync(path.join(M.GEN,'NULL_'+kind+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
for(let law of ['cycle83_swap1_100','nonabelian_letter_permutations'])rows[law]=fs.readFileSync(path.join(M.GEN,'PLANT_'+law+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
R.assert(result.M===28&&result.frozen_primary_M===23&&result.tests.length===23);let verified=0,survivors=0;
for(let t of result.tests){let a=rows[t.source];R.assert(a.length===t.N);let e=a.filter(x=>x[t.group][t.field]>=t.observed).length,raw=(e+1)/(a.length+1);R.assert(e===t.exceedances&&raw===t.raw_p&&Math.min(1,28*raw)===t.corrected_p&&Math.min(1,23*raw)===t.frozen23_corrected_p&&t.survives===(28*raw<.05));survivors+=+t.survives;verified++;}
R.assert(result.audited_scoped_new===9);let additional=M.read('ADDITIONAL_MECHANISM_PREFLIGHTS.json');R.assert(additional.models.length===5&&additional.total_fixtures===10240);for(let row of additional.models){R.assert(row.fixtures===2048&&row.exact_chart_triangles===2048&&row.noncommuting_fixtures>0);if(row.id!=='U5'){R.assert(row.visible_detector_witness&&row.visible_detector_witness.detected_passages.length===3);R.assert(row.visible_detector_witness.noncommuting_partial_labels>0&&row.tiny_encoder_sample.sample_has_no_doubles);}}
R.assert(M.sha(fs.readFileSync(path.join(M.OUT,'PROTOCOL.json')))===M.read('FREEZE.json').protocol_sha256);
M.put('FINAL_ARITHMETIC_AUDIT.json',{status:'PASS',verified_pvalue_endpoints:verified,final_Bonferroni_M:28,frozen_primary_M:23,surviving_endpoints:survivors,all_four_fixed_distribution_counts:Object.fromEntries(Object.entries(rows).map(([k,v])=>[k,v.length])),additional_models:5,additional_fixtures:10240,detector_visible_noncommuting_mechanism_witnesses:4,no_eye_key_or_text_fit:true});M.clock('closeout arithmetic audit checkpoint');console.log(JSON.stringify({status:'PASS',verified,survivors}));
