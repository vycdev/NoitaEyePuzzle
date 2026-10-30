import anatomy672 as a,json

def run():
 a.stamp('endpoint_start');rs=json.loads((a.G/'qualifying_intervals.json').read_text());packets={(p['trial'],p['id']):p for p in map(json.loads,(a.G/'selected_packets.jsonl').read_text().splitlines())};out=[]
 for r in rs:
  p=packets[r['trial'],r['arm']]
  if p['control']:continue
  i,j=r['pair'];sources=[p['pt'][i],p['pt'][j]];end=min(map(len,sources));states=[]
  for source in sources:
   f=a.engine(p['key'],source+[0]);v=a.engine(p['key'],source+[0],True);assert f==v;states.append(f[end])
  x,y=states;out.append({'trial':r['trial'],'arm':r['arm'],'common_end':end,'deck_equal':x['deck']==y['deck'],'complete_state_equal':all(x[k]==y[k] for k in ('deck','queue','history','last'))})
 a.save(a.D/'ENDPOINTS.json',out);a.stamp('endpoint_end',witnesses=len(out));print('endpoint states',len(out),'equal complete states',sum(x['complete_state_equal'] for x in out))
if __name__=='__main__':run()
