"""PDSHAPE1308: supplied-key puzzle plants and a mandatory shape power pilot.

One worker. Predecessor generated inputs are read only. No Eye key search.
"""
from ps1308_common import *
import argparse, csv, types
import numpy as np

OLD = ROOT/'results/pdties_1306_20261111'
OG = ROOT/'generated/pt1306'
BIN_NAMES=['nonredundant','run1','run2','run3-4','run5+','distance1-4','distance5-15','distance16-31','distance32+','position0-31','position32-63','position64+','unanchored','anchored','all','already_same_class']
defs(ROOT/'scripts/pt1306_run.py', {'measure','replay_sample'}, globals())
defs(ROOT/'scripts/pq1274_replay.py', {'PortableRandom'}, globals())

def corpora():
    out=collections.defaultdict(list)
    for b in read(OLD/'SOURCES.json')['books']:
        path=ROOT/b['body']['path'];assert pin(path)==b['body']
        s=unicodedata.normalize('NFKD',path.read_text().lower())
        s=re.sub('[^a-z]+',' ',''.join(c for c in s if not unicodedata.combining(c))).strip()
        out[b['language']].append([26 if c==' ' else ord(c)-97 for c in s])
    return out

def counts(cells):
    a=np.zeros(16,dtype=np.int64);j=np.zeros((4,4),dtype=np.int64)
    for v in cells:
        bs=[14,15] if v['already_tied'] else [14,0,1+v['run_bin'],5+v['distance_bin'],9+v['position_bin'],12+int(v['anchored_endpoint'])]
        for b in bs:a[b]+=1
        if not v['already_tied']:j[v['distance_bin'],v['run_bin']]+=1
    return a,j

def duplicate_check():
    files=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/COLDECAY_20261108.md',ROOT/'notes/PDTIES_20261111.md']+sorted((ROOT/'notes').glob('*POSTDIV*'))
    pattern=re.compile(r'joint.{0,80}(?:distance|post.div|run.bin)|(?:post.div|distance.by.run).{0,80}joint|block.field|blank field|field.then.resume',re.I)
    rows=[]
    for f in files:
        s=f.read_text();hits=[]
        for m in pattern.finditer(s):hits.append(s[max(0,m.start()-80):m.end()+130].replace('\n',' ')[:320])
        rows.append(dict(file=pin(f),matches=hits))
    dump('DUPLICATE_CHECK',dict(exact_prior_test_found=False,review='1272 primary H16; 1274 scalar/DECAY descriptive; 1306 marginal profiles; COLDECAY simultaneous marginal bands explicitly not a calibrated joint p. No block-field source under this reset deck in the searched index.',files=rows))

