"""Four predeclared deterministic probes; synthetic power before target access."""
from marathon7_20261029 import *
from scipy.optimize import linear_sum_assignment
from selection_matched_families_diagnostics_20261028 import diagnostic
BLOCKS=[(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)]
def freeze():
    s=clock('C before protocol freeze');put('C_STAGE_START.json',dict(awake_seconds=s,cap_seconds=2400))
    p=dict(frozen_utc=now().isoformat(),stage_cap_seconds=2400,synthetic_only_until_power=True,source='Unchanged step76 totalEye(.6), full-XGAK supplied-key encryption; four fresh packets=36 synthetic eye-shaped messages,2EN2FI. Plant all four effects in all36; no plaintext output. Five A-E geometries planted prospectively before effect injection.',pilot_trials=balanced(32400000,4),power='For each probe: aggregate its statistic by SUM over four independent9-message packets; compare to32768 independent joint draws (sum of one retained draw per packet at matching chain/draw). Raw inclusive upper add-one p<.05 plus fresh empirical mixing certification. Failure or resource inability -> UNDERPOWERED; do not evaluate on Eye. Thirty-six messages,not32independent9-message sets.',null=dict(source='Unchanged marathon6 certified block-matching/residual transition kernel, new seeds and new endpoint collector; fresh cohort diagnostics required.',chains=8,draws_per_chain=4096,N=32768,burn=262144,thin=1024,matching='Uniform feasible common83-label block relabelling,then uniform residual exact-count no-double rejection; fixed shared openings and five A-E blocks. Not uniform final packets. Does not preserve all18 detector passages.',seed='202610290656 + global_chain*1000003;global_chain=case*8+chain,case0..3 pilot,case4 Eye',starts='Identity plus7 deterministic Hungarian random feasible matchings; seed202610297701+case*100+chain.',certification='Every packet verifies exact body counts,fixed opening positions,no doubles,common block relabelling. Each of P1/P2/P3/P4/changed_positions must be nonconstant with rank/folded Rhat<=1.01,bulkESS>=400; constant endpoint fails power. Eye additionally certifies every enabled nonconstant endpoint and changed_positions. Empirical mixing,not finite-time proof.',attainable_raw_p=1/32769,attainable_corrected_p=4/32769),probes=[dict(id='P1',name='Per-pair reset',definition='Pairs=(E1,W1),(E2,W2),(E3,W3),(E4,W4). H is frozen canonical detector beyond its opening cuts. Statistic=8*number of within-pair passages - number of other passages + sum over pairs of distinct E/W pairs of number of common detected offsets + (mean shared-label support size for4pairs minus mean for32nonpairs), supports remove OPEN[i]positions. The last count term is fixed by conditional null and cannot supply rarity/state evidence alone.',tail='upper',effect='Three extra E/W paired28-character bijective copies with common offset+5; one pair unaffected. Compare same counts/openings/blocks matched null.'),dict(id='P2',name='c0 body indicator',definition='Statistic=count over9messages of c0==c1_body[OPEN[i]+1], the first position after the protected opening/fork. c0 is external and fixed in null. This is one concrete initial-body indicator relation;no parameter/label/offset menu or opening-class fit.',tail='upper',effect='Set synthetic c0 to that body symbol in all36messages.'),dict(id='P3',name='Labels28/35',definition='Statistic=32*number of within-body adjacent pairs both in{28,35}with both positions outside fixed opening/A-E block masks + sum over9bodies of maximum number of{28,35}in any8-position window wholly outside those masks. Tests clustering/context concentration jointly. Rarity and fixed opening/block membership are invariants under the requested exact-count null;no rarity p-value or post-selection label claim.',tail='upper',effect='Plant alternating28/35 runs at free W2[10:22],E3[20:32],W3[30:42],after synthetic A-E blocks and before final free-boundary repair.'),dict(id='P4',name='Passage length profile',definition='Primary statistic=maximum maximal-window length among all frozen detector passages (0 if none). Report full histogram,median,min,max descriptively. Upper tail tests long/ragged extensions;no extra cut-off search. Compare both block null and two512-plant step76 cohorts m8/full,composite-union p=max(three upper-tail p-values).',tail='upper',effect='One60-character bijective E1[30:90] -> E3[60:120] copy; no extension tuning. Pilot additionally requires separation from both m8/full512-plant reference maxima using matched four-packet sums.',reference_trials=balanced(32500000,512))],multiplicity='Four predeclared probe slots remain charged even if unpowered. Corrected_p=min(1,4*raw_p). SIGNAL iff fresh power passes,null certified,and corrected_p<.05;else NO SIGNAL if evaluated,UNDERPOWERED if not. P4 uses composite-union raw_p. Smallest corrected block p4/32769=.0001220666;P4 finite512-reference floor4/513=.00779727 (joint pilot comparator uses nonoverlapping4packet bundles n128).',raw_input='data/derived/messages.json values;single read only after pilots. Select c0 only if P2 powered;evaluate only powered statistics;no raw input hash or cached packet reuse.',prior_exposure='Task scalars/all9 bodies historically exposed. StageA unintended published arrow exposure disclosed in SCOPE. No heldout or new independent cipher discovery claim.',budget='40min including implementation,pilots,Eye/null and checkpoint;stop resource-dependent parts with explicit UNDERPOWERED/UNAVAILABLE. Overall3h remains. Max2single-thread numerical children+controller.',no_key_fit=True)
    put('PROBES_PROTOCOL.json',p);(OUT/'PROBES_PROTOCOL.sha256').write_text(pin('results/marathon7_20261029/PROBES_PROTOCOL.json')['sha256']+'\n');clock('C frozen probes checkpoint')
