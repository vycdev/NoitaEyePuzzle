"""Exercise faulty code paths on fixed inputs; no mutation of fixture inputs."""
import json,itertools,collections
import split702 as s
P=s.P
# First mismatch at 1, then equal hit / unequal hit / equal miss / unequal miss.
p=[[0,1,2,3,4,5],[0,9,2,8,4,9]]; c=[[0,1,6,7,8,9],[0,9,6,7,0,1]]
good=s.reduce(s.literal(p,c)); assert good[:32,:,0].sum()==4 and good[:32,:,1].sum()==2

def off_by_one(pt,ct):
 f=next(i for i,(a,b) in enumerate(zip(ct[0],ct[1])) if a!=b); return [(k,int(pt[0][f+k-1]==pt[1][f+k-1]),int(ct[0][f+k-1]==ct[1][f+k-1])) for k in range(1,len(ct[0])-f)]
def missing_equal_opps(v): return int(v[:,0,0].sum())
def wrong_sum(v): return int(v[:33,:,1].sum())
def swapped(v): return {'equal':int(v[:32,0,1].sum()),'unequal':int(v[:32,1,1].sum())}
def bad_join(rows): return [(r,rows[(i+1)%len(rows)]) for i,r in enumerate(rows)]
def bad_attachment(rows):
 bytrial={x['trial']:x for x in rows if x['role']=='DICE24'}
 return [(x,bytrial[x['trial']]) for x in rows if x['role']=='DP24']
def validate(pairs):
 return all(a['trial']==b['trial'] and a['source']==b['source'] and a['role']!=b['role'] for a,b in pairs)
def pooled_bootstrap(events, draw): return sum(events[i] for i in draw)/len(draw)
def block_bootstrap(blocks, draw): return sum(blocks[i] for i in draw)/len(draw)
def bad_report(total,n_roles,n_blocks):return total/(n_roles*n_blocks)
longp=[[0,1]+[2]*70,[0,9]+[2]*70]; v=s.reduce(s.literal(longp,longp))
rows=[{'trial':1,'role':'DICE24','source':'one'},{'trial':1,'role':'DP24','source':'one'},{'trial':1,'role':'K0','source':'one'},{'trial':2,'role':'DICE24','source':'two'},{'trial':2,'role':'DP24','source':'two'}]
# Same-trial attachment bug: source comes from a third role with a different attached source.
attachment=[{'trial':1,'role':'DICE24','source':'wrong'},{'trial':1,'role':'DP24','source':'one'}]
# Asymmetric hit fixture ensures swapped labels cannot pass by a tie.
asym=good.copy();asym[0,1,1]=0
checks={'off_by_one_fork':off_by_one(p,c)[0]!=(1,1,1),'omitted_equal_denominator':missing_equal_opps(good)!=int(good[:,:,0].sum()),'wrong32':wrong_sum(v)!=int(v[:32,:,1].sum()),'swapped_labels':swapped(asym)['equal']!=int(asym[:32,1,1].sum()),'cross_trial_join':not validate(bad_join(rows)),'same_trial_source_misattachment':not validate(bad_attachment(attachment)),'pooled_event_bootstrap':pooled_bootstrap([1,1,0,0],[0,2])!=block_bootstrap([1,0],[0,0]),'wrong_report_denominator':bad_report(1024,3,1024)!=1}
assert all(checks.values()),checks
s.dump(P/'FAULT_CONTROLS.json',{'faults_detected':checks,'expected':'each faulty function differs from fixed truth or is rejected','timing':'follow-up after census: initial pre-census join controls altered fixtures rather than implementing faulty joins; cannot claim full pre-census adversarial coverage'})
print(checks)
