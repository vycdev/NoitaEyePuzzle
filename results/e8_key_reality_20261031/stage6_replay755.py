import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
def group_counts(pairlists,pa,pb):
 agg=collections.Counter();early=collections.Counter()
 for pairs in pairlists:
  for p in pairs:
   key=(p['i'],p['j']);agg[key]+=sum(g<=32 for g in p['lags']);early[key]+=sum(g<=8 for g in p['lags'])
 def group(keep):
  den=sum(v for k,v in agg.items() if keep(k));num=sum(v for k,v in early.items() if keep(k));return {'early':num,'returns32':den,'E8':num/den if den else None}
 groups={'all':group(lambda k:True),'E1_W1':group(lambda k:k==pa),'E4_E5':group(lambda k:k==pb),'without_E1_W1':group(lambda k:k!=pa),'without_both':group(lambda k:k not in [pa,pb])};rank=sorted(agg,key=lambda k:(-agg[k],k));groups['top_pairs']=[{'pair':list(k),'returns32':agg[k],'early':early[k],'E8':early[k]/agg[k] if agg[k] else None,'return_share':agg[k]/sum(agg.values())} for k in rank[:5]];top=set(rank[:2]);groups['without_own_top2']=group(lambda k:k not in top);return groups
if __name__=='__main__':
 clock('stage6_synthetic_replay_before');conf=json.loads((D/'STAGE6_PAIR_CONFIG.json').read_text());pa=tuple(conf['E1_W1']);pb=tuple(conf['E4_E5']);saved=[r for r in readrows(OLD/'generated/main/rows.jsonl') if r['id'] in ['K0','R_6_3'] and not r['control']];server=None;rs=[];checks=[];os.environ['EDIT_NAMESPACE']='751000000'
 try:
  server=Server()
  for l in LANGS:
   vv=[r for r in saved if r['language']==l];ts=sorted({r['trial'] for r in vv});ss=server.call({'mode':'sources','trials':ts});sb={q['trial']:q['source'] for q in ss}
   for arm in ['K0','R_6_3']:
    kk=server.call({'mode':'keys','arm':arm,'A':27 if l=='en' else 30,'trials':ts});kb={q['trial']:q['key'] for q in kk}
    for r in vv:
     if r['id']!=arm:continue
     k=kb[r['trial']];s=sb[r['trial']];assert digest(k)==r['key_hash'] and digest(s['pt'])==r['source_hash'];q={'key':k,'pt':s['pt']};q['S']=[codec(k,p) for p in q['pt']];Run.physical_parent(q);pairs=pair_detail(q['S']);counts=[sum(g in p['lags'] for p in pairs) for g in range(1,65)];assert counts==r['lag_counts'];rs.append({'trial':r['trial'],'language':l,'id':arm,'pairs':pairs,'key_hash':r['key_hash'],'source_hash':r['source_hash']})
    print('saved751 pair replay',l,arm,len(ts),flush=True)
 finally:
  if server:server.close()
  os.environ['EDIT_NAMESPACE']='755000000'
 (G/'stage6_replayed_pairs.jsonl').write_text(''.join(canon(r)+'\n' for r in rs));out={}
 for arm in ['K0','R_6_3']:
  out[arm]={l:group_counts([r['pairs'] for r in rs if r['id']==arm and (l=='all' or r['language']==l)],pa,pb) for l in ['all',*LANGS]}
 save('STAGE6_SYNTHETIC_GROUPS.json',{'status':'LATE_DESCRIPTIVE','cohort':'saved751 unchanged seed replay, no new draws','hash_checked_packets':len(rs),'physical_characters':len(rs)*1027,'lag_count_differences':0,'groups':out,'pair_config':conf,'row_hash':digest(rs)});clock('stage6_synthetic_replay_checkpoint');print(canon(out),flush=True)
