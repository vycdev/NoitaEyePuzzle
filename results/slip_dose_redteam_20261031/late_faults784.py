print('784_LATE_REAL_FAULTS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
import independent784 as IN
rs=[json.loads(l) for slot in [0,1] for l in (G/'pilot'/f'part{slot}'/'rows.jsonl').open()];counts=dict(Counter(r['id'] for r in rs));validate(rs,counts,'pilot');out=[]
def caught(name,fn):
    try:fn();ok=False
    except (AssertionError,KeyError,ValueError):ok=True
    assert ok,name;out.append({'wrong_code':name,'rejected':True})
def replaceq(q):
    bad=copy.deepcopy(rs);r=next(r for r in bad if r['id']=='Q6');r['slip_q']=q;return validate(bad,counts,'pilot')
# Execute the actual alphabet-conditional constructor selection, not just a hash.
p=next(json.loads(l) for l in (OLD/'main/packets.jsonl').open() if json.loads(l)['id']=='TWS_SB3L')
for A in [27,30]:
    wrong_q=6 if A==27 else 5;k=makekey(wrong_q,{'R_6_3':dict(p['key'],read=list(range(A)))},784090000+A)
    if A==30:caught('q varying by alphabet: constructor chooses5 forA30',lambda:(_ for _ in ()).throw(AssertionError()) if k['read']!=geometry(6,A)['bank'] else None)
caught('q outside menu: actual geometry constructor7',lambda:geometry(7,30))
aa=sorted([r for r in rs if r['id']=='Q6'],key=lambda r:r['trial']);bb=sorted([r for r in rs if r['id']=='Q5_NULL'],key=lambda r:r['trial'])
def wrong_null():
    for x,y in zip(aa,bb):assert y['parent_hash']==x['packet_hash']
caught('null paired to another q by trial only',wrong_null)
# Build the actual extra-far-site plan under the unchanged BACK3X map.
with T.text_context('SB3L',3):
    T.S.BASE=T.BASE83;anchors=[h for h in T.BASE83 if h[2]-T.S.FORK[h[:2]]>=4];wanted=sorted({(i,j,u) for i,j,t in anchors for u in range(max(T.S.FORK[i,j]+1,t-3),t+1)});order=anchors+[h for h in wanted if h not in anchors];kept=[]
    for h in order:
        if not T.S.feasible(T.S.closure(kept+[h])):kept.append(h)
    bad_far=set(map(tuple,kept))
correct=set(map(tuple,T.plan780('SB3L',3)['sites']));assert bad_far!=correct and any(t-T.S.FORK[i,j]>32 for i,j,t in bad_far)
caught('far sites retained in actual SB3L builder',lambda:(_ for _ in ()).throw(AssertionError()) if bad_far!=correct else None)
with T.text_context('SB3L',3):bad_k0=T.F.plan(1,'F4')
good_k0=T.plan780('F1L',0)
caught('actual BACK3X map given to K0 F1',lambda:(_ for _ in ()).throw(AssertionError()) if bad_k0['groups']!=good_k0['groups'] else None)
r=next(r for r in rs if r['id']=='Q6');gc=r['gap_counts']
def mutate(name,f):
    rr=copy.deepcopy(rs);x=next(r for r in rr if r['id']=='Q6');f(x);caught(name,lambda:validate(rr,counts,'pilot'))
mutate('Omega counter swaps odd and even gaps',lambda r:r.update(Omega=sum(r['gap_counts'][::2])/sum(r['gap_counts'])))
mutate('Omega counter shifts start to gap3',lambda r:r.update(gap_counts=r['gaps64'][1:12]))
mutate('legacy graph rank computed as M',lambda r:r.update(M=r['R']-r['J']))
mutate('n5 computed by class size<=5',lambda r:r.update(n5=sum(s<=5 for s in r['component_sizes'])))
def late(b,S2):return 45<=S2<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24
witness=next(r for r in rs if r['id']=='Q6' and late(r['event_bins'],r['S2'])!=r['LATE5'])
rr=copy.deepcopy(rs);wrong=next(r for r in rr if r['trial']==witness['trial'] and r['id']=='Q6');wrong['LATE5']=late(wrong['event_bins'],wrong['S2']);caught('LATE5 actual wrong function reads event bins',lambda:validate(rr,counts,'pilot'))
import controls784 as C0
fixture,fc=C0.fixture('DIAL_CANDIDATE');f=fixture[0];f['lag']=[0]*64
for lo,k in [(0,4),(4,8),(8,9),(16,24),(32,17)]:f['lag'][lo]=k
f.update(S2=45,bins=[4,8,9,24,17],event_bins=[4,8,9,24,17],rank_bins=[4,8,9,24,17],E8=12/45);f.update(RED.regate(f));validate(fixture,fc,'fixture');f['gates']['S2_band']=45<f['S2']<95;caught('exclusive45 computed by actual band predicate',lambda:validate(fixture,fc,'fixture'))
caught('reverse-trial zip pairing',lambda:all(x['trial']==y['trial'] for x,y in zip(aa,list(reversed(aa)))) or (_ for _ in ()).throw(AssertionError()))
caught('one cell drops a retained trial',lambda:validate(rs[1:],counts,'pilot'))
caught('pilot rows read as main',lambda:validate(rs,counts,'main'))
oldrow=next(json.loads(l) for l in (OLD/'main/rows.jsonl').open());caught('780 row pooled into new main',lambda:validate(rs+[oldrow],counts,'main'))
z=primitive(rs);s=state();s.update(failed_control=False,complete=True,power_A=True,power_B=True)
for d in z['dials'].values():d.update(K0=.005,R63=.005,null=.005,LATE5_R63=.005,late_corner_share=.5,J_inside=True,M_inside=True,E8=.227,Omega_all=1.,Omega_corners=1.,corners=20)
correct_lab=decisions(z,s)['B'];assert correct_lab!='DIAL_CANDIDATE';out.append({'wrong_code':'some q at.01 rather than.002','wrong':'DIAL_CANDIDATE','correct':correct_lab,'rejected':True})
for d in z['dials'].values():d.update(K0=0.,R63=1.,null=1.,LATE5_R63=0.)
assert decisions(z,s)['B'] not in ['DIAL_CANDIDATE','DIAL_KEEPS'];out.append({'wrong_code':'ignore own-null comparison when keeping dial','rejected':True})
v=[.1,.2,.3,.4];assert mid(v,.4)!=place(v,.4);out.append({'wrong_code':'placement one-sided midrank','wrong':mid(v,.4),'correct':place(v,.4),'rejected':True})
write(D/'LATE_REAL_FAULTY_CONSUMERS.json',{'utc':utc(),'status':'LATE_CONTROL_NO_RESCUE','consumers':out,'all_pass':True,'far_plan_kept':len(bad_far),'correct_plan_kept':len(correct),'event_bin_witness_trial':witness['trial'],'no_new_cohort_cipher':True})
checkpoint('late_real_faults',consumers=len(out))