def verify():assert pin('results/marathon7_20261029/PROBES_PROTOCOL.json')['sha256']==(OUT/'PROBES_PROTOCOL.sha256').read_text().strip()
def remaining(reserve=0):
    start=read('C_STAGE_START.json')['awake_seconds'];left=start+2400-clock('C budget check')-reserve
    if left<=0:raise RuntimeError('C cap')
    return left
def protected(S):
    kind=[[1 if t<=OPEN[i] else 0 for t in range(len(s))] for i,s in enumerate(S)]
    for i,a,j,b,n in BLOCKS:
        for t in range(n):
            if not kind[i][a+t]:kind[i][a+t]=2
            if not kind[j][b+t]:kind[j][b+t]=2
    return kind
def packet_text(S,c0,flags):return '9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in S)+'\n'+' '.join(map(str,c0))+'\n'+str(flags)+'\n'
def scalar(S,H,c0,flags=15):
    out={};kind=protected(S)
    if flags&1:
        sets=[set(s[OPEN[i]:]) for i,s in enumerate(S)];paired=lambda i,j:i//2==j//2 and i%2==0 and j==i+1
        n=sum(paired(h['i'],h['j']) for h in H);offset=[set(h['offset'] for h in H if h['i']==i and h['j']==i+1) for i in [0,2,4,6]]
        align=sum(len(offset[i]&offset[j]) for i in range(4) for j in range(i+1,4));a=b=0
        for i in range(9):
            for j in range(i+1,9):
                v=len(sets[i]&sets[j])
                if paired(i,j):a+=v
                else:b+=v
        out['P1']=8*n-(len(H)-n)+align+a/4-b/32
    if flags&2:out['P2']=sum(c0[i]==s[OPEN[i]+1] for i,s in enumerate(S))
    if flags&4:
        adj=peak=0
        for i,s in enumerate(S):
            adj+=sum(kind[i][t]==kind[i][t+1]==0 and s[t] in [28,35] and s[t+1] in [28,35] for t in range(len(s)-1))
            peak+=max([sum(v in [28,35] for v in s[t:t+8]) for t in range(len(s)-7) if all(k==0 for k in kind[i][t:t+8])] or [0])
        out['P3']=32*adj+peak
    if flags&8:out['P4']=max([h['length'] for h in H] or [0])
    return out
