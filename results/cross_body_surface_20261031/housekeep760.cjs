'use strict';
// Administrative lane1 handoff: opaque pending text only, never inspect study notes/results.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const D=__dirname,R=path.resolve(D,'../..'),facts=JSON.parse(fs.readFileSync(path.join(D,'REPORT_FACTS.json'))),sg=JSON.parse(fs.readFileSync(path.join(D,'SOURCE_GATE.json'))),tab=JSON.parse(fs.readFileSync(path.join(D,'SURFACE_TABLES.json'))).groups;
const pend=path.join(R,'notes/pending'),files=fs.existsSync(pend)?fs.readdirSync(pend).filter(x=>x.endsWith('_IDEAS_ROWS.md')).sort():[];
let chunks=[],folds=[];
for(const name of files){const p=path.join(pend,name),b=fs.readFileSync(p);chunks.push(b.toString('utf8'));folds.push({path:'notes/pending/'+name,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex'),action:'Opaque administrative fold; study not inspected'});}
const summary=[
 'On October 31, I compared equal labels between messages at different times using saved test messages.',
 'No readable text appeared, and no hidden key was fitted.',
 facts.label==='SOURCE_HEAVY'?'Every proposed measurement changed too much when the hidden text source changed.':facts.label==='STATISTIC_WEAK'?'The measurements that survived the text source check still gave too little power.':({CROSS_K0:'The comparison favored the design whose changes depend on the current letter.',CROSS_CONTEXT:'The comparison favored the design that also keeps recent context.',CROSS_BOTH_OUT:'The observed surface fell outside both leading test populations.',SOURCE_DEPENDENT:'The apparent preference changed with the type of hidden text.',CROSS_NEITHER:'The surface did not strongly favor either leading design.',FAILED_CONTROL:'A control fault prevented use of the final comparison.'}[facts.label]||'The frozen comparison remains incomplete.'),
 facts.Stage1_label==='UNEQUAL_CAPPED'?'The separate audit found that the built machines stayed below the chosen cutoff for returns on different letters.':'The separate audit found that one built design crossed the cutoff for returns on different letters.',
 'The next task is to calculate the chance expectation more carefully, including shared openings and the small sample used to estimate label frequencies.'
].join('\n');
const q=x=>Number(x).toFixed(3),near=Object.fromEntries(['K0','K0_LOW','R_6_3'].map(m=>[m,tab['PROSE/'+m+'/all'].correlation.T_adj]));
const rows=[
 ['760-unequal','Equal labels on different letters may exceed about three times chance; split saved known-text returns in frozen lag bins.','REPORT_ONLY / '+facts.Stage1_label+'; raw S2 unequal q97.5 is tested against45, with machines above it named in the report; no model exclusion or score.'],
 ['760-FRAME','Pending delimiter products leave synchronized physical decks before commit; split delimiter ties, other ties and unequal returns.','REPORT_ONLY; matched strictR0 remains rich in true ties; exact pooled split in report. No claim that strictR0 forbids all realized ties.'],
 ['760-surface','Cross-body unequal clocks provide a source-light second test after subtracting block flatness.','UNCLEAR / '+facts.label+'; SOURCE_LIGHT='+JSON.stringify(facts.source_light)+'; no new cipher/source draws or key fit.'],
 ['760-reliability','Compare primary correlation with within-body2–12 against split-half sampling diagnostics before interpreting it.','REPORT_ONLY; adjacent rho/ceiling '+Object.entries(near).map(([m,z])=>m+' '+q(z.rho_within)+'/'+q(z.reliability_ceiling)).join('; ')+'. Ceilings are dependence-limited diagnostics.'],
 ['760-power-Eye','Fit train-only composite if source gate passes; require one absolute expected likelihood bit in both required populations before one Eye opening.','Frozen result '+facts.label+'; raw Eye opens='+facts.raw_Eye_opens+'; no scoreboard change or removed key bits.'],
 ['760-validation','Independent slow recount, historical event replay, empty rebuild and actual sealed-state labels.','PASS; '+facts.slow_blocks+' balanced slow blocks; two no-value repairs, two logic repairs; STARTUP_STALL='+facts.STARTUP_STALL+'. [Report](CROSS_BODY_SURFACE_20261031.md).'],
 ['760-unbuilt-1','Derive exact unequal-clock chance expectation with opening-tree dependence and finite plug-in flatness bias.','UNBUILT;20min, subjective plausibility.85, cheapness×plausibility2.55;0 credit.'],
 ['760-unbuilt-2','Compare existing surfaces within matched within-body total and flatness strata, with support gaps visible.','UNBUILT;25min, subjective plausibility.75, cheapness×plausibility1.80;0 credit.'],
 ['760-unbuilt-3','Derive saved FRAME delimiter-free synchronization run contributions to true ties.','UNBUILT;30min, subjective plausibility.70, cheapness×plausibility1.40;0 credit.']
];
let section='## Step760 — cross-body unequal-clock surface\n\n|Date / Tier / ID|Hypothesis and test|Result and scope|\n|---|---|---|\n'+rows.map(([id,h,z])=>'|2026-10-31 / Tier1 / '+id+'|'+h+'|'+z+'|').join('\n')+'\n\nNEXT: Derive the unequal-clock iid expectation with opening-tree dependence and finite plug-in flatness bias, then check it against the saved surface counts.\n';
let ledger=fs.readFileSync(path.join(R,'notes/IDEAS.md'),'utf8'),cut=ledger.indexOf('\n## ');if(cut<0)throw Error('No ledger boundary');
const insertion=chunks.length?'\n\n'+chunks.join('\n\n'):'';
fs.writeFileSync(path.join(R,'notes/IDEAS.md'),summary+'\n\n'+section+insertion+'\n\n'+ledger.slice(cut+1));
for(const name of files)fs.unlinkSync(path.join(pend,name));
fs.writeFileSync(path.join(D,'LEDGER_FOLD.json'),JSON.stringify({status:'DONE',folded:folds,study_notes_read:false,daily_summary_sentences:5},null,2)+'\n');
console.log(JSON.stringify({ledger:'notes/IDEAS.md',folded:folds.map(x=>x.path),summary_sentences:5}));
