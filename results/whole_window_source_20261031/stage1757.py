import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))

from common757 import *
from scipy.stats import spearmanr

def minimal(m):return {k:v for k,v in m.items() if k not in ('runs','pair_offsets')}
def main():
 clock('stage1_before');t0=time.time();e=load(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');classes=[tuple(sorted((x['body'],x['position']) for x in c)) for c in e['passage_only']['classes']];eye=mapstats(classes)
 eyeH=[dict(i=NAMES.index(k.split('>')[0]),j=NAMES.index(k.split('>')[1]),**x) for k,spans in eye['pair_offsets'].items() for x in spans if x['length']>=24];eye=mapstats(classes,eyeH);assert (eye['R'],eye['J'],eye['M'])==(363,111,252)
 save('EYE_MAP_RECOUNT.json',dict(status='PASS',indexing='zero-based committed receipt',map=eye,implied_maximal_pair_passages=eyeH,exposed_posthoc=True))
 path=ROOT/'results/flat_arm_redteam_20261030/generated/main';chosen=[];cnt=collections.Counter()
 for p in stream(path/'packets.jsonl'):
  if p['id']=='K0' and cnt[p['language']]<128:chosen.append(p);cnt[p['language']]+=1
  if cnt==dict(en=128,fi=128):break
 assert cnt==dict(en=128,fi=128)
 save('redetect_jobs.json',chosen,G);node(P/'source757.cjs',['redetect',G/'redetect_jobs.json',G/'redetected751.jsonl'],G/'redetect.log',600)
 ds=[];sourceby={};savedH={(p['trial'],p['id']):p['H'] for p in chosen}
 for p in stream(G/'redetected751.jsonl'):
  assert p['H']==savedH[p['trial'],p['id']];m=mapstats(components(p['H']),p['H']);ds.append(dict(trial=p['trial'],language=p['language'],**minimal(m)));sm=mapstats(components(p['plaintext_H']),p['plaintext_H']);sourceby[p['trial']]=dict(**minimal(sm),quoted_positions=sm['R'])
 fields=['rigid_run_count','longest_run','passages_small_offset','passage_small_offset_share','within_subtree_share','bodies_no_class'];comparisons={}
 for lang in ('all','en','fi'):
  v=[r for r in ds if lang=='all' or r['language']==lang];comparisons[lang]={}
  for f in fields:
   a=[r[f] for r in v];z=C.qs(a);comparisons[lang][f]=dict(**z,Eye=eye[f],inside=z['q025']<=eye[f]<=z['q975'],mid_percentile=(sum(x<eye[f] for x in a)+.5*sum(x==eye[f] for x in a))/len(a))
 outside=[f for f,z in comparisons['all'].items() if not z['inside']];save('MAP_ORDINARY.json',dict(status='PASS',label='MAP_ORDINARY' if not outside else 'OUTSIDE:'+','.join(outside),comparison=comparisons,packet_count=256,EN=128,FI=128,exposed=True,rows=ds));clock('stage1a_checkpoint')
 os.environ['EDIT_NAMESPACE']='745000000';ts=load(OLD/'SOURCE_AUDIT.json')['trials'][:64];save('fragment_jobs.json',[dict(trial=t,laws=['BASELINE','RECORD_RETURN_4','PAIR_RETURN_1','PAIR_RETURN_4']) for t in ts],G)
 node(P/'source757.cjs',['sources',G/'fragment_jobs.json',G/'fragment_sources.jsonl'],G/'fragment.log',600);os.environ['EDIT_NAMESPACE']='757000000'
 original={(s['trial'],s['law']):s for s in stream(BULK/'source_audit_final.jsonl') if s['trial'] in ts and s['law'] in ('BASELINE','RECORD_RETURN_4','PAIR_RETURN_1','PAIR_RETURN_4')};frag={};full=[]
 for s in stream(G/'fragment_sources.jsonl'):
  old=original[s['trial'],s['law']];assert s['pt']==old['pt'] and s['provenance']==old['provenance'];m=mapstats(components(s['plaintext_H']),s['plaintext_H']);full.append(dict(trial=s['trial'],law=s['law'],fragmentation=s['fragmentation'],**minimal(m)))
 for law in ('BASELINE','RECORD_RETURN_4','PAIR_RETURN_1','PAIR_RETURN_4'):
  v=[r for r in full if r['law']==law];counts=collections.Counter()
  for r in v:counts.update(r['fragmentation'])
  frag[law]=dict(n=len(v),counts=dict(counts),below_min_fraction=counts['below_min']/counts['total'] if counts['total'] else None,rigid_runs=C.qs([r['rigid_run_count'] for r in v]),longest=C.qs([r['longest_run'] for r in v]),length_histogram=dict(sum((collections.Counter(r['rigid_length_histogram']) for r in v),collections.Counter())))
 label='FRAGMENTED' if all(frag[a]['below_min_fraction']>=.5 for a in ('RECORD_RETURN_4','PAIR_RETURN_4')) else 'NOT_FRAGMENTED';save('FRAGMENTATION.json',dict(status='PASS',label=label,settings=frag,source_objects_regenerated=len(full),definition='Planned copy occurrences: whole if every planned donor coordinate survives, cut_detectable if longest surviving contiguous chunk>=24, otherwise below_min. Long literal repeat map separately measured.',rows=full));clock('stage1b_checkpoint')
 rows=[r for r in stream(path/'rows.jsonl') if r['id'] in ('K0','R_6_3')];strata={};correlations={}
 for arm in ('K0','R_6_3'):
  av=[r for r in rows if r['id']==arm]
  for scope,fn in [('language',lambda r:r['language']),('book',lambda r:str(r['book']['id'])),('opening_root',lambda r:str(r['book']['id'])+':'+str(r['book']['start']))]:
   groups=collections.defaultdict(list)
   for r in av:groups[fn(r)].append(r)
   strata[arm+'/'+scope]={k:dict(n=len(v),S2_band=sum(45<=r['S2']<=95 for r in v),E8_window=sum(45<=r['S2']<=95 and r['E8'] is not None and abs(r['E8']-.227)<=.03 for r in v),J_join=sum(45<=r['S2']<=95 and r['E8'] is not None and abs(r['E8']-.227)<=.03 and r['J']>=90 for r in v)) for k,v in groups.items()}
  for lang in ('all','en','fi'):
   v=[r for r in av if r['trial'] in sourceby and (lang=='all' or r['language']==lang)];out={}
   for f in ('rigid_run_count','longest_run','quoted_positions'):
    x=[sourceby[r['trial']][f] for r in v];y=[r['J'] for r in v];val=float(spearmanr(x,y).statistic) if len(set(x))>1 and len(set(y))>1 else None
    halves=[v[::2],v[1::2]] if lang!='all' else [[r for r in v if r['language']==l] for l in ('en','fi')]
    out[f]=dict(reliability_ceiling=None,ceiling_status='NOT_IDENTIFIABLE:751 has one key per source. Disjoint source halves do not repeat latent units. Pearson variance shares give no universal Spearman ceiling. Source counter deterministic given text.',Spearman=val,n=len(v),split_diagnostic=[float(spearmanr([sourceby[r['trial']][f] for r in h],[r['J'] for r in h]).statistic) if len(set(sourceby[r['trial']][f] for r in h))>1 else None for h in halves])
   correlations[arm+'/'+lang]=out
 save('J_SOURCE_ASSOCIATION.json',dict(status='DESCRIPTIVE',reliability_ceiling_stated_first=True,source_counter_definition='maximal literal plaintext repeats length>=24 after protected fork; quoted_positions=union including inherited repeats',strata=strata,correlations=correlations,all_saved_rows=len(rows),source_counts_n=256,opening_root_definition='public book id and original normalized source start'))
 save('STAGE1_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,limit=1500,no_cipher_draws=True));clock('stage1_checkpoint')
if __name__=='__main__':main()