def stage0():
    clock('stage0_before');duplicate_check()
    pins=read(OLD/'PINS.json')+read(OLD/'CODE_FREEZE.json')['pins']
    for p in pins:assert pin(ROOT/p['path'])==p,('PREDECESSOR_PIN',p['path'])
    ct=eye();cells=measure(ct);a,j=counts(cells)
    old=read(ROOT/'results/postdivtext_1274_20261110/TIES.json')['cells']
    assert [{k:v[k] for k in ('i','j','position','glyph','L','distance')} for v in cells]==[{k:v[k] for k in ('i','j','position','glyph','L','distance')} for v in old]
    with (OLD/'PROFILE.csv').open() as f:
        rows=list(csv.DictReader(f))
    for v in rows:assert int(v['eye'])==a[BIN_NAMES.index(v['bin'])]
    assert a.tolist()==[81,72,0,9,0,3,18,26,34,34,26,21,24,57,98,17]
    dump('EYE_REPLAY',dict(all_profile_rows=len(rows),all_bins=dict(zip(BIN_NAMES,map(int,a))),joint_distance_by_run=j.tolist(),cells=98,nonredundant=81,same_class_excluded=17,primary=primary(ct),H16=sum(v['distance']<16 for v in cells)))
    c=corpora()
    for lang in ('en','fi'):(G/f'corpus_{lang}.txt').write_bytes((OG/f'corpus_{lang}.txt').read_bytes())
    (G/'geometry.txt').write_bytes((OG/'geometry.txt').read_bytes())
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/pt1306_native.cpp'),'-o',str(G/'predecessor_native')],check=True,timeout=60)
    checks=[]
    for law in LAWS:
        for k in range(3):checks.append(replay_sample(OG/f'stage0_{law}_en_T4_0_sample{k}.json',c['en'][k%2],'T4'))
    rebuilt=[]
    for law,lang,model in [('L1249','en','P'),('W8','fi','T4')]:
        pre=G/f'rebuild_{law}_{lang}_{model}';oldpre=OG/f'main_{law}_{lang}_{model}_0'
        subprocess.run([str(G/'predecessor_native'),str(G/f'corpus_{lang}.txt'),str(pre),str(LAWS.index(law)),str(int(lang=='fi')),str(0 if model=='P' else int(model[1:])), '2','2','0',str(G/'geometry.txt'),'1'],check=True,timeout=60)
        assert Path(str(pre)+'.bin').read_bytes()==Path(str(oldpre)+'.bin').read_bytes()[:2*16*2*2]
        for k in range(2):
            p=Path(str(pre)+f'_sample{k}.json');o=Path(str(oldpre)+f'_sample{k}.json')
            assert p.read_bytes()==o.read_bytes();checks.append(replay_sample(p,c[lang][k%2],model))
        rebuilt.append(dict(law=law,language=lang,source=model,packets=2,bit_exact_ciphertext_plaintext_key_and_binary=True))
    dump('INPUT_PINS',pins+[pin(OLD/'PROFILE.csv'),pin(OLD/'CALIBRATION.json'),pin(OLD/'SOURCES.json'),pin(OG/'geometry.txt'),pin(ROOT/'data/derived/messages.json')])
    dump('STAGE0',dict(passed=True,known_key_physical_and_roundtrip_packets=len(checks),characters=len(checks)*1027,predecessor_arms_bit_exact=rebuilt,samples=checks))
    clock('stage0_checkpoint',passed=True,packets=len(checks))

def arms():
    old=read(OLD/'CALIBRATION.json')['models']
    out=[dict(law=v['law'],language=v['language'],source=v['source'],model=0 if v['source']=='P' else int(v['source'][1:]),family='P' if v['source']=='P' else 'T') for v in old]
    for law in LAWS:
        for lang in ('en','fi'):
            for shifted in (False,True):
                for fi,f in enumerate(['fixed2','fixed4','fixed8','geom4','geom8']):
                    for ei,e in enumerate([0,.125,.25]):
                        model=(200 if shifted else 100)+fi*3+ei
                        out.append(dict(law=law,language=lang,source=f'{"S" if shifted else "B"}_{f}_e{ei}',model=model,family='S' if shifted else 'B',field=f,e=e))
    for i,v in enumerate(out):v['index']=i
    return out

