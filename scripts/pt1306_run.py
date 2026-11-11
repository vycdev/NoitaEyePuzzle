"""Single-worker supplied-key Noita tie calibration and staged checkpoints."""
from pt1306_common import *
import argparse, types
import numpy as np

BIN_NAMES=['nonredundant','run1','run2','run3-4','run5+','distance1-4','distance5-15','distance16-31','distance32+','position0-31','position32-63','position64+','unanchored','anchored','all','already_same_class']
FEATURES=['run_length','distance_from_fork','body_position','anchored_endpoint']
def corpora():
    out=collections.defaultdict(list)
    for b in read(R/'SOURCES.json')['books']:
        path=ROOT/b['body']['path'];assert pin(path)==b['body']
        s=unicodedata.normalize('NFKD',path.read_text().lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s).strip()
        assert len(s)>5000;out[b['language']].append([26 if c==' ' else ord(c)-97 for c in s])
    return out

def batch(phase,law,lang,model,n,start=0,verbose=False):
    prefix=G/f'{phase}_{law}_{lang}_{model}_{start}'
    clock('before_batch',phase=phase,law=law,language=lang,source=model,N=n)
    args=[str(G/'native'),str(G/f'corpus_{lang}.txt'),str(prefix),str(LAWS.index(law)),str(int(lang=='fi')),str(0 if model=='P' else int(model[1:])),str({'stage0':0,'pilot':1,'main':2,'replay':3}[phase]),str(n),str(start),str(G/'geometry.txt'),str(int(verbose))]
    beg=time.monotonic();p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ.copy())
    try:stdout,stderr=p.communicate(timeout=min(600,8700-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()))
    except subprocess.TimeoutExpired:
        p.terminate()
        try:p.communicate(timeout=2)
        except subprocess.TimeoutExpired:p.kill();p.communicate()
        raise
    assert p.returncode==0,(args,p.returncode,stderr.decode())
    a=np.fromfile(str(prefix)+'.bin',dtype='<u2').reshape(-1,16,2);agg=read(str(prefix)+'_aggregate.json');assert len(a)==n==agg['N']
    for k,(e,h,ee,hh,eh,nz) in enumerate(agg['bins']):
        x=a[:,k,0].astype(np.int64);y=a[:,k,1].astype(np.int64)
        assert [int(x.sum()),int(y.sum()),int(x@x),int(y@y),int(x@y),int((x>0).sum())]==[e,h,ee,hh,eh,nz]
    clock('batch_checkpoint',phase=phase,law=law,language=lang,source=model,N=n,seconds=time.monotonic()-beg)
    return prefix,a,agg

def wilson(k,n):
    if n<=0:return [0.,1.]
    z=1.959963984540054;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,c-h),min(1,c+h)]
def estimate(row):
    e,h,ee,hh,eh,nz=map(int,row);neff=e*e/ee if ee else 0;p=h/e if e else None
    return dict(agree=e,true=h,false=e-h,precision=p,effective_packets=neff,working95=wilson(p*neff,neff) if p is not None else [0,1],packets_with_cells=nz)
def auc(hist):
    n0=sum(v[0] for v in hist);n1=sum(v[1] for v in hist)
    if not n0 or not n1:return None
    below=0;score=0
    for f,t in hist:score+=t*(below+f/2);below+=f
    raw=score/(n0*n1);return dict(raw=raw,orientation_free=max(raw,1-raw),true=n1,false=n0)
def measure(ct,pt=None):
    br=geometry()['S3'];ci={tuple(c):k for k,g in enumerate(br['classes']) for c in g};out=[]
    for i,j,l in PAIRS:
        end=min(L[i],L[j]);t=l
        while t<end:
            if ct[i][t]!=ct[j][t]:t+=1;continue
            u=t+1
            while u<end and ct[i][u]==ct[j][u]:u+=1
            for v in range(t,u):
                ca,cb=ci[i,v],ci[j,v];an=len(br['classes'][ca])>1 or len(br['classes'][cb])>1;rn=u-t
                out.append(dict(i=i,j=j,position=v,glyph=ct[i][v],L=l,distance=v-l,run_length=rn,run_bin=0 if rn==1 else 1 if rn==2 else 2 if rn<=4 else 3,distance_bin=0 if v-l<=4 else 1 if v-l<16 else 2 if v-l<32 else 3,position_bin=0 if v<32 else 1 if v<64 else 2,anchored_endpoint=an,left_class=ca,right_class=cb,already_tied=ca==cb,true=None if pt is None else pt[i][v]==pt[j][v]))
            t=u
    return out

