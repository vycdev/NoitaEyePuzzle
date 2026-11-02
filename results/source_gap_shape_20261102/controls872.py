from common872 import *
from path872 import *
from verify872 import verify_packet
from reduce872 import *
from stage1_872 import source_transport
import copy

def rows(stage,kind):return [json.loads(x)for x in(G/(stage+'_'+kind)/'rows.jsonl').open()]
def main():
 clock('stage2_controls_before');started=time.monotonic();checks=[];faults=[];rr=rows('rehearsal','C');ss=rows('rehearsal','S');allp=[]
 for kind in ['C','S']:
  for line in(G/('rehearsal_'+kind)/'packets.jsonl').open():
   p=json.loads(line);verify_packet(p);allp.append(p)
 checks.append(dict(name='every_rehearsal_packet_independent',n=len(allp)))
 # Every real row reaches table, finalizer and renderer, including null-parent audit.
 def path(valid,reason):
  label=source_label(rr,0,list(range(6)),read(D/'STAGE1.json'),controls=valid)
  text=report(tables(rr),dict(source=label));assert label in text
  if not valid:assert label=='FAILED_CONTROL';faults.append(dict(name=reason,label=label,report_rendered=True))
  return label
 path(True,'clean')
 p=next(p for p in allp if p['row']['arm']=='C4_I_ARC');s=p['proof']['source'];k=p['proof']['key'];t=872210000
 wrong=generate(t,0,rho=1,four=1,lag=3);assert not wrong['reject']
 wrongS=text_packet(wrong,k,'I_ARC');wrongr,H=observe(wrongS,t,'WRONG_LAG','control',{'language':'en'})
 parser_ok=all(a[j]!=a[j-2]or wrong['A']-1 in a[j-2:j+1]for a in wrong['pt']for j in range(2,len(a)))
 assert not parser_ok;path(parser_ok,'parser_wrong_lag')
 kbad=copy.deepcopy(k);kbad['d']=4;badS=[encode(a,kbad)for a in s['pt']];br,H=observe(badS,t,'FIFO_OFF_BY_ONE','control',{'language':'en'})
 try:ok=[decode(a,k)for a in badS]==s['pt']
 except (KeyError,ValueError):ok=False
 assert not ok;path(ok,'FIFO_depth_off_by_one')
 bad=copy.deepcopy(p);bad['row']['gap_counts'][0]+=1
 try:verify_packet(bad);ok=True
 except AssertionError:ok=False
 assert not ok;path(ok,'gap_counter_off_by_one')
 parent=next(p for p in allp if p['row']['arm']=='C0_I_ARC');nu=next(p for p in allp if p['row']['arm']=='C0_I_ARC_NULL');bad=copy.deepcopy(nu);bad['row']['null']['parent_arm']='C0_K0P'
 ok=bad['row']['null']['parent_arm']==parent['row']['arm']and bad['row']['null']['parent_hash']==parent['row']['packet_hash'];assert not ok;path(ok,'wrong_machine_null')
 bad=copy.deepcopy(next(p for p in allp if p['row']['closures']>1));bad['row']['closures']=1;bad['row']['closures_exact']=False
 try:verify_packet(bad);ok=True
 except AssertionError:ok=False
 assert not ok;path(ok,'capped_closure_counter')
 P=read(D/'PROTOCOL.json');frozen=canon(P['region']);modified=copy.deepcopy(P);modified['region'][0][1]=9;ok=canon(modified['region'])==frozen;assert not ok;path(ok,'region_changed_after_pilot_simulation')
 # Known correlation in physically valid FIFO3 reset windows. The two reader
 # indices are mixed uniform/matching; future letters realize those indices.
 A=27;n=16384;mix=.2;rng=random.Random(seed('physical-correlation'));T=[k['S'][k['S'][p]]for p in range(83)];pairs=[(a,b)for a in range(A)for b in range(A)];yes=[(a,b)for a,b in pairs if T[k['read'][b]]==k['read'][a]];assert yes;q0=len(yes)/A**2
 bodies=[]
 for _ in range(n):
  a,b=rng.choice(yes if rng.random()<mix else pairs);mid=rng.randrange(A);end=(b-a-mid-2)%A;bodies.append([a,mid,end])
 h,g=source_transport(bodies,k);out=[encode(b,k)for b in bodies];count=sum(b[0]==b[2]for b in out);assert count==g[0];assert all(decode(c,k)==b for b,c in zip(bodies,out))
 measured=g[0]/n-h[0]/n;known=mix*(1-q0);se=math.sqrt((q0+known)*(1-q0-known)/n);ok=abs(measured-known)<5*se;assert ok;path(ok,'physical_planted_source_correlation');checks.append(dict(name='physical_planted_source_correlation',n=n,known=known,measured=measured,se=se,baseline=q0))
 # Natural-source diagnostics use public normalized books, not synthetic Gibbs draws.
 natural=[]
 for b in books():
  text=b['text'];space=b['alphabet'][-1];v={}
  for gap in [2,4]:
   matches=sum(text[t]==text[t-gap]for t in range(gap,len(text)));within=sum(text[t]==text[t-gap]and space not in text[t-gap:t+1]for t in range(gap,len(text)));opp=sum(space not in text[t-gap:t+1]for t in range(gap,len(text)));v[str(gap)]=dict(matches=matches,opportunities=len(text)-gap,all_rate=matches/(len(text)-gap),within_word_matches=within,within_word_opportunities=opp,within_word_conditional_rate=within/opp,within_word_per_character=within/(len(text)-gap))
  natural.append(dict(book=b['book'],language=b['language'],characters=len(text),lag=v))
 write(D/'NATURAL_LANGUAGE.json',dict(books=natural));write(D/'CONTROLS.json',dict(status='PASS',checks=checks,faults=faults,rehearsal_rows=len(rr)+len(ss),known_correlation_pass=True,seconds=time.monotonic()-started,protocol_sha256=sha(D/'PROTOCOL.json')))
 checkpoint('stage2_complete',controls='PASS',faults=len(faults),rehearsal_packets=len(allp));checkpoint('stage3_before',pilot_n=128)

if __name__=='__main__':main()