def build():
    s=(ROOT/'scripts/pt1306_native.cpp').read_text()
    cut=s.index('Text packet_source(')
    block=r'''
Text block_source(const vector<int>&corp,uint64_t seed,int model){
 RNG r{seed};Text p;auto fresh=[&](){array<int,M>row;int k=r.below(corp.size()-M);copy_n(corp.begin()+k,M,row.begin());return row;};auto first=fresh();for(auto&v:p)v=first;
 bool shift=model>=200;int code=model-(shift?200:100),fi=code/3,ei=code%3;
 for(const auto&node:nodes){auto parent=p[node.ch[0][0]];bool used[A]={};
  for(size_t ci=0;ci<node.ch.size();++ci){auto row=parent;
   if(ci){int f=fi<3?(2<<fi):1;if(fi>=3){int mean=fi==3?4:8;while(f<32&&r.below(mean)!=0)++f;}int delta=shift?1+r.below(3):0;auto field=fresh();auto suffix=fresh();int begin=node.d+f+delta,end=min(M,begin+48);
    for(int t=node.d;t<min(M,begin);++t){int a=field[t];if(a==parent[t]){a=r.below(A-1);a+=a>=parent[t];}row[t]=a;}
    for(int t=begin;t<end;++t){row[t]=parent[t-delta];if(r.below(8)<uint64_t(ei)){int a=r.below(A-1);row[t]=a+(a>=row[t]);}}
    for(int t=end;t<M;++t)row[t]=suffix[t];
   }
   if(used[row[node.d]]){vector<int>avail;for(int a=0;a<A;++a)if(!used[a])avail.push_back(a);row[node.d]=avail[r.below(avail.size())];}used[row[node.d]]=true;for(int b:node.ch[ci])p[b]=row;
  }
 }
 return p;
}
'''
    s=s[:cut]+block+s[cut:]
    s=s.replace('auto p=source(corp,seed,model);auto original=p;', 'auto p=model<100?source(corp,seed,model):block_source(corp,seed,model);auto original=p;')
    s=s.replace('1306000000000ULL','1308000000000ULL')
    # Keep predecessor marginals and add the actual 16-cell joint table per packet.
    s=s.replace('int main(int argc',r'''
array<uint16_t,16> joint(const Text&c){array<uint16_t,16>o{};for(auto v:pairs){int end=min(lens[v.i],lens[v.j]);for(int t=v.l;t<end;){if(c[v.i][t]!=c[v.j][t]){++t;continue;}int last=t+1;while(last<end&&c[v.i][last]==c[v.j][last])++last;for(int u=t;u<last;++u)if(cls[v.i][u]!=cls[v.j][u])o[4*distbin(u-v.l)+runbin(last-t)]++;t=last;}}return o;}
int main(int argc''')
    s=s.replace('ofstream binary(prefix+".bin",ios::binary);','ofstream binary(prefix+".bin",ios::binary),jb(prefix+".joint",ios::binary);')
    s=s.replace('binary.write(reinterpret_cast<const char*>(row.data()),sizeof(row));','binary.write(reinterpret_cast<const char*>(row.data()),sizeof(row));auto jj=joint(c);jb.write(reinterpret_cast<const char*>(jj.data()),sizeof(jj));')
    s=s.replace('// PDTIES1306:', '// PDSHAPE1308:')
    (ROOT/'scripts/ps1308_native.cpp').write_text(s)
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ps1308_native.cpp'),'-o',str(G/'native')],check=True,timeout=60)

def freeze():
    clock('stage1_before');assert read(R/'STAGE0.json')['passed'];build()
    aa=arms();m=len(aa);n=8192;assert 1/(n+1)<.05/m
    dump('PROTOCOL',dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),arms=aa,arm_count=m,train=512,calibration=n,pilot=10,main=n,alpha=.05,holm_family=m,reachable_p_floor=1/(n+1),first_holm_threshold=.05/m,
        statistic='16 distance x run CELL counts, excluding the fixed 17 selected-class cells. Ridge Mahalanobis with training mean and covariance: C=0.9 samplecov+0.1 diag(max(diag(samplecov),1)); inverse positive definite. One upper-tail score, plus-one ties included against independent arm calibration packets. Training512, calibration8192, pilot10, fresh main8192 have disjoint seed phases. No chi-square approximation.',
        source='Unchanged1306 prose, opening tree, full-copy lexicographic projection, two repaired source edits. B children after child0 differ at every pre-projection field letter from inherited parent; resume inherited parent at same alignment for48 letters with e substitutions, then independent prose. Child0 retains parent; nested forks operate on inherited parent. Full-copy projection can overwrite nominal fields/resumes: this is a projected source family, not guaranteed unedited natural text. Fork letters forced distinct. S has uniform1..3 inserted different-parent letters immediately before resume and copies parent at offset-delta for48 letters. Geometric fields have support1..32, mean parameter4/8 with upper censoring at32. Noise draws even at e0 preserve exact sampler replay.',
        power_rule='For each fresh B packet, compute Holm across all354 reference arms. Reject composite P and composite T at the same law/language only if every respective reference is rejected. Require>=8/10 for every B arm/language among L1249,W4,W8,W16; C0nd and S are reported controls. For each P packet, reject best B (=maximum p over B at same law/language), also>=8/10 in every narrow law/language. Width: choose B f/e using maximum symmetric mean cross-law Mahalanobis separation in training ONLY, then require>=8/10 in both directions L1249/W16 in each language. If source power fails, mandatory NO_VERDICT stop before new Eye joint p, main or handoff. Width failure also precludes width verdict.',
        width_selection='For each language and f/e, sum mean L plants scored by W fitted metric and mean W plants scored by L metric. Select largest; lexicographic arm order breaks ties. Selection is synthetic only and independent of ten heldout pilot plants.',
        comparisons='Published Eye profile already exposed in task and Stage0; statistic/model grid not held-out discovery. No new Eye score comparison until pilot passes. Holm performed separately for each tested packet across354 possible arm hypotheses.',
        handoff='Only verdictA permits changed-source1306 marginal precision, closure/random-cell controls and conditional skeleton. No Eye key fit, named letters or recovery run.',
        code_pins=[pin(ROOT/'scripts/ps1308.py'),pin(ROOT/'scripts/ps1308_common.py'),pin(ROOT/'scripts/ps1308_native.cpp')]))
    clock('stage1_checkpoint',arms=m,reference_per_arm=n,p_floor=1/(n+1))

