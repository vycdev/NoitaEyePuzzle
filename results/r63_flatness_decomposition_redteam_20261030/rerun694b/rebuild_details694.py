import json,pathlib
D=pathlib.Path(__file__).resolve().parent;s=json.loads((D/'generated/census_rebuild/summary.json').read_text());lines=['# Full retained-body decomposition','','Means are per selected group. Signed pairs are ordered 1–2, 1–3, …, 8–9. Shares are means of per-group shares.','']
for key,record in s.items():
 lines += ['## '+key,'']
 for arm in ('R','K'):
  z=record['arms'][arm];f=lambda v:', '.join(format(n,'.9f') for n in v)
  lines += [f"{arm}: n={z['n']}; mean b={z['b']:.9f}; mean self={sum(z['self']):.9f}; mean signed cross={sum(z['pairs']):.9f}; nearest-rank b 2.5%/median/97.5% = {f(z['b_nearest_rank_025_50_975'])}; top 1/5/10/20 shares = {f(z['rank_shares'])}.",f"  Nine body allocations: {f(z['alloc'])}.",f"  Nine body self terms: {f(z['self'])}.",f"  36 body-pair terms: {f(z['pairs'])}."]
 r=record['arms']['R'];k=record['arms']['K'];v=record['difference_intervals'][0];lines += [f"K − R mean b = {k['b']-r['b']:.9f}; self = {sum(k['self'])-sum(r['self']):.9f}; cross = {sum(k['pairs'])-sum(r['pairs']):.9f}; bootstrap 95% interval for mean b difference = [{v['low']:.9f}, {v['high']:.9f}] ({v['valid']} valid).",'']
out='\n'.join(lines).rstrip()+'\n';(D/'generated/census_rebuild/details.md').write_text(out);assert out==(D/'DETAILS.md').read_text();(D/'DETAIL_REBUILD.json').write_text(json.dumps({'independently_rendered_from_reconstructed_counts':'byte-identical','timing':'post-census'},indent=2)+'\n')
