"""Use the second permitted worker to finish the key Eye and one parent sweep."""
from cs1213_stage1 import *
def main():
 clock('stage1_priority_complete_counts');disk('priority');worker_policy('priority')
 starts=[json.loads(s)for s in(R/'CLOCK1213.jsonl').read_text().splitlines()];end=dt.datetime.fromisoformat(next(x['utc']for x in starts if x['stage']=='stage1'))+dt.timedelta(minutes=50)
 dump('STAGE1_PRIORITY_PROTOCOL1213',dict(utc=utc(),stage1_deadline=end.isoformat(),worker_total_limit=2,primary='Existing single-thread cohort prefix sweeps continue unchanged.',secondary='One single-thread exact Eye sweep, then one parent if time remains.',no_DFA_no_decode=True,binary=pin(G/'core_v2'),reason='Complete an informative AF count/first-death record within the owner50-minute stage budget instead of only censored cohort scans.'))
 packets=read(G/'inputs/core_packets.json');rows=[]
 for name in ['Eye_PFXWORD7','Eye_PFXCOUNT7_parent0']:
  remain=(end-dt.datetime.now(dt.timezone.utc)).total_seconds();cap=min(900,math.floor(remain-35))
  if cap<60:break
  tag='priority_'+name+'_ALIGN_ONLY';ip=G/f'inputs/{tag}.txt';ip.write_text(serialize(packets[name],cap));m=wave([(tag,[str(G/'core_v2'),str(ip),str(G/f'outputs/{tag}.json'),'256','-2'],cap+5)],'priority_'+name);o=read(G/f'outputs/{tag}.json');rows.append(dict(name=name,output=o,resource=m[tag],input=pin(ip),raw=pin(G/f'outputs/{tag}.json')));dump('PRIORITY_COUNTS1213',dict(utc=utc(),rows=rows))
 clock('stage1_priority_complete')
if __name__=='__main__':main()