def block_source(corpus,seed,model):
    rng=PortableRandom(seed);m=max(L);fields=[]
    def fresh():
        k=rng.randrange(len(corpus)-m);return corpus[k:k+m]
    rows=[fresh()]*9;shift=model>=200;code=model-(200 if shift else 100);fi,ei=divmod(code,3)
    for depth,children in NODES:
        parent=rows[children[0][0]][:];used=set()
        for ci,child in enumerate(children):
            row=parent[:]
            if ci:
                f=(2<<fi) if fi<3 else 1
                if fi>=3:
                    mean=4 if fi==3 else 8
                    while f<32 and rng.randrange(mean)!=0:f+=1
                delta=1+rng.randrange(3) if shift else 0
                field=fresh();suffix=fresh();begin=depth+f+delta;end=min(m,begin+48)
                for t in range(depth,min(m,begin)):
                    a=field[t]
                    if a==parent[t]:a=rng.randrange(A-1);a+=a>=parent[t]
                    row[t]=a
                for t in range(begin,end):
                    row[t]=parent[t-delta]
                    if rng.randrange(8)<ei:
                        a=rng.randrange(A-1);row[t]=a+(a>=row[t])
                for t in range(end,m):row[t]=suffix[t]
                fields.append(dict(depth=depth,child=list(child),f=f,delta=delta,resume=[begin,end]))
            if row[depth] in used:row[depth]=rng.choice([a for a in range(A) if a not in used])
            used.add(row[depth])
            for b in child:rows[b]=row
    original=[row[:n] for row,n in zip(rows,L)];p=[row[:] for row in original]
    br=geometry()['S3'];edges=list(br['fixed_background'])
    for w in br['windows']:edges.extend([[[w['i'],w['s']+k],[w['j'],w['t']+k]] for k in range(w['n'])])
    for group in partition(L,edges):
        b,t=group[0];value=original[b][t]
        for b,t in group:p[b][t]=value
    r=PortableRandom(seed+3*10**12)
    for b,t in br['edit_cells']:
        a=r.randrange(A-1);p[b][t]=a+(a>=p[b][t])
    assert all(p[a[0]][a[1]]==p[b[0]][b[1]] for a,b in br['fixed_background']+br['retained_copy_equalities'])
    return p,dict(fields=fields,projection_changed_cells=sum(a!=b for x,y in zip(original,p) for a,b in zip(x,y)))

def verify_sample(file,corpus,arm):
    s=read(file)
    if arm['model']<100:return replay_sample(file,corpus,arm['source'])
    p,audit=block_source(corpus,s['source_seed'],arm['model']);assert p==s['plaintext'],'BLOCK_SOURCE_REPLAY'
    ns=dict(globals());ns['random']=types.SimpleNamespace(Random=PortableRandom)
    exec(compile((ROOT/'scripts/eg1279_priors.py').read_text(),'pinned-priors','exec'),ns)
    d,u,_=ns['key'](arm['law'],s['key_seed']);assert d==s['deck'] and [list(v) for v in u]==s['moves'],'BLOCK_KEY_REPLAY'
    assert physical(p,d,u)==s['ciphertext'];assert persistent_decode(s['ciphertext'],d,u)==p
    return dict(file=pin(file),source_exact=True,key_exact=True,roundtrip=True,physical_reencryption=True,**audit)

