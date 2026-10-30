import json,pathlib,math,hashlib,itertools,time
import numpy as np
from instrument694 import counts,terms,oracle,match,OPEN
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
# Explicit opening-only invariance and full-vector permutation covariance; post-census controls.
bodies=[[((i*7+j)%83) for j in range(o+16)] for i,o in enumerate(OPEN)];changed=[x[:] for x in bodies]
for i,o in enumerate(OPEN):
 for j in range(o):changed[i][j]=(changed[i][j]+31)%83
assert np.array_equal(counts(bodies),counts(changed));c=counts(bodies);base=terms(c);perm=[8,6,4,2,0,1,3,5,7];q=terms(c[perm]);assert math.isclose(base['b'],q['b'],abs_tol=1e-10);assert np.allclose(np.array(base['self'])[perm],q['self']);assert np.allclose(np.array(base['alloc'])[perm],q['alloc']);rev=terms(c[:,::-1]);assert np.allclose(np.array(base['labels'])[::-1],rev['labels']);assert np.allclose(base['pairs'],rev['pairs']);assert match(base,oracle(c))
# Regenerated packet equality was checked by the pilot. Verify saved-census terms directly against its generated ciphertexts.
saved={}
for line in (G/'own_rows.jsonl').open():
 r=json.loads(line);saved[r['trial'],r['arm']]=r
num=0
for line in (G/'replay/pilot/packets.jsonl').open():
 p=json.loads(line)
 if p['control']:continue
 r=saved[p['trial'],'R' if p['id']=='R_6_3' else 'K'];c=counts(p['S']);assert c.tolist()==r['counts'] and match(terms(c),r['value']);num+=1
assert num==16
(D/'POSTCHECK.json').write_text(json.dumps({'status':'PASS','opening_only_invariance':'PASS (post-census)','body_and_label_permutation_covariance':'PASS (post-census)','seed_replayed_packets_compared_to_saved_counts_and_full_vectors':num,'timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},indent=2)+'\n')
summary=json.loads((G/'census_report/summary.json').read_text());(D/'SUMMARY.json').write_text(json.dumps(summary,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
lines=['# Full retained-body decomposition','', 'Means are per selected group. Signed pairs are ordered 1–2, 1–3, …, 8–9. Shares are means of per-group shares.','']
for key,record in summary.items():
 lines.extend([f'## {key}',''])
 for arm in ('R','K'):
  x=record['arms'][arm];f=lambda v: ', '.join(f'{z:.9f}' for z in v)
  lines.append(f"{arm}: n={x['n']}; mean b={x['b']:.9f}; mean self={sum(x['self']):.9f}; mean signed cross={sum(x['pairs']):.9f}; nearest-rank b 2.5%/median/97.5% = {f(x['b_nearest_rank_025_50_975'])}; top 1/5/10/20 shares = {f(x['rank_shares'])}.")
  lines.append(f"  Nine body allocations: {f(x['alloc'])}.");lines.append(f"  Nine body self terms: {f(x['self'])}.");lines.append(f"  36 body-pair terms: {f(x['pairs'])}.")
 R,K=(record['arms'][a] for a in ('R','K'));interval=record['difference_intervals'][0];lines.append(f"K − R mean b = {K['b']-R['b']:.9f}; self = {sum(K['self'])-sum(R['self']):.9f}; cross = {sum(K['pairs'])-sum(R['pairs']):.9f}; bootstrap 95% interval for mean b difference = [{interval['low']:.9f}, {interval['high']:.9f}] ({interval['valid']} valid).")
 lines.append('')
(D/'DETAILS.md').write_text('\n'.join(lines).rstrip()+'\n')
