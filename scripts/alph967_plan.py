from alph967_common import *
from alph967_models import domain
def main():
 clock('stage1_before_menu')
 assert not(R/'ALPHABET_MENU.json').exists()
 roots={'M60':'m60_eye_run_20261102','M61':'m61_gate_eye_20261102','M62':'marathon62_20261102','M63':'marathon63_20261103','M63R':'m63_rest_955_20261103','GX':'m63_rest_955_20261103','CW':'cyclewalk_geometry_956_20261103','M64':'marathon64_20261103','M65':'marathon65_20261103'}
 inventory={'M59':['C1','K1'],'M60':['E1','E5','E3','E4','E2','N3','N7','N2','N6','N1'],'M61':['A1','A2','A3','A4','N1','N2','N3','N4','N5','N6'],'M62':['K1','K2','R1','R2'],'M63':['V1','V2','R1','DG','PN','D1','D2','G1','G2'],'GX':['GXV','GXW','GXR','GXH'],'CW':['P27','P30','P41','PS','GA','GB','LI','BW'],'M64':['AL','BE','TR','WH','HE','EN','JE','VI','PF','BR'],'M65':['MV3','CP9','CS8','CT3','G41','G17','SG6','SG24']}
 # M63 rest arms share model definitions; deduplicate them in this inventory.
 receipts=[];times={}
 for fam,root in roots.items():
  p=ROOT/'results'/root/'EYE_RESULTS.json'
  if not p.exists():continue
  x=read(p);receipts.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  rows=x.get('rows',[])if isinstance(x,dict)else x
  for row in rows:
   if isinstance(row,dict):
    m=row.get('model',row.get('id'));seconds=row.get('seconds',row.get('audit',{}).get('seconds'))
    if m and seconds is not None:times[fam,m]=seconds
 for fam,ms in inventory.items():
  for m in ms:
   if(fam,m)not in times:
    # Exact per-machine output receipt, where aggregate omitted timings.
    root=roots.get(fam,'c1k1_eye_run_20261102');p=ROOT/'results'/root/f'EYE_{m}_RESULT.json'
    if p.exists():
     x=read(p);receipts.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
     times[fam,m]=x.get('seconds',x.get('audit',{}).get('seconds',None))
 portable={'M59':{'C1'},'M60':{'E1','E2','E4','E5','N1','N2','N4','N6'},'M61':{'A2','A3','A4','N1','N2','N3','N4','N5','N6'},'M62':{'K1','K2','R1','R2'},'M63':set(inventory['M63']),'GX':set(inventory['GX']),'CW':set(inventory['CW']),'M64':set(),'M65':{'CP9','CS8','CT3','G41','G17'}}
 rows=[]
 for fam,ms in inventory.items():
  for m in ms:
   for alpha in ['A26','A29','A30P']:
    A=len(ALPH[alpha]);s=times.get((fam,m));fixed=m not in portable[fam]
    keycount=domain(m)if fam in('M63','CW')else A*A*83 if fam=='M62'else A*A*3*83 if fam in('M64','M65')else None
    rows.append(dict(cell=f'{fam}_{m}_{alpha}',family=fam,model=m,alphabet=alpha,old_eye_seconds=s,receipt_under_60=(s<60 if s is not None else None),label='MECH_ALPHABET_FIXED'if fixed else'MENU',reason=('Literal 27-site/grid/trit/space-synchronizer definition; no invented replacement.'if fixed else'Alphabet order/size and dependent key ranges only; physics unchanged.'),domain=keycount,bits=math.log2(keycount)if keycount else None,repricing=('6806*chart/gear count, unchanged'if fam in('M63','CW','GX')else'A²*83 keyword/reset'if fam=='M62'else'A²*3*83 keyword/dial/reset'if fam in('M64','M65')else'Full source state/shift ranges replace alphabet cardinality; original independent mechanism sizes unchanged')))
 mismatch=['D1','D2','G1','G2','GA','GB','LI','BW']
 doc=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_study_generation=True,alphabets={a:dict(order=ALPH[a],size=len(ALPH[a]),stripping='Python lower(), then drop every character outside this exact order; do not transliterate or replace with space')for a in ['A26','A29','A30P']},alphabet_controls={'A27':ALPH['A27']},rows=rows,historical_receipts=receipts,receipt_caveat='Missing scalar timing is not treated as a >60s exclusion; listed explicitly. Cost order first compares full paid key counts, then measured synthetic cost. All inherited small-key cell domains are retained in inventory.',mismatch=dict(machines=mismatch,cases_per_direction=2,directions=[['A26','A27'],['A27','A26']],source_seed=967100000,key_seed=967110000,null_seed=967120000,formula='base+1000*machine_index+100*direction+case; four block nulls per plant use null_seed+4000*machine_index+400*direction+4*case+i',verdict='Across all machine/case/direction/body cells, MIMICS_DEATH iff more than half mismatched depths lie within inclusive min..max of four search-alphabet parent nulls. Otherwise MISMATCH_TOLERANT. Record above-null rates separately per direction. These are a scoped power diagnostic, not family exclusion.'),stage2=dict(if_tolerant='Only four cheapest distinct cells per alphabet. Cost pilot of all five smallest-domain M63 unit encoders, then rank by seconds with ID tie break. PN and no-space V2 are algebraic aliases: keep V2 and mark PN duplicate. No replacement after pilot/tightness failure.',candidate_smallest=['V1','V2','R1','DG','PN'],pilot_plants=2,pilot_nulls=2,gate_plants=4,gate_nulls=4,source_seed=967300000,key_seed=967310000,null_seed=967320000,gate_source_seed=967500000,gate_key_seed=967510000,gate_null_seed=967520000,formula='base+1000*alphabet_index+100*machine_index+case; fixed menu order V1,V2,R1,DG,PN',selection='First legal numeric key, no language scoring. Exhaust whole paid key domain. 60 seconds/call and 10000-key capacity; incomplete never passes.',tightness='All full legal texts must be identical or a declared local reset-offset equivalence: same multiplier/chart, same body lengths, only first two source characters may differ in each body, <=2% from selected; every full key reencryption exact. Otherwise LEGALITY_LOOSE stops the cell.',pilot='2/2 qualify at >=98%, unique texts exact; every null zero legal keys; tightness passes.',gate='>=3/4 qualify at >=98%, unique texts exact; all residuals certified via complete legal keys under exact reencryption; every null zero legal keys; tightness passes.',sealing='All phase outputs sealed before opening separate answer files. Procedural single-executor separation, not OS enforced.'),eye=dict(caps='same frozen full-domain 60s/10000-key search',null_seed='967900000+4*j+i, j in frozen pass order, i0..3',calls='Four certified empty parent nulls first, then exactly one parent census per gate-pass. Any legal parent key => EYE_CANDIDATE and stop remaining stages. Independent recount is an audit, never a second recovery run.'),short_rules=dict(rules=['T1','H2','H3','B3','L1','B2'],cost_only=True,condition='Catalogue known-tuple native/reference agreement for each alphabet; capped timing. Gate in step only if conservative gate+Eye forecast including 17 full calls and audits <1800s; otherwise REQUEST_DRAFT, never issue duplicate slot request.'),budgets=dict(awake_seconds=12600,machine_seconds=7200,numerical_workers=1,stage1_seconds=3000,stage2_seconds=5400,stage3_seconds=3000,stage4_seconds=900),files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph967_*'))if p.is_file()})
 write(R/'ALPHABET_MENU.json',doc);clock('stage1_menu_frozen',machines=sum(map(len,inventory.values())),alphabet_cells=len(rows))
if __name__=='__main__':stage('menu',main)