def batch(phase,arm,n):
    pre=G/f'{phase}_{arm["index"]}';beg=time.monotonic()
    args=[str(G/'native'),str(G/f'corpus_{arm["language"]}.txt'),str(pre),str(LAWS.index(arm['law'])),str(int(arm['language']=='fi')),str(arm['model']),str(dict(train=10,cal=20,pilot=30,main=40)[phase]),str(n),'0',str(G/'geometry.txt'),'0']
    p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ.copy())
    try:out,err=p.communicate(timeout=min(300,max(1,8500-(dt.datetime.now(dt.timezone.utc)-START).total_seconds())))
    except subprocess.TimeoutExpired:
        p.terminate()
        try:p.communicate(timeout=2)
        except subprocess.TimeoutExpired:p.kill();p.communicate()
        raise
    assert p.returncode==0,(args,err.decode())
    a=np.fromfile(str(pre)+'.bin',dtype='<u2').reshape(-1,16,2);j=np.fromfile(str(pre)+'.joint',dtype='<u2').reshape(-1,4,4)
    assert len(a)==len(j)==n;assert np.array_equal(j.sum(axis=2),a[:,5:9,0]);assert np.array_equal(j.sum(axis=1),a[:,1:5,0]);assert np.array_equal(j.sum(axis=(1,2)),a[:,0,0])
    agg=read(str(pre)+'_aggregate.json')
    for b in range(16):
        x=a[:,b,0].astype(np.int64);y=a[:,b,1].astype(np.int64)
        assert [int(x.sum()),int(y.sum()),int(x@x),int(y@y),int(x@y),int((x>0).sum())]==agg['bins'][b]
    return j.reshape(n,16).astype(float),time.monotonic()-beg

def fit(x):
    mu=x.mean(0);c=np.cov(x,rowvar=False);c=.9*c+.1*np.diag(np.maximum(np.diag(c),1));return mu,np.linalg.inv(c)
def score(x,mu,iv):
    z=np.asarray(x)-mu;return np.einsum('...i,ij,...j->...',z,iv,z)
def holm(p):
    p=np.asarray(p);order=np.argsort(p,kind='stable');v=np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p))));out=np.empty(len(p));out[order]=np.minimum(1,v);return out

def references():
    clock('stage2_reference_before');plan=read(R/'PROTOCOL.json');aa=plan['arms'];fits=[];c=corpora();checks=[];timings=[]
    for a in aa:
        clock('reference_arm_before',arm=a['index'],law=a['law'],source=a['source'],language=a['language'])
        train,ts=batch('train',a,plan['train']);mu,iv=fit(train);cal,cs=batch('cal',a,plan['calibration']);cscores=np.sort(score(cal,mu,iv))
        for phase in ('train','cal'):
            # One sample per arm/phase, alternate both books; independent source/key/physical replay.
            k=int(phase=='cal');file=G/f'{phase}_{a["index"]}_sample{k}.json';checks.append(verify_sample(file,c[a['language']][k%2],a))
            sample=read(file);m,j=counts(measure(sample['ciphertext'],sample['plaintext']))
            old=np.fromfile(G/f'{phase}_{a["index"]}.joint',dtype='<u2').reshape(-1,4,4)
            assert np.array_equal(j,old[k]),'JOINT_REPLAY'
        fits.append((mu,iv,cscores));timings.append(dict(index=a['index'],train_seconds=ts,calibration_seconds=cs))
        np.savez(G/f'fit_{a["index"]}.npz',mu=mu,iv=iv,cal=cscores)
        dump('REFERENCE_PROGRESS',dict(completed=len(fits),arms=len(aa),plants=len(fits)*(plan['train']+plan['calibration'])))
        clock('reference_arm_checkpoint',arm=a['index'],seconds=ts+cs)
    np.savez(G/'fits.npz',mu=np.array([v[0] for v in fits]),iv=np.array([v[1] for v in fits]),cal=np.array([v[2] for v in fits]))
    dump('REFERENCES',dict(arms=len(aa),training_plants=len(aa)*plan['train'],calibration_plants=len(aa)*plan['calibration'],independent_source_key_physical_replays=len(checks),checks=checks,timings=timings))
    clock('stage2_reference_checkpoint',arms=len(aa))

def pvalues(x,fits):
    return np.array([(1+len(cal)-np.searchsorted(cal,score(x,mu,iv),side='left'))/(len(cal)+1) for mu,iv,cal in fits]).T