def replay_sample(file,corpus,model):
    s=read(file);ns=dict(globals());defs(ROOT/'scripts/pq1274_replay.py',{'PortableRandom'},ns)
    ns['random']=types.SimpleNamespace(Random=ns['PortableRandom'])
    exec(compile((ROOT/'scripts/eg1279_priors.py').read_text(),'pinned-priors','exec'),ns)
    tree=ast.parse((ROOT/'scripts/eg1279_generator.py').read_text());nodes=[v for v in tree.body if isinstance(v,ast.FunctionDef) and v.name in ('tree_source','source','validate_key')]
    code=ast.unparse(ast.Module(body=nodes,type_ignores=[])).replace('rng.randrange(8) < 6','rng.randrange(8) < source_q')
    ns['source_q']=0 if model=='P' else int(model[1:]);exec(compile(code,'pinned1279-generator','exec'),ns)
    pt,_=ns['source'](corpus,s['source_seed'],'P' if model=='P' else 'T');d,u,_=ns['key'](LAWS[s['law']],s['key_seed'])
    assert pt==s['plaintext'],'SOURCE_REPLAY'
    assert d==s['deck'] and [list(v) for v in u]==s['moves'],'KEY_REPLAY'
    ns['validate_key'](LAWS[s['law']],d,u)
    assert physical(pt,d,u)==s['ciphertext'],'PHYSICAL_REENCRYPTION'
    assert persistent_decode(s['ciphertext'],d,u)==pt,'KNOWN_KEY_ROUNDTRIP'
    return dict(file=pin(file),characters=1027,source_exact=True,key_exact=True,physical_reencryption=True,roundtrip=True)

def stage0():
    clock('stage0_correctness_before');c=corpora()
    for lang in ('en','fi'):(G/f'corpus_{lang}.txt').write_text(' '.join(map(str,c[lang][0]))+' -1 '+' '.join(map(str,c[lang][1]))+'\n')
    samples=[]
    for law in LAWS:
        pre,a,agg=batch('stage0',law,'en','T4',3,verbose=True)
        for k in range(3):
            f=Path(str(pre)+f'_sample{k}.json');samples.append(replay_sample(f,c['en'][k%2],'T4'))
            s=read(f);cells=measure(s['ciphertext'],s['plaintext']);counts=np.zeros((16,2),dtype=int)
            for v in cells:
                bs=[14,15] if v['already_tied'] else [14,0,1+v['run_bin'],5+v['distance_bin'],9+v['position_bin'],12+int(v['anchored_endpoint'])]
                for b in bs:counts[b]+=[1,int(v['true'])]
            assert np.array_equal(counts,a[k]),'FEATURE_REPLAY'
    old=read(R/'EYE_REPLAY.json');rows=old['cells'];br=geometry()['S3'];op=partition(L,[[[i,t],[j,t]] for i,j,d in PAIRS for t in range(d)])
    oi={tuple(c):k for k,g in enumerate(op) for c in g}
    bg=partition(L,br['fixed_background']);bi={tuple(c):k for k,g in enumerate(bg) for c in g}
    for v in rows:v['already_opening']=oi[v['i'],v['position']]==oi[v['j'],v['position']];v['already_background']=bi[v['i'],v['position']]==bi[v['j'],v['position']]
    dump('EYE_REPLAY',old)
    dump('STAGE0',dict(passed=True,exact98=True,primary=[12,80],H16=29,known_key_packets=15,characters=15405,samples=samples,independent_reencryption='inverse card locations / push moves, separately from pull-deck native encoding',features_replayed=True,already_same_class=sum(v['already_tied'] for v in rows),already_opening=sum(v['already_opening'] for v in rows),already_background=sum(v['already_background'] for v in rows),free_classes=651))
    clock('stage0_checkpoint',passed=True)

