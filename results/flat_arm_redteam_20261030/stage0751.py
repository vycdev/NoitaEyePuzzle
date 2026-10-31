from reduce751 import *

def archive_summary(path):
 groups=collections.defaultdict(list);rs=[]
 with open(path) as f:
  for line in f:
   r=augment(json.loads(line));rs.append(r)
   for lang in ['all',r['language']]:groups[r['id']+'/'+lang].append(r)
 out={}
 for key,v in groups.items():
  out[key]={'n':len(v),'events':{f:event([r[f] for r in v]) for f in ['C5','C5_b','C5B10','C5B15','C5B25','b_above125904']},'b':describe([r['b'] for r in v])}
 tests={}
 for lang in ['all','en','fi']:
  a,b=join(rs if lang=='all' else [r for r in rs if r['language']==lang],'K0','R_6_3')
  if a:tests[lang]=paired([r['C5B15'] for r in a],[r['C5B15'] for r in b])
 return {'groups':out,'paired_K0_above_R63_C5B15':tests}

def main():
 clock('stage0_saved_tables_start');rs=[augment(json.loads(l)) for l in open(G/'saved_recount.jsonl')];z=complete_tables(rs);save('SAVED_748_TABLES.json',z)
 checks={}
 for arm in ['SHUFFLE_LEAK_020','SWAP_CROSS_025']:
  v=z['groups'][arm+'/all'];c=z['comparisons'][arm+':K0/all'];nn=z['comparisons'][arm+':'+arm+'_NULL/all'];checks[arm]={'C5':v['events']['C5']['count'],'hold_lower95_points':100*c['hold_lower95'],'paired_C5':c['events']['C5'],'paired_J':c['paired_J'],'own_null_C5':nn['events']['C5'],'Omega':v['Omega_rule'],'hold':c['hold_lower95']>=-.02 and c['paired_J']['median']>=-5 and v['scalar']['total']['mean']<=150 and not v['Omega_rule']['OUT']}
 save('SAVED_LABEL_REPLICATION.json',{'K0_C5':z['groups']['K0/all']['events']['C5']['count'],'arms':checks,'FLAT_HOLDS_survives':checks['SWAP_CROSS_025']['hold']})
 paths={'748':G/'saved_recount.jsonl','661':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/rows.jsonl'),'644':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl')}
 save('SAVED_TWO_SIDED.json',{k:archive_summary(p) for k,p in paths.items()})
 clock('stage0_complete');print(canon(checks),flush=True)
if __name__=='__main__':main()
