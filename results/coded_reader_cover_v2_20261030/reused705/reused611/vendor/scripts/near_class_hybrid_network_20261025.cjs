// Supplemental map/offset audit. Replays declared supplied-key simulations only.
'use strict';
const N=require('./near_class_hybrid_20261025.cjs'),R=require('./related_text_models_20261025.cjs'),I=require('./related_text_models_isomorph_20261025.cjs'),fs=require('fs'),path=require('path');
const {get,put,guard,GEN,FAMS,SEED}=N,{ids,assert,eq}=R;
const NAMES=[5,7].flatMap(th=>[...['abs1','abs2','abs3','abs4','abs5','abs6_10','abs11plus','positive','negative','mean_abs','max_abs'].map(x=>'shift'+th+':'+x),...['defined_arrows','unequal_compositions','defined_pairs','noncommuting_pairs'].map(x=>'commute'+th+':'+x)]).concat(['triangles:overlap12','triangles:consistent_offsets']);
function measure(S,hits=I.scan(S)){
 let values=[],detail={};
 for(let th of [5,7]){
  let hs=hits.filter(h=>h.strength>=th),abs=hs.map(h=>Math.abs(h.offset)),v=new Array(11).fill(0),maps=[];
  for(let h of hs){let a=Math.abs(h.offset);if(a)v[a<=5?a-1:a<=10?5:6]++;v[7]+=h.offset>0;v[8]+=h.offset<0;let m=new Map();for(let t=h.start;t<h.end;t++)m.set(S[h.i][t],S[h.j][t+h.offset]);maps.push(m);}
  v[9]=abs.length?abs.reduce((a,b)=>a+b,0)/abs.length:0;v[10]=abs.length?Math.max(...abs):0;
  let comm=[0,0,0,0];for(let i=0;i<maps.length;i++)for(let j=i+1;j<maps.length;j++){
   const a=maps[i],b=maps[j];let defined=0,wrong=0;for(let x=0;x<83;x++)if(a.has(x)&&b.has(x)&&a.has(b.get(x))&&b.has(a.get(x))){defined++;wrong+=a.get(b.get(x))!==b.get(a.get(x));}
   comm[0]+=defined;comm[1]+=wrong;comm[2]+=defined>0;comm[3]+=wrong>0;
  }values.push(...v,...comm);detail[th]={hits:hs.length,commutation:comm};
 }
 let overlap=0,consistent=0,hs=hits.filter(h=>h.strength>=5),triples=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let k=j+1;k<9;k++){
  let ab=hs.filter(h=>h.i===i&&h.j===j),bc=hs.filter(h=>h.i===j&&h.j===k),ac=hs.filter(h=>h.i===i&&h.j===k);
  for(let a of ab)for(let b of bc)for(let c of ac){let lo=Math.max(a.start,b.start-a.offset,c.start),hi=Math.min(a.end,b.end-a.offset,c.end);if(hi-lo<12)continue;overlap++;let ok=a.offset+b.offset===c.offset;consistent+=ok;triples.push({i,j,k,offsets:[a.offset,b.offset,c.offset],overlap:hi-lo,consistent:ok});}
 }
 values.push(overlap,consistent);assert(values.length===32);return {values,detail,triples};
}
function declare(){guard('secondary exact shift-size and partial-map noncommutation audit declaration');put('NETWORK_AUDIT_PROTOCOL.json',{created_utc:new Date().toISOString(),names:NAMES,reason:'Initial frozen532+offset18 battery retains pair strengths/motifs and zero versus nonzero shifts but not actual shift magnitudes or partial-map commutation. The user requests the network with offsets; add this secondary audit without replacing primary score, source/key settings or selection. Known noncommutation and A/C/E shifts were already exposed before this task.',selection:'All original selected laws only; do not choose a new winning cell from this audit.',features:'At strengths5/7: shift absolute counts1,2,3,4,5,6..10,>=11; positive/negative counts; mean/max absolute shift; number of defined partial-map commutator arrows, unequal compositions, pairs with defined comparisons and noncommuting pairs. Also count three-edge overlaps>=12 and those whose directed offsets add. Timed triangle consistency is redundant; never count it as independent evidence.',replay:'Regenerate exactly main trials0..255 and fresh0..4095 from unchanged seed formulas. Verify all eighteen original offset columns against saved Float32 matrices on every replay. This is deterministic replay, zero new independent-set credit.',score:'Train32-column mean clipped-z2 on main0..127. Standardize network score on main128..255. Add it as seventh component to frozen primary max-z score; fresh2048 calibration and2048 independent audit. Preserve primary results and report secondary p separately. All target data reused; no blind or new-discovery claim.',pure_common_shuffle:'If every detected relation truly copies the same input suffix under U_a=S, all relative maps are powers of one conjugated S and commute. Accidental relations need not; simulation calibration explicitly retains them.',source_sha256:R.sha(fs.readFileSync(__filename)),unknown_key_fit:false,original_key_gate_credit_or_change:0});console.log(JSON.stringify({stage:'network audit declared',columns:32}));}
function target(){guard('secondary exposed Eye network audit measurement');let raw=fs.readFileSync(path.join(R.ROOT,'data/derived/messages.json'));eq(R.sha(raw),'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');let d=JSON.parse(raw).messages,S=R.NAMES.map(n=>d[n].values.slice(1)),hits=I.scan(S);put('NETWORK_AUDIT_EYE.json',{...measure(S,hits),hits,created_utc:new Date().toISOString()});console.log(JSON.stringify({stage:'network target',...measure(S,hits)}));}
function simulate(f,cellArg){
 guard('secondary exact network replay '+f+' '+cellArg);let cell=N.CELLS[+cellArg],manifest=[],checks=[];assert(cell);let fi=FAMS.indexOf(f);assert(fi>=0);
 for(let [batch,count,batchid] of [['main',256,0],['fresh',4096,1]]){
  let name='network_'+batch+'_'+f+'_'+cell.id,b=Buffer.alloc(count*32*4),old=fs.readFileSync(path.join(GEN,batch+'_'+f+'_'+cell.id+'.f32'));
  for(let t=0;t<count;t++){
   if(t%32===0)guard();let {c,p}=N.source(cell,t,batchid),k=N.key(f,c.alphabet.length,R.A.rng(SEED+200000000+batchid*100000000+fi*900001+cell.id*100003+t*109),c),ct=p.plaintext.map(x=>N.encode(k,x)),hits=I.scan(ct),v=measure(ct,hits).values,prior=I.stats(ct,hits);
   for(let j=0;j<18;j++)assert(prior[j]===old.readFloatLE((t*564+532+j)*4),'Exact original offset replay');v.forEach((v,j)=>b.writeFloatLE(v,(t*32+j)*4));if(t===0)checks.push({batch,family:f,cell:cell.id,ciphertext:ct,hits,...measure(ct,hits)});
  }
  fs.writeFileSync(path.join(GEN,name+'.f32'),b,{flag:'wx'});manifest.push({path:path.relative(R.ROOT,path.join(GEN,name+'.f32')).replaceAll('\\','/'),bytes:b.length,sha256:R.sha(b)});
 }
 put('generated/NETWORK_CHECKS_'+f+'_'+cell.id+'.json',checks);put('NETWORK_REPLAY_'+f+'_'+cell.id+'.json',{status:'COMPLETE',family:f,cell:cell.id,main_replays:256,fresh_replays:4096,offset_cells_checked:(256+4096)*18,independent_set_credit:0,manifest,created_utc:new Date().toISOString()});console.log(JSON.stringify({stage:'network replay',family:f,cell:cell.id}));
}
module.exports={measure,NAMES};if(require.main===module){let [stage,...args]=process.argv.slice(2);({declare,target,simulate}[stage])(...args);}
