from common import *
S=load('stats295',PRIOR/'stats.py')
P=load('physical283',SP/'physical.py')
def scores(qs):
 out=[]
 for q in qs:
  s=S.score(q);s['mask_template']=all((q['S'][0][t]==q['S'][1][t])==(t<24 or 28<=t<32 or 36<=t<49) for t in range(49));out.append(s)
 return out
def close(name,qs,ss):
 p=GEN/(name+'_scores.jsonl')
 with p.open('x') as f:
  for s in ss:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
 save(name.upper()+'_CLOSED_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(GEN/(name+'_packets.jsonl')),pin(p)],closed_before_aggregation=True))
def cells(ss):
 out={a:S.strata([s for s in ss if s['id']==a]) for a in dict.fromkeys(s['id'] for s in ss)}
 for a,c in out.items():c['mask_template_count']=sum(s['mask_template'] for s in ss if s['id']==a)
 return out
def baseline():
 clock('1 before confound protocol')
 protocol=dict(n=16,trials=balanced(295010000,16),arms=['K0','K1W8','K2W8','TB3'],source='unchanged271 A+BE3, nine pinned books, opening tree',chart='exact283 chart tapes with fresh295 trial IDs; chart-zero K0 is direct TC8',interval='exact distribution-free paired median sign/order-statistic confidence interval, coverage >=95%; no new significance test')
 save('CONFOUND_PROTOCOL.json',protocol)
 save('CONFOUND_CODE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(OUT/n) for n in ['common.py','worker.cjs','encoders.cjs','baseline.py','ACCESS.json','CONFOUND_PROTOCOL.json']]))
 qs=node([dict(id=a,trial=t,stage='confound',control=False) for t in protocol['trials'] for a in protocol['arms']],'confound');ss=scores(qs);close('confound',qs,ss)
 chars=sum(P.verify(q) for q in qs)
 for q in qs:
  if q['id']=='K0':
   outputs=[]
   for p in q['pt']:
    d=q['key']['deck'][:];o=[]
    for a in p:o.append(d[q['key']['read'][a]]);d=[d[i] for i in q['key']['actions'][a]]
    outputs.append(o)
   assert outputs==q['S']
 c=cells(ss);ci={a:exact_interval([-d for d in diffs(ss,a)]) for a in ['K1W8','K2W8']};ci['K0_minus_TB3']=exact_interval([-d for d in diffs(ss,'K0','TB3')])
 save('CONFOUND.json',dict(status='PASS',cells=c,paired_arm_minus_K0=ci,physical_characters=chars,packets=len(qs),chart_established={a:not (z['interval'][0]<=0<=z['interval'][1]) and z['median']<0 for a,z in ci.items() if a!='K0_minus_TB3'},note='Intervals describe paired population median differences under independent groups; central95 arm ranges are empirical ranges, not confidence intervals.'))
 clock('1 confound checkpoint')
 print(json.dumps({'medians':{a:c[a]['E8']['median'] for a in c},'intervals':ci},indent=2))
if __name__=='__main__':baseline()