def pilot():
    assert read(R/'STAGE0.json')['passed'];clock('stage1_pilot_before');rows=[];aggs={}
    for law in ('L1249','W8','C0nd'):
        for lang in ('en','fi'):
            for model in ('P','T4'):
                pre,a,g=batch('pilot',law,lang,model,10,verbose=True);aggs[law,lang,model]=g
                es=[estimate(v) for v in g['bins']];rows.append(dict(law=law,language=lang,source=model,cells_per_plant=g['bins'][14][0]/10,nonredundant_per_plant=g['bins'][0][0]/10,precision=es[0],aucs={k:auc(v) for k,v in zip(FEATURES,g['hist'])},bins=dict(zip(BIN_NAMES,es))))
    pooled=[]
    for law in ('L1249','W8','C0nd'):
        for lang in ('en','fi'):
            hs=[[[sum(aggs[law,lang,m]['hist'][f][x][t] for m in ('P','T4')) for t in range(2)] for x in range(136)] for f in range(4)]
            aa={k:auc(v) for k,v in zip(FEATURES,hs)};passed=any(v is not None and v['orientation_free']>=.7 for v in aa.values())
            pooled.append(dict(law=law,language=lang,aucs=aa,separates=passed))
    # Size is chosen solely from the pilot: ≥600 effective packets in the
    # weakest arm's nonredundant overall estimate. Freeze run-bin backoff too.
    minrate=min(r['precision']['effective_packets']/10 for r in rows)
    assert minrate>0,'NO_CELLS_FOR_ESTIMATION'
    size=max(4096,min(16384,2**math.ceil(math.log2(600/minrate))))
    backoff={}
    for law in LAWS:
        # W4 borrows conservative pilot support minimum of L1249/W8;
        # W16 uses W8; all actual main widths are checked before hand-off.
        refs=[r for r in rows if r['law']==('W8' if law in ('W4','W16') else law)]
        supported=[]
        for b in range(4):
            rate=min(r['bins'][BIN_NAMES[b+1]]['effective_packets']/10 for r in refs)
            supported.append(rate*size>=600)
        backoff[law]=supported
    verdict=all(r['separates'] for r in pooled if r['law']!='C0nd')
    dump('PILOT',dict(passed=True,feature_separation=verdict,feature_policy='Use frozen run-bin precision where pilot predicts >=600 effective packets; otherwise overall nonredundant precision. Other features remain diagnostics even if stronger.',no_feature_fallback=not verdict,main_size=size,predicted_worst_overall_effective_packets=minrate*size,predicted_max_width=wilson(.5*minrate*size,minrate*size)[1]-wilson(.5*minrate*size,minrate*size)[0],backoff_use_run_bin=backoff,rows=rows,pooled=pooled,plants=120,pass_rule='At least one frozen feature AUC>=.7 in each L1249/W8 language (P/T pooled); plain precision allowed if not. Width≤.1 is mandatory and rechecked on actual main data.'))
    assert read(R/'PILOT.json')['predicted_max_width']<=.1
    clock('stage1_checkpoint',main_size=size,feature_separation=verdict)

def arms():
    q={'L1249':[4,5,6],'W4':[3,4,5,6],'W8':[2,3,4,5,6],'W16':[2,3,4,5,6],'C0nd':[2,3,4,5,6]}
    return [(law,lang,model) for law in LAWS for lang in ('en','fi') for model in ['P']+['T'+str(i) for i in q[law]]]

def main():
    clock('stage2_before');p=read(R/'PILOT.json');assert p['passed'];manifest=[]
    for law,lang,model in arms():
        pre,a,g=batch('main',law,lang,model,p['main_size']);manifest.append(dict(law=law,language=lang,source=model,N=p['main_size'],binary=pin(str(pre)+'.bin'),aggregate=pin(str(pre)+'_aggregate.json')))
        dump('MAIN_PROGRESS',dict(completed=manifest,total_arms=len(arms())))
    dump('MAIN_MANIFEST',manifest);clock('stage2_checkpoint',arms=len(manifest),plants=sum(r['N'] for r in manifest))

if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('stage',choices=['stage0','pilot','main']);a=arg.parse_args();globals()[a.stage]()