def implant(q,case):
    S=[s[:] for s in q['S']];rng=np.random.default_rng(202610297710+case);kind=protected(S)
    # Repeated abstract words force strong bijective windows,independent of detector output.
    word=[0,1,2,3,0,4,5,1,6,7,8,2,9,10,3,11,12,4,13,14,5,15,0,6,16,1,7,17,2,8,18,3,9,19]
    def labword(n,perm):return [int(perm[word[t%len(word)]]) for t in range(n)]
    for attempt in range(512):
        T=[s[:] for s in S];a,b,c,d=[rng.permutation(83) for _ in range(4)]
        master=labword(34,a);T[6][67:101]=master;T[7][70:104]=[int(b[x]) for x in master]
        T[7][67:70]=[int(a[x]) for x in [20,21,22]];T[8][65:98]=[int(c[x]) for x in T[7][67:100]]
        B=labword(33,d);T[7][33:66]=B;T[8][32:65]=[int(b[x]) for x in B]
        D=labword(28,a);T[1][28:56]=D;T[2][33:61]=[int(d[x]) for x in D]
        # Reject only keys with equal adjacent protected positions;never source/detector outcomes.
        if any(kind[i][t] and kind[i][t+1] and s[t]==s[t+1] for i,s in enumerate(T) for t in range(len(s)-1)):continue
        break
    else:raise RuntimeError('protected no-double key cap')
    long=labword(60,rng.permutation(83));T[0][30:90]=long;T[4][60:120]=[int(b[x]) for x in long]
    # Three E/W pairs at the same offset+5,none changes protected blocks.
    for i,a,j,beg in [(0,60,1,65),(2,67,3,72),(4,75,5,80)]:T[j][beg:beg+28]=[int(c[x]) for x in T[i][a:a+28]]
    for i,a,beg in [(3,10,22),(4,20,32),(5,30,42)]:T[i][a:beg]=[28 if t%2==0 else 35 for t in range(beg-a)]
    # Boundary-only deterministic repair changes free positions outside copy interiors.
    fixed=[set(t for t,k in enumerate(row) if k) for row in kind]
    for i,a,j,beg,n in [(0,30,4,60,60),(0,60,1,65,28),(2,67,3,72,28),(4,75,5,80,28)]:fixed[i].update(range(a,a+n));fixed[j].update(range(beg,beg+n))
    for i,s in enumerate(T):
        for t in range(len(s)-1):
            if s[t]!=s[t+1]:continue
            u=t+1 if t+1 not in fixed[i] else t
            if u in fixed[i]:raise RuntimeError('planted fixed boundary double')
            used={s[u-1] if u else -1,s[u+1] if u+1<len(s) else -1};s[u]=next(v for v in range(83) if v not in used)
    assert all(s[t]!=s[t+1] for s in T for t in range(len(s)-1))
    assert all(s[:OPEN[i]+1]==S[i][:OPEN[i]+1] for i,s in enumerate(T))
    c0=[s[OPEN[i]+1] for i,s in enumerate(T)]
    return dict(case=case,S=T,c0=c0,flags=15,protected_key_attempts=attempt+1,book=q['book'])
