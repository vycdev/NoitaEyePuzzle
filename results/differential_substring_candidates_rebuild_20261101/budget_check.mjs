// Independent arithmetic only. No Python imports, ciphertexts or scientific outcomes.
import fs from 'node:fs';
import path from 'node:path';
const root=path.dirname(new URL(import.meta.url).pathname), read=n=>JSON.parse(fs.readFileSync(path.join(root,n)));
const s=read('schedule.json'), c=s.components, keys=Object.keys(s.caps), faults=[];
const must=(ok,msg)=>{if(!ok)faults.push(msg);};
const r=8*(1+3+9+27)+16*6, p=8*40*3+48*(27+30), e=8*(3+18+81)+16*11, w=8*3*102+8*11*(27+30);
const product=[3,27,30].reduce((z,a)=>z+a*a*(1+2+(a+2)+3),0);
must(r===416&&p===3696&&e===992&&w===7464,'literal loops');
for(const [k,v] of Object.entries({rows:r,paths:p,event_incidence:e,path_events:w,oracle_tuples:8*40*3,oracle_events:8*102*3,grammar_product_cells:product}))must(s.literal_bounds[k]===v,'literal '+k);
must(c.CAT.occ===7*p+5*r,'all source/physics/inverse occurrences');
must(c.CAT.coordinates>=s.literal_bounds.scientific_coordinate_envelope+s.literal_bounds.serialization_coordinate_envelope,'coordinate subcomponents');
must(s.actual_catalogues.join(',')==='cold_a,cold_b,mutant1,mutant2,main_a,main_b','six actual');
must(s.additional_unused_equivalents_per_screen===8&&s.screens===1,'eight ADDITIONAL unused per screen');
must(s.authorization_equivalents>=6+8,'initial reserves');
must(s.authorization_equivalents>=4+2*2+8,'twice remaining and untouched reserves');
must(s.comparison_allowances===3,'doubled comparison paid');
must(s.preparation.source_rereads===100&&s.preparation.source_bytes===2000000,'all preparation and rereads');
must(s.preparation.per_catalogue_compilation&&s.preparation.per_control_regeneration,'no unpaid preparation duplication');
for(const name of ['CAT','CONTROLS','ORACLE','COMPARE','DELIVERY'])must(Object.keys(c[name]).sort().join()===[...keys].sort().join(),'components '+name);
const total={};for(const k of keys){total[k]=16*c.CAT[k]+c.CONTROLS[k]+c.ORACLE[k]+3*c.COMPARE[k]+c.DELIVERY[k]+(k==='cpu'?23:0);must(total[k]<=s.caps[k],'preflight cap '+k);}
let forecast=null;
if(process.argv[2]==='forecast'){
 const f=read('FORECAST.json');forecast={};
 for(const k of keys){forecast[k]=f.actual[k]+2*(2*c.CAT[k]+c.COMPARE[k])+8*c.CAT[k]+c.DELIVERY[k]+(k==='cpu'?23:0);must(f.projected[k]===forecast[k],'forecast equality '+k);must(forecast[k]<=s.caps[k],'forecast cap '+k);}
 must(f.prerequisites,'all prerequisites');
}
const result={utc:new Date().toISOString(),pass_gate:faults.length===0,faults,literal:{r,p,e,w,product},total,forecast};
fs.writeFileSync(path.join(root,forecast?'NODE_FORECAST.json':'NODE_PREFLIGHT.json'),JSON.stringify(result)+'\n');
console.log(JSON.stringify(result)); if(faults.length)process.exit(1);
