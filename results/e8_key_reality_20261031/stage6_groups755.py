import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage6_replay755 import *
import runpy
if __name__=='__main__':
 clock('stage6_groups_before');p=ROOT/'results/eye_return_ties_20261030/SITES.json';eye=json.loads(p.read_text());pa=(0,1);pb=(6,8);config={'E1_W1':list(pa),'E4_E5':list(pb),'mapping':'published body indices; target pair groups agree with SITES counts32_E1W1_E4E5_rest'};save('STAGE6_PAIR_CONFIG.json',config)
 pairby={(i,j):{'i':i,'j':j,'lags':[]} for i,j in itertools.combinations(range(9),2)}
 for site in eye['per_site']:
  i,j,pos=site['site'];g=site['lag'];pairby[i,j]['lags'].append(g)
 groups=group_counts([list(pairby.values())],pa,pb);expected={'all':(15,66),'E1_W1':(4,18),'E4_E5':(4,11),'without_E1_W1':(11,48),'without_both':(7,37)}
 for k,(num,den) in expected.items():assert groups[k]['early']==num and groups[k]['returns32']==den
 # Lags per pair from the committed receipt, no ciphertext or source receipt access.
 lags=[{'pair':list(k),'lags':v['lags']} for k,v in pairby.items()];save('STAGE6_EYE_GROUPS.json',{'status':'LATE_DESCRIPTIVE','groups':groups,'lags_per_pair':lags,'receipt_path':str(p.relative_to(ROOT)),'receipt_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'additional_Eye_inputs':0})
 runpy.run_path(str(D/'stage6_replay755.py'),run_name='__main__')
 synth=json.loads((D/'STAGE6_SYNTHETIC_GROUPS.json').read_text());rs=readrows(G/'stage6_replayed_pairs.jsonl');reb={arm:{l:group_counts([r['pairs'] for r in rs if r['id']==arm and (l=='all' or r['language']==l)],pa,pb) for l in ['all',*LANGS]} for arm in ['K0','R_6_3']};assert canon(reb)==canon(synth['groups'])
 z={'status':'LATE_DESCRIPTIVE','eye':groups,'synthetic':synth,'interpretation':'Eye background excluding E1/W1 and E4/E5 has E8=7/37=.189, lower than either prominent pair; excluding E1/W1 alone gives11/48=.229. Its lateness is therefore not carried solely by the13-run pair. Synthetic groups are pooled return counts, not mean-of-packet E8.'};save('STAGE6_GROUPS.json',z);empty=G/'stage6_empty';empty.mkdir(exist_ok=False);(empty/'STAGE6_GROUPS.json').write_text(canon(json.loads(canon(z))));assert canon(json.loads((empty/'STAGE6_GROUPS.json').read_text()))==canon(json.loads((D/'STAGE6_GROUPS.json').read_text()));save('STAGE6_REBUILD.json',{'status':'DONE','synthetic_groups_recounted_from_replayed_pair_rows':True,'Eye_groups_recounted_twice_in_Stage6':True,'canonical_empty_rebuild':True,'raw_Eye_reads':0});clock('stage6_checkpoint');print('STAGE6_DONE',canon(groups),flush=True)