def pilot():
    clock('stage2_pilot_before');plan=read(R/'PROTOCOL.json');aa=plan['arms'];f=np.load(G/'fits.npz');fits=list(zip(f['mu'],f['iv'],f['cal']));allp={};rows=[];c=corpora();checks=[]
    for a in aa:
        x,sec=batch('pilot',a,plan['pilot']);pv=pvalues(x,fits);adj=np.array([holm(v) for v in pv]);allp[a['index']]=(pv,adj)
        selected=lambda family:[b['index'] for b in aa if b['law']==a['law'] and b['language']==a['language'] and b['family']==family]
        composite={fam:int(np.sum(np.all(adj[:,selected(fam)]<plan['alpha'],axis=1))) for fam in ('P','T','B','S')}
        own=int(np.sum(adj[:,a['index']]<plan['alpha']))
        rows.append(dict(**a,composite_rejections_of10=composite,own_rejections_of10=own))
        k=a['index']%2;file=G/f'pilot_{a["index"]}_sample{k}.json';checks.append(verify_sample(file,c[a['language']][k],a))
        np.savez(G/f'pilot_p_{a["index"]}.npz',raw=pv,holm=adj)
        if a['index']%10==0:clock('pilot_checkpoint',arms=a['index']+1,total=len(aa))
    # The frozen selection rule uses training plants only, independent of pilot outcomes.
    widths=[]
    for lang in ('en','fi'):
        candidates=[]
        for a in aa:
            if a['law']!='L1249' or a['language']!=lang or a['family']!='B':continue
            b=next(b for b in aa if b['law']=='W16' and b['language']==lang and b['model']==a['model'])
            x=np.fromfile(G/f'train_{a["index"]}.joint',dtype='<u2').reshape(-1,16);y=np.fromfile(G/f'train_{b["index"]}.joint',dtype='<u2').reshape(-1,16)
            separation=float(score(x,*fits[b['index']][:2]).mean()+score(y,*fits[a['index']][:2]).mean())
            candidates.append((separation,-a['index'],a,b))
        sep,_,a,b=max(candidates,key=lambda v:v[:2]);forward=int(np.sum(allp[a['index']][1][:,b['index']]<plan['alpha']));reverse=int(np.sum(allp[b['index']][1][:,a['index']]<plan['alpha']))
        widths.append(dict(language=lang,field=a['field'],e=a['e'],training_separation=sep,L_under_W16_rejected=forward,W16_under_L_rejected=reverse,passed=min(forward,reverse)>=8,all_training_candidates=[dict(field=v[2]['field'],e=v[2]['e'],separation=v[0]) for v in candidates]))
    narrow=[r for r in rows if r['law']!='C0nd']
    br=[r for r in narrow if r['family']=='B'];pr=[r for r in narrow if r['family']=='P']
    sourcepass=all(min(r['composite_rejections_of10']['P'],r['composite_rejections_of10']['T'])>=8 for r in br) and all(r['composite_rejections_of10']['B']>=8 for r in pr)
    # Full per-reference counts preserve individual arm failures as well as union tests.
    cross=np.array([np.sum(allp[a['index']][1]<plan['alpha'],axis=0) for a in aa]);np.save(G/'pilot_cross_rejections.npy',cross)
    with (R/'PILOT_CROSS.csv').open('w') as o:
        w=csv.writer(o);w.writerow(['planted_arm']+[v['index'] for v in aa]);w.writerows([[i]+list(map(int,row)) for i,row in enumerate(cross)])
    dump('PILOT',dict(source_passed=sourcepass,width_passed=all(v['passed'] for v in widths),passed=sourcepass and all(v['passed'] for v in widths),pilot_plants=len(aa)*10,minimum_required=8,rows=rows,width=widths,source_B_under_P_range=[min(r['composite_rejections_of10']['P'] for r in br),max(r['composite_rejections_of10']['P'] for r in br)],source_B_under_T_range=[min(r['composite_rejections_of10']['T'] for r in br),max(r['composite_rejections_of10']['T'] for r in br)],source_P_under_B=[dict(law=r['law'],language=r['language'],rejected=r['composite_rejections_of10']['B']) for r in pr],own_model_false_rejections=sum(r['own_rejections_of10'] for r in rows),main_plants=0,eye_joint_p=None,verdict='NO_VERDICT' if not sourcepass else 'WIDTH_UNPOWERED' if not all(v['passed'] for v in widths) else 'PILOT_PASS',checks=checks))
    clock('stage2_checkpoint',source_passed=sourcepass,width_passed=all(v['passed'] for v in widths),plants=len(aa)*10)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['stage0','freeze','references','pilot']);args=p.parse_args();globals()[args.stage]()