def native_source():
    # Preserve transition/rejection/validation code byte-for-byte; replace collector only.
    old=(ROOT/'scripts/idea_marathon_6_null_20261029.cpp').read_text();main=old[old.index('int main(int argc,char**argv){'):]
    main=main.replace('if(argc>1&&string(argv[1])=="measure"){measure(S,cout);return 0;}', 'array<int,9>c0;for(int&x:c0)cin>>x;int flags;cin>>flags;\n if(argc>1&&string(argv[1])=="measure"){probe_measure(S,c0,flags,cout);return 0;}')
    main=main.replace('measure(T,cout,chain,draw,changed);','probe_measure(T,c0,flags,cout,chain%8,draw,changed);')
    prefix='''// Unchanged certified block kernel with a fixed four-probe collector.
#define main preserved_sampler_main
#include "idea_marathon_6_null_20261029.cpp"
#undef main
#include <iomanip>
#include <set>
void probe_measure(const vector<vector<int>>&S,const array<int,9>&c0,int flags,ostream&o,int chain=-1,int draw=-1,int changed=0){
 auto H=(flags&9)?detect_fast(S):vector<Hit>{};int open[9]={24,24,24,5,9,5,20,20,20};
 int blocks[5][5]={{6,67,7,70,34},{7,33,8,32,33},{7,67,8,65,33},{1,28,2,33,28},{6,67,8,68,30}};
 vector<vector<int>>kind(9);for(int i=0;i<9;i++){kind[i].resize(S[i].size());for(int t=0;t<=open[i];t++)kind[i][t]=1;}
 for(auto&b:blocks)for(int t=0;t<b[4];t++){if(!kind[b[0]][b[1]+t])kind[b[0]][b[1]+t]=2;if(!kind[b[2]][b[3]+t])kind[b[2]][b[3]+t]=2;}
 o<<setprecision(17)<<"{\\"chain\\":"<<chain<<",\\"draw\\":"<<draw<<",\\"changed_positions\\":"<<changed;
 if(flags&1){int paired=0,align=0,a=0,b=0;set<int>offset[4];bool support[9][83]={};for(int i=0;i<9;i++)for(int t=open[i];t<(int)S[i].size();t++)support[i][S[i][t]]=true;
  for(auto&h:H)if(h.i%2==0&&h.j==h.i+1){paired++;offset[h.i/2].insert(h.d);}
  for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)for(int d:offset[i])align+=offset[j].count(d);
  for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int x=0;x<83;x++)if(support[i][x]&&support[j][x]){if(i%2==0&&j==i+1)a++;else b++;}
  double stat=8*paired-((int)H.size()-paired)+align+a/4.-b/32.;o<<",\\"P1\\":"<<stat;
 }
 if(flags&2){int stat=0;for(int i=0;i<9;i++)stat+=c0[i]==S[i][open[i]+1];o<<",\\"P2\\":"<<stat;}
 if(flags&4){int adj=0,peak=0;for(int i=0;i<9;i++){int mx=0;auto target=[](int x){return x==28||x==35;};for(int t=0;t+1<(int)S[i].size();t++)adj+=!kind[i][t]&&!kind[i][t+1]&&target(S[i][t])&&target(S[i][t+1]);for(int t=0;t+8<=(int)S[i].size();t++){bool free=true;int count=0;for(int k=0;k<8;k++){free&=!kind[i][t+k];count+=target(S[i][t+k]);}if(free)mx=max(mx,count);}peak+=mx;}o<<",\\"P3\\":"<<32*adj+peak;}
 if(flags&8){int longest=0;for(auto&h:H)longest=max(longest,h.e-h.s);o<<",\\"P4\\":"<<longest;}
 o<<"}\\n";
}
'''
    prefix=old[:old.index('int main(int argc,char**argv){')]+prefix[prefix.index('#include <iomanip>'):]
    (ROOT/'scripts/marathon7_probes_20261029.cpp').write_text(prefix+main)
