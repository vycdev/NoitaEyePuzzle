"""Identity-only split; never derive split from feature values."""
import collections,hashlib,json,pathlib
ROOT=pathlib.Path('/Users/vycdev/code')
BASE=pathlib.Path(__file__).resolve().parent
FILES=[('121',ROOT/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3'),('141',ROOT/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','TB3'),('166',ROOT/'NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','TB3'),('O3',ROOT/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3')]
def hash_(x):return hashlib.sha256(x.encode()).hexdigest()
def main():
 rows=[]
 for cohort,path,arm in FILES:
  for line in path.open():
   q=json.loads(line)
   if q['id']==arm:
    rows.append(dict(cohort=cohort,trial=q['trial'],language=q['language'],book=q['book']['id'],source=q['source_hash'],key=q['key_hash']))
 blocks=collections.defaultdict(list)
 for r in rows:blocks[r['cohort'],r['language'],r['book']].append(r)
 for cohort in ('121','141','166','O3'):
  keys=sorted(k for k in blocks if k[0]==cohort);extras=128-sum(len(blocks[k])//2 for k in keys)
  # Allocate necessary odd-block extras by independent digest, not family outcomes.
  odd=sorted((k for k in keys if len(blocks[k])%2),key=lambda k:hash_('211000000|block|'+str(k)))
  assert 0<=extras<=len(odd)
  for k in keys:
   n=len(blocks[k])//2+(k in odd[:extras]);ordered=sorted(blocks[k],key=lambda r:hash_('211000000|group|'+r['source']+'|'+r['key']))
   for i,r in enumerate(ordered):r['split']='development' if i<n else 'held_out';r['group_digest']=hash_('211000000|group|'+r['source']+'|'+r['key'])
 assert len(rows)==1024 and all(sum(r['split']=='development' for r in rows if r['cohort']==c)==128 for c in ('121','141','166','O3'))
 assert len({r['source'] for r in rows})==len(rows) and len({r['key'] for r in rows})==len(rows)
 out=BASE/'generated'/'SPLIT.json';out.write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
 print(json.dumps({'counts':dict(collections.Counter((r['cohort']+':'+r['split']) for r in rows)),'exposed_first_O3':next(r['split'] for r in rows if r['cohort']=='O3' and r['trial']==124200000),'split_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}))
if __name__=='__main__':main()
