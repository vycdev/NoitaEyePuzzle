import anatomy672 as a,json

def run():
 a.stamp('details_start');raw=json.loads((a.G/'traces.json').read_text());lines=['|Arm|Trial|Pair|Observed/source fork|Run (lags)|Containing source-equal interval(s)|Same source/site|Queue+history equal|Deck/state equal|Fixed-site count range|Guard selected|','|---|---:|---|---|---|---|---|---:|---|---|---:|']
 for z in raw:
  if z['type']=='null':continue
  t=z['trace'];r=t['interval'];ticks=[q for q in t['ticks'] if r['start']<=q['position']<=r['end']];n=len(ticks);qs=sum(q['left']['queue']==q['right']['queue'] and q['left']['history']==q['right']['history'] for q in ticks);fs=[len(q['fixed']) for q in ticks];gs=sum(q['left']['guard_index']==q['left']['source'] or q['right']['guard_index']==q['right']['source'] for q in ticks)
  vals=[r['arm'],str(r['trial']),'/'.join(a.ROLES[i] for i in r['pair']),f"{r['fork']}/{t['source_fork']}",f"{r['start']}–{r['end']} ({r['start']-r['fork']}–{r['end']-r['fork']})",', '.join(f'{x}–{y}' for x,y in t['source_intervals_overlapping_run']),f"{sum(t['source_equal'])}/{sum(q['left']['effective']==q['right']['effective'] for q in ticks)}",str(qs),f"{sum(q['deck_equal'] for q in ticks)}/{sum(q['state_equal'] for q in ticks)}",f'{min(fs)}–{max(fs)}',str(gs)]
  lines.append('|'+ '|'.join(vals)+'|')
 (a.D/'DETAILS.md').write_text('\n'.join(lines)+'\n');a.stamp('details_end')
if __name__=='__main__':run()
