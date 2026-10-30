'use strict';
const fs=require('fs'),L=require('./legacy622.cjs'),U=require('./united622.cjs'),W=require('./projection622.cjs');
const checks=[],eq=(name,a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(name+': '+JSON.stringify([a,b]));checks.push({name,actual:a,expected:b});};
const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ',b={text:'CAT CAT DOG',alphabet};
eq('duplicate occurrence selection',[0,1,2].map(i=>W.span(b,3,{'3':[0,4,8]},()=>i).at),[0,4,8]);
eq('duplicate strings retained',[0,1,2].map(i=>W.span(b,3,{'3':[0,4,8]},()=>i).tokens),['CAT','CAT','DOG'].map(x=>Array.from(x,c=>alphabet.indexOf(c))));
eq('unsupported selector',W.span(b,2,{},()=>0).status,'SOURCE_UNSUPPORTED');
const entry={i:0,j:1,start:0,other_start:0,length:3};
function toy(extra=[],fixed=[],neq=[]){const pt=Array.from({length:9},()=>Array(5).fill(0)),c={equality:[0,1,2].map(k=>({a:k,b:1000+k,kind:'passage'})).concat(extra),inequality:neq,fixed};return {pt,p:{entries:[entry],c,g:U.solveGraph(pt,c),attempts:1,rejected:[]}};}
function run(z,cap=100000){return W.project(z.pt,b,622900000,'E',z.p,'WORD',{'3':[0,4,8]},cap,()=>({at:0,tokens:[2,0,19]}));}
let z=run(toy());eq('fully retained word',z.pt[0].slice(0,3),[2,0,19]);eq('retained no overwrites',z.overwritten_coordinates.length,0);
z=run(toy([{a:0,b:1,kind:'passage'}]));eq('repeated component breaks proposed CAT',z.pt[0].slice(0,3),[2,2,19]);eq('repeated component conflict exports',z.intra_span_conflicts.length,2);eq('broken coordinates exports',z.overwritten_coordinates.length,2);
z=run(toy([],[{at:0,value:3}]));eq('fixed value projected DAT',z.pt[0].slice(0,3),[3,0,19]);eq('fixed overwrite export',z.overwritten_coordinates.length,2);
z=run(toy([],[{at:3,value:2}],[{a:0,b:3}]));eq('inequality retries exported',z.donor_rejections.length>0,true);eq('retry final avoids C',z.pt[0][0]!==2,true);
eq('sampler donor cap UNKNOWN',run(toy([],[{at:3,value:2}],[{a:0,b:3}]),1).status,'UNKNOWN');
const unsupported=toy();eq('unsupported full projection',W.project(unsupported.pt,b,622900000,'E',unsupported.p,'WORD',{}).status,'SOURCE_UNSUPPORTED');
let t=toy([],[{at:0,value:2},{at:1000,value:3}]);eq('fixed conflict certificate',t.p.g.status,'CONSTRAINT_INFEASIBLE');
const packet=require('./generate622.cjs').packet({trial:622900002,L:2,cohort:'control_certificate',families:['K0']})[0],ref=packet.kin_reference,layout=JSON.parse(fs.readFileSync(__dirname+'/LAYOUT.json')).entries;
const proposed=layout.map(e=>({...e}));proposed[0]={i:0,j:1,start:25,other_start:25,length:25};const c=U.constraints(ref,proposed),g=U.solveGraph(ref,c);eq('legal S proposal literal infeasible',g.status,'CONSTRAINT_INFEASIBLE');
eq('layout sampler cap UNKNOWN',U.plan(ref,layout,'S',622900002,0).status,'UNKNOWN');
const producer=require('./generate622.cjs'),originalSource=L.SOURCE.editedSource;let capped;
try{L.SOURCE.editedSource=()=>{throw Error('source structural cap');};capped=producer.packet({trial:622900002,L:2,cohort:'forced_cap_control',families:['K0','LF4-TC6']});}finally{L.SOURCE.editedSource=originalSource;}
eq('source factory cap keeps all12 denominators',capped.length,12);eq('source factory cap UNKNOWN no replacement',capped.every(q=>q.status==='UNKNOWN'&&q.reason==='source_factory_cap'&&q.trial===622900002),true);
const receipt={checks,source_cap_fixture:capped,certificate_fixture:{ref,rejected:{entries:proposed,certificate:g.certificate}},projection_fixture:{text:b.text,alphabet,offers:[{entry:0,at:0,length:3,targets:[[0,1],[1,1]]}],intact:[' CAT ',' CAT '],broken:[' DAT ',' CAT ']}};
fs.writeFileSync(process.argv[2],JSON.stringify(receipt)+'\n',{flag:'wx'});
