print('784_LATE_SAVED_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from independent_floors784 import floors
from decision784 import *
from scipy.stats import binomtest
gs=defaultdict(list)
for line in (OLD/'main/rows.jsonl').open():
    r=json.loads(line);gs[r['id']].append(r)
corner=[r for r in gs['TWS_SB3L'] if r['CMm5']]
checks=[]
def check(name,got,wanted,tol=0):
    ok=abs(got-wanted)<=tol if isinstance(got,(int,float)) else got==wanted
    checks.append({'claim':name,'got':got,'quoted':wanted,'confirmed':bool(ok)})
check('q6 CMm5',len(corner),185)
for f,w in [('S2',66),('J',117),('M',12),('R',390),('passages',17),('closures',37)]:check('q6 corner '+f,float(np.median([r[f] for r in corner])),w)
check('q6 corner E8',float(np.median([r['E8'] for r in corner])),.237,.0005)
check('q6 corner raw bins',np.median([r['bins'] for r in corner],axis=0).tolist(),[3,13,19,30,16])
check('q6 first failure passages',sum(r['first_failed']=='passages' for r in gs['TWS_SB3L']),2609)
check('q6 b median',float(np.median([r['b'] for r in gs['TWS_SB3L']])),87,.5)
check('q6 B15 percent',100*sum(r['B15'] for r in gs['TWS_SB3L'])/4096,26.7,.05)
for a,w,l in [('K0_W1L',184,19),('K0_F1L',184,37),('R63_SB3L',177,128),('TWS_SB3L_NULL',69,0)]:
    p=paired(gs['TWS_SB3L']+gs[a],'TWS_SB3L',a,'CMm5');check('CMm5 versus '+a,[p['wins'],p['losses']],[w,l])
lr=paired(gs['TWS_SB3L']+gs['TW_SB3L'],'TWS_SB3L','TW_SB3L','LATE4');check('q6 versus TW LATE4',[lr['wins'],lr['losses']],[512,769])
for a in ['TWS_SB3L','R63_SB3L','K0_F1L']:
    cc=[r for r in gs[a] if r['CMm5']];checks.append({'claim':a+' within-corner R central95','got':T.desc([r['R'] for r in cc])['central95'],'status':'DESCRIPTIVE'})
forms=defaultdict(list)
for slot in [0,1]:
    for line in (ROOT/'results/marathon42_20261031/generated/main'/f'part{slot}'/'rows.jsonl').open():
        r=json.loads(line)
        if r['id'].startswith('RECORD_LEMMA_FIELDS'):forms[r['id']].append(r)
spectra={};target=np.asarray([5,9,26,11,12,12,11,18,11,10,7])
for a,rs in forms.items():
    mat=np.asarray([r['raw'][:11] for r in rs]);mean=mat.mean(axis=0);chis=((mat-mean)**2/np.maximum(mean,.5)).sum(axis=1);ec=float(((target-mean)**2/np.maximum(mean,.5)).sum())
    spectra[a]={'n':len(rs),'mean_gaps':mean.tolist(),'gap_2_le5':int((mat[:,0]<=5).sum()),'gap_2_lower_add1':float((1+(mat[:,0]<=5).sum())/(len(rs)+1)),'gap_2_Bonferroni11':min(1,float(11*(1+(mat[:,0]<=5).sum())/(len(rs)+1))),'GAPCHI_Eye':ec,'GAPCHI_upper':float((chis>=ec).mean()),'Omega_two_sided':place([r['Omega'] for r in rs],60/132)}
write(D/'OWNER_COUNTS_CONFIRMED.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE','checks':checks,'all_exposed_count_checks_confirmed':all(c.get('confirmed',True) for c in checks),'forms_saved_spectra':spectra,'historical_gap2':'730 already tabulated gap2=5 and upper placements .9514/.9424 on two K0 populations. 735 retained the full11-gap spectrum. The low gap2 was known; q6-specific severity is new conditional evidence.'})
# Complete the independent MF / CMm5 saved audit after the contract disclosure.
chosen={};quota=Counter()
for a in ['TWS_SB3L','R63_SB3L','K0_F1L']:
    for r in gs[a]:
        take=quota[a,r['language']]<128
        if take:quota[a,r['language']]+=1
        if take or (a=='TWS_SB3L' and r['CMm5']):chosen[r['trial'],a]=r
