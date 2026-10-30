"""Frozen production detailed Markdown renderer for the complete summary."""
def render(summary):
 lines=['# Full retained-body decomposition','','Means are per selected group. Signed pairs are ordered 1–2, 1–3, …, 8–9. Shares are means of per-group shares.','']
 for key,record in sorted(summary.items()):
  lines.extend([f'## {key}',''])
  for arm in ('R','K'):
   x=record['arms'][arm];f=lambda v:', '.join('null' if z is None else f'{z:.9f}' for z in v)
   if not x['n']:
    lines.append(f'{arm}: n=0; statistics undefined.');continue
   lines.append(f"{arm}: n={x['n']}; mean b={x['b']:.9f}; mean self={sum(x['self']):.9f}; mean signed cross={sum(x['pairs']):.9f}; nearest-rank b 2.5%/median/97.5% = {f(x['b_nearest_rank_025_50_975'])}; top 1/5/10/20 shares = {f(x['rank_shares'])}.")
   lines.append(f"  Nine body allocations: {f(x['alloc'])}.");lines.append(f"  Nine body self terms: {f(x['self'])}.");lines.append(f"  36 body-pair terms: {f(x['pairs'])}.")
  R,K=(record['arms'][a] for a in ('R','K'));v=record['difference_intervals'][0]
  if R['n'] and K['n'] and v['valid']:
   lines.append(f"K − R mean b = {K['b']-R['b']:.9f}; self = {sum(K['self'])-sum(R['self']):.9f}; cross = {sum(K['pairs'])-sum(R['pairs']):.9f}; bootstrap 95% interval for mean b difference = [{v['low']:.9f}, {v['high']:.9f}] ({v['valid']} valid).")
  else:lines.append(f"K − R mean b undefined; bootstrap valid = {v['valid']}.")
  lines.append('')
 return '\n'.join(lines).rstrip()+'\n'
