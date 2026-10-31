print('776_BUILD_NEAR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('stage4_before');assert load(P/'STAGE3_CHECKPOINT.json')['status']=='DONE'
# Geometry-only extraction of the unchanged767 profile/grid DP. No book/source draw occurs before capacity is established.
original=(ROOT/'results/near_copy_source_20261031/worker767.cjs').read_text();block=original[original.index('const TREE='):original.index('function make(')]
anchor='let tiles=[],dp=[new Set([0])];'
assert block.count(anchor)==1
block=block.replace(anchor,"for(const [members,lo,hi]of [[[0,1],24,49],[[6,8],20,42]])for(const i of members)busy[i].fill(true,lo,hi);\n  "+anchor,1)
assert block.count('[[[0,1],24,49],[[6,8],20,42]]')==1
s="process.stderr.write('776_NEAR_PACK_ENTRY\\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\\n');process.exit(1)});\nconst fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..'),S="+canon(dict(L=L,OPEN=OPEN))+";\n"+block
s+="\nconst dial=JSON.parse(fs.readFileSync(ROOT+'/results/near_copy_source_20261031/SETTINGS.json')).settings.find(x=>x.id==='WHOLE_L36_B210');const p=packs(dial);const x={status:p.feasible.length?'BUILT_CAPACITY':'NOT_BUILT',profiles:p.profiles,feasible_profiles:p.feasible.length,capacities:p.capacities,maximum_B:Math.max(...p.capacities.flatMap(x=>x.attainable)),requested_B:210,scope:'unchanged767 whole-quote profiles, right stacking and exact three-clock tile-grid DP, with the two requested pair windows reserved'};fs.writeFileSync(process.argv[2],JSON.stringify(x,null,2)+'\\n');if(process.env.CPU776_PATH){let c=process.cpuUsage();fs.writeFileSync(process.env.CPU776_PATH,String((c.user+c.system)/1e6));}\n"
(P/'nearpack776.cjs').write_text(s);out=G/'near_capacity.json';child(['node','--single-threaded','--v8-pool-size=1',str(P/'nearpack776.cjs'),str(out)],'near_capacity');q=load(out);q['requested_R63_Sstar']={i:load(P/'PRIMARY_TABLES.json')['R_6_3'][i]['S']for i in ['MASK1','MASK2']}
q['original_pack_source_sha256']=sha(ROOT/'results/near_copy_source_20261031/worker767.cjs');q['prequote_grid_upper_bound_B']=118;q['upper_bound_proof']='Ignoring all quotation occupancy can only increase capacity. Available pair costs on three-clock grid: t8<=2; t11,14,17<=18 total; t20<=6; t23,26,29,32,35<=60; t38<=2; delayed triple t44,47,50<=18; first triple t50,53<=12; all remaining clocks0. Sum118<210. hold4 restrictions may reduce it further.';assert q['maximum_B']<=118;save('NEAR2_CAPACITY.json',q)
if q['status']=='NOT_BUILT':
 save('NEAR2.json',dict(status='NOT_BUILT',role='DESCRIPTIVE',reason='The unchanged767 disjoint-window pack cannot preserve B210 after reserving the requested near-copy pair windows.',capacity=q,named_bodies='E1/W1 and E4/E5 are explicitly named because these two pairs are the owner question, not a blinded body selection.',proposed_sparse_source_run_maxima=[16,21],cohort_originals=None,own_nulls=None,other_pairs_return_budget=37,scope='No source/cipher/null draw and no zero rate inferred. This is a construction-family capacity result, not a proof that every conceivable interval pack fails.'))
else:
 save('NEAR2.json',dict(status='BUILD_REQUIRED',role='DESCRIPTIVE',capacity=q))
save('STAGE4_CHECKPOINT.json',dict(status=q['status'],clock=clock('stage4_checkpoint')))