counts=Counter();deltas=[]
for line in (OLD/'main/packets.jsonl').open():
    p=json.loads(line);key=p['trial'],p['id']
    if key not in chosen:continue
    r=chosen[key];z=floors(p['S']);g=separate_graph(p['S']);nf=all(r['gates'][k] for k in ['no_doubles','S2_band','bin1','bin2','R_band','J_band'])
    z['CMm5']=z['MF'] and nf and g['largest']<=5
    diff={f:{'independent':v,'saved':r[f]} for f,v in z.items() if v!=r[f]}
    if diff:deltas.append({'trial':key[0],'id':key[1],'differences':diff})
    counts[p['id']]+=1
    if sum(counts.values())%64==0:heartbeat()
write(D/'LATE_INDEPENDENT_FLOORS_SAVED.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE_NOT_BLIND','counts':dict(counts),'differences':deltas,'passed':not deltas,'implementation':'new Python partial-permutation noncommutativity/triangle observer, reversal-canonical simple-cycle enumeration on independent detector hits; no old algebra call'})
# Minimal saved synthetic witnesses for every resolved implementation issue.
import types,ctypes as C
import independent784 as IN
snapshot=types.ModuleType('initial784');snapshot.__file__=str(G/'independent_initial784.py');exec(compile((G/'independent_initial784.py').read_bytes(),snapshot.__file__,'exec'),snapshot.__dict__)
oldplan=snapshot.sb3l_plan();newplan=IN.sb3l_plan();locator=read(G/'first_difference_locator.json')
p=next(json.loads(line) for line in (OLD/'main/packets.jsonl').open() if json.loads(line)['trial']==locator['trial'] and json.loads(line)['id']==locator['id']);assert p['packet_hash']==locator['packet_hash']
def windows(libname):
    lib=C.CDLL(str(G/libname));lib.discover784.argtypes=[C.POINTER(C.c_int),C.POINTER(IN.Hit),C.c_int];hh=(IN.Hit*4096)();n=lib.discover784(T.R.ints(sum(p['S'],[])),hh,4096);assert n>=0;return list(hh[:n])
before=windows('independent784.dylib');after=windows('independent784_repaired.dylib');key=lambda h:(h.i,h.j,h.s,h.t,h.u,h.v)
bk={key(h) for h in before};ak={key(h) for h in after};examples={}
cut=[0]*9
for j in range(1,9):cut[j]=max(T.R.lcp(p['S'][i],p['S'][j]) for i in range(j))
for h in before+after:
    k=key(h)
    if (k in bk)==(k in ak):continue
    a=p['S'][h.i][h.s:h.t];b=p['S'][h.j][h.u:h.v];lit=sum(x==y for x,y in zip(a,b));distinct=len(set(a));why=None
    if h.s<cut[h.i] or h.u<cut[h.j]:why='ordered opening removal'
    elif 4*lit>len(a):why='literal fraction over25percent'
    elif len(a)-distinct<3:why='fewer than3 repeated occurrences'
    elif len(a)==24:why='length24 is admissible'
    elif distinct<12:why='richness counts repeated occurrences, not12 distinct symbols'
    else:why='left maximality or combined admission'
    example={'i':h.i,'j':h.j,'start':h.s,'other_start':h.u,'length':h.n,'distinct':distinct,'repeated_occurrences':len(a)-distinct,'literal':lit,'ordered_cuts':[cut[h.i],cut[h.j]],'initial_admitted':k in bk,'correct_admitted':k in ak,'synthetic_pair':[a,b]}
    if why not in examples or example['length']<examples[why]['length']:examples[why]=example
codec=None
for line in (OLD/'main/packets.jsonl').open():
    pp=json.loads(line)
    if pp['id']!='R63_SB3L':continue
    for n in range(1,20):
        body=pp['pt'][0][:n];wrong=snapshot.encode(body,pp['key']);correct=IN.encode(body,pp['key'])
        if wrong!=correct:codec={'trial':pp['trial'],'body':0,'prefix_length':n,'plain':body,'initial_IRREG_dispatch':wrong,'correct_RAIL_dispatch':correct};break
    break
write(D/'MINIMAL_DIFFERENCE_CASES.json',{'utc':utc(),'all_faults_on_new_side':True,'no_780_rebuild_fault':not deltas,'detector_saved_trial':p['trial'],'detector_examples':examples,'SB3L_anchor_scope':{'initial_only':sorted(set(map(tuple,oldplan['sites']))-set(map(tuple,newplan['sites']))),'correct_only':sorted(set(map(tuple,newplan['sites']))-set(map(tuple,oldplan['sites']))),'initial_kept':len(oldplan['sites']),'correct_kept':len(newplan['sites']),'reason':'Lag1/3 base anchors were retained in initial reconstruction; words admit only lag>=4 anchors before backward expansion.'},'codec':codec,'initial_source_hash':filehash(G/'independent_initial784.py')})
checkpoint('late_saved_full',counts=dict(counts),differences=len(deltas))