def prepare():
    verify();remaining(120);clock('C before synthetic preparation')
    native_source();r=subprocess.run(['clang++','-O3','-std=c++17','scripts/marathon7_probes_20261029.cpp','-o',str(GEN/'build/probes')],cwd=ROOT,env=env(),capture_output=True,text=True)
    (GEN/'logs/probe_build.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
    jobs=[dict(id='full',trial=t) for t in read('PROBES_PROTOCOL.json')['pilot_trials']]
    path=generate('probe_pilot_base',jobs,120);base=[json.loads(l) for l in path.read_text().splitlines()]
    packets=[implant(q,i) for i,q in enumerate(base)]
    (GEN/'probe_pilot.json').write_text(json.dumps(packets)+'\n')
    # Frozen JS detector supplies independent Python score audit before any Eye access.
    (GEN/'probe_detect_input.json').write_text(json.dumps([q['S'] for q in packets]))
    code="const fs=require('fs'),D=require('./scripts/isomorph_selection_matched_20261028.cjs');const x=JSON.parse(fs.readFileSync(process.argv[1]));console.log(JSON.stringify(x.map(S=>D.detect(S).canonical)));"
    hs=json.loads(subprocess.check_output(NODE+['-e',code,str(GEN/'probe_detect_input.json')],cwd=ROOT,env=env(),text=True));checks=[]
    for q,H in zip(packets,hs):
        a=scalar(q['S'],H,q['c0']);b=json.loads(subprocess.check_output([str(GEN/'build/probes'),'measure'],input=packet_text(q['S'],q['c0'],15),text=True,env=env()))
        assert all(abs(a[k]-b[k])<=1e-9 for k in a),(a,b)
        checks.append(dict(case=q['case'],messages=9,python=a,native={k:b[k] for k in a},agrees=True,protected_key_attempts=q['protected_key_attempts']))
    put('PROBE_NATIVE_VALIDATION.json',dict(status='PASS',messages=36,packets=4,rows=checks,kernel_pin=pin('scripts/idea_marathon_6_null_20261029.cpp'),collector_pin=pin('scripts/marathon7_probes_20261029.cpp')));clock('C synthetic preparation checkpoint')
def setup_input(q,case,chain):
    S=q['S'];kind=protected(S);tot=np.array([np.bincount(s,minlength=83) for s in S]);op=np.array([np.bincount([x for t,x in enumerate(s) if kind[i][t]==1],minlength=83) for i,s in enumerate(S)]);bc=np.array([np.bincount([x for t,x in enumerate(s) if kind[i][t]==2],minlength=83) for i,s in enumerate(S)])
    allowed=np.all(bc[:,:,None]<=(tot-op)[:,None,:],axis=0)
    for i,s in enumerate(S):
        for t in range(len(s)-1):
            if kind[i][t]==1 and kind[i][t+1]==2:allowed[s[t+1],s[t]]=False
            if kind[i][t]==2 and kind[i][t+1]==1:allowed[s[t],s[t+1]]=False
    assert allowed.diagonal().all();start=np.arange(83)
    if chain:
        cost=np.random.default_rng(202610297701+case*100+chain).random((83,83));cost[~allowed]=-1e9;a,b=linear_sum_assignment(cost,maximize=True);assert allowed[a,b].all();start=b
    return packet_text(S,q['c0'],q['flags'])+'\n'.join(' '.join(map(str,row.astype(int))) for row in allowed)+'\n'+' '.join(map(str,start))+'\n'
def null_job(q,case,chain,seconds):
    ip=GEN/f'probe_c{case}_h{chain}.txt';ip.write_text(setup_input(q,case,chain));out=GEN/f'probe_c{case}_h{chain}.jsonl';log=GEN/'logs'/f'probe_c{case}_h{chain}.log'
    with ip.open() as fi,out.open('x') as fo,log.open('w') as fe:
        r=subprocess.run([str(GEN/'build/probes'),str(case*8+chain),'4096',str(seconds)],stdin=fi,stdout=fo,stderr=fe,env=env(),timeout=seconds+3)
    n=sum(1 for _ in out.open());return dict(case=case,chain=chain,N=n,exit_code=r.returncode)
def load_case(case):
    rows=[]
    for chain in range(8):
        p=GEN/f'probe_c{case}_h{chain}.jsonl'
        if p.exists():rows += [json.loads(l) for l in p.read_text().splitlines()]
    return rows
def certify(rows,keys):
    if len(rows)!=32768:return dict(pass_all=False,N=len(rows),diagnostics={})
    out={}
    for k in keys+['changed_positions']:
        a=np.array([q[k] for q in rows]).reshape(8,4096);constant=bool(np.ptp(a)==0)
        d=dict(constant=True,passes=False) if constant else diagnostic(a)|dict(constant=False)
        if not constant:d['passes']=d['Rhat']<=1.01 and d['bulk_ESS']>=400
        out[k]=d
    return dict(N=len(rows),pass_all=all(q['passes'] for q in out.values()),diagnostics=out)
def power():
    verify();remaining(200);clock('C before four-packet joint power null')
    packets=json.loads((GEN/'probe_pilot.json').read_text());jobs=[]
    # Two bounded native workers; each subprocess is awaited,never other-process intervention.
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as pool:
        for case,q in enumerate(packets):
            for start in range(0,8,2):
                seconds=min(180,remaining(180)/2)
                futures=[pool.submit(null_job,q,case,c,seconds) for c in range(start,start+2)]
                for f in futures:
                    r=f.result();jobs.append(r);print(json.dumps(r),flush=True)
                    if r['N']!=4096 or r['exit_code']:raise RuntimeError('power null incomplete')
    cases=[load_case(i) for i in range(4)];certs=[certify(a,['P1','P2','P3','P4']) for a in cases];observed={k:sum(q['native'][k] for q in read('PROBE_NATIVE_VALIDATION.json')['rows']) for k in ['P1','P2','P3','P4']};results=[]
    for k in observed:
        a=np.array([[r[k] for r in q] for q in cases]).sum(axis=0);hits=int(sum(a>=observed[k]));pv=(1+hits)/32769;cert=all(q['diagnostics'][k]['passes'] and q['diagnostics']['changed_positions']['passes'] for q in certs)
        results.append(dict(id=k,synthetic_messages=36,packets=4,observed_sum=observed[k],null_exceedances=hits,raw_p=pv,power_pass=pv<.05 and cert,certified=cert))
    put('PROBE_POWER.json',dict(status='COMPLETE',rows=results,case_certification=certs,chains=jobs,smallest_raw_p=1/32769));clock('C power checkpoint');print(json.dumps(results,indent=2))
def references():
    verify();remaining(150);clock('C before P4 source reference plants')
    trials=read('PROBES_PROTOCOL.json')['probes'][3]['reference_trials'];jobs=[dict(id=k,trial=t) for t in trials for k in ['m8','full']]
    path=generate('probe_reference',jobs,min(300,remaining(120)));rows=[]
    for line in path.open():
        q=json.loads(line);L=[h['length'] for h in q['H']];rows.append(dict(id=q['id'],trial=q['trial'],book=q['book'],roundtrip=q['roundtrip'],P4=max(L or [0]),passages=len(L),length_histogram={str(v):L.count(v) for v in sorted(set(L))}))
    (GEN/'probe_reference_statistics.json').write_text(json.dumps(rows)+'\n');results=[]
    observed=next(q for q in read('PROBE_POWER.json')['rows'] if q['id']=='P4')['observed_sum']
    for k in ['m8','full']:
        a=[q['P4'] for q in rows if q['id']==k];assert len(a)==512
        bundles=np.array(a).reshape(128,4).sum(axis=1);hits=int(sum(bundles>=observed));p=(1+hits)/129
        results.append(dict(id=k,n=512,roundtrips=512,max_length_central95=interval(a),pilot_sum_exceedances=hits,pilot_bundles=128,pilot_raw_p=p,power_pass=p<.05))
    put('PROBE_REFERENCE.json',dict(status='COMPLETE',rows=results));power=read('PROBE_POWER.json')
    for q in power['rows']:
        if q['id']=='P4':q['block_power_pass']=q['power_pass'];q['source_power_pass']=all(r['power_pass'] for r in results);q['power_pass'] &= q['source_power_pass'];q['composite_pilot_p']=max([q['raw_p']]+[r['pilot_raw_p'] for r in results])
    put('PROBE_POWER_FINAL.json',power);clock('C source reference checkpoint');print(json.dumps(results,indent=2))
def eye():
    verify();remaining(180);clock('C before powered Eye probe evaluation')
    power=read('PROBE_POWER_FINAL.json');enabled=[q['id'] for q in power['rows'] if q['power_pass']];flags=sum(1<<int(k[1:])-1 for k in enabled)
    if not flags:
        put('PROBES.json',dict(status='ALL_UNDERPOWERED',eye_raw_reads=0,rows=[dict(id=q['id'],verdict='UNDERPOWERED',raw_p=None,corrected_p=None,reason='synthetic power/certification failed') for q in power['rows']]));clock('C no Eye read checkpoint');return
    # Sole raw Eye read; no hash,other feature,fit,decryption or target-selected setting.
    p=ROOT/'data/derived/messages.json';data=json.loads(p.read_text())['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];S=[data[n]['values'][1:] for n in names];c0=[data[n]['values'][0] for n in names] if flags&2 else [-1]*9
    del data
    q=dict(S=S,c0=c0,flags=flags);observed=json.loads(subprocess.check_output([str(GEN/'build/probes'),'measure'],input=packet_text(S,c0,flags),text=True,env=env()))
    assert set(observed)==set(enabled)|{'chain','draw','changed_positions'}
    (GEN/'probe_eye_packet.json').write_text(json.dumps(q)+'\n');put('EYE_PROBES_SEALED.json',dict(utc=now().isoformat(),raw_input='data/derived/messages.json',raw_reads=1,enabled=enabled,flags=flags,observed={k:observed[k] for k in enabled},no_other_feature_evaluated=True))
    if flags&8:
        # Descriptive length profile only;the primary statistic remains the frozen maximum.
        dest=GEN/'eye_probe_lengths.json';code="const fs=require('fs'),D=require('./scripts/isomorph_selection_matched_20261028.cjs');const S=JSON.parse(fs.readFileSync(process.argv[1])).S;console.log(JSON.stringify(D.detect(S).canonical.map(h=>h.length)));"
        L=json.loads(subprocess.check_output(NODE+['-e',code,str(GEN/'probe_eye_packet.json')],cwd=ROOT,env=env(),text=True));put('EYE_LENGTH_PROFILE.json',dict(n=len(L),lengths=sorted(L),histogram={str(v):L.count(v) for v in sorted(set(L))},minimum=min(L),median=float(np.median(L)),maximum=max(L),scope='descriptive frozen P4;no map/arrows saved,no extra p-values'))
    clock('C powered Eye statistics sealed checkpoint')
    from concurrent.futures import ThreadPoolExecutor
    jobs=[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for start in range(0,8,2):
            seconds=min(180,remaining(100)/2);futures=[pool.submit(null_job,q,4,c,seconds) for c in range(start,start+2)]
            for f in futures:
                r=f.result();jobs.append(r);print(json.dumps(r),flush=True)
                if r['N']!=4096 or r['exit_code']:raise RuntimeError('Eye null incomplete')
    rows=load_case(4);cert=certify(rows,enabled);results=[];reference=json.loads((GEN/'probe_reference_statistics.json').read_text())
    for pilot in power['rows']:
        k=pilot['id']
        if not pilot['power_pass']:
            results.append(dict(id=k,verdict='UNDERPOWERED',raw_p=None,corrected_p=None,eye_evaluated=False,reason='synthetic power/certification failed'));continue
        a=[r[k] for r in rows];hits=sum(v>=observed[k] for v in a);pv=(1+hits)/32769;detail=dict(block_p=pv,block_exceedances=hits)
        if k=='P4':
            for cell in ['m8','full']:
                vals=[r['P4'] for r in reference if r['id']==cell];h=sum(v>=observed[k] for v in vals);p=(1+h)/513;detail[cell+'_p']=p;detail[cell+'_exceedances']=h;pv=max(pv,p)
        pc=min(1.,4*pv);certified=cert['diagnostics'][k]['passes'] and cert['diagnostics']['changed_positions']['passes'];verdict='SIGNAL' if certified and pc<.05 else 'NO SIGNAL' if certified else 'UNDERPOWERED'
        results.append(dict(id=k,verdict=verdict,observed=observed[k],raw_p=pv,corrected_p=pc,certified=certified,eye_evaluated=True,**detail))
    put('PROBES.json',dict(status='COMPLETE',eye_raw_reads=1,rows=results,null_certification=cert,chains=jobs,smallest_attainable_block_raw_p=1/32769,smallest_attainable_block_corrected_p=4/32769,known_target_and_prior_exposure=True));clock('C final checkpoint');print(json.dumps(results,indent=2))
if __name__=='__main__':globals()[sys.argv[1]]()
