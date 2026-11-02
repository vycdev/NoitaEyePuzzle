"""Report-only one-factor Finnish experiments, after committed English labels.

Original894 functions are AST-loaded unchanged without historical module imports.
The independent901 scientific files are never edited or replaced.
"""
from runtime903 import *
import ast,types,copy,random,re,unicodedata
import source901 as B
from observe901 import source as measure_source,observe
from keys901 import key,bases,encode
from functools import lru_cache
N=1024
RAW=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json').read_text())
BYBOOK={str(b['book']):b for b in RAW}
ORIG=P/'diagnostic894'
def load_functions(path,names,ns):
    tr=ast.parse(path.read_text());nodes=[x for x in tr.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def original_factory():
    def seed894(*tags):return int.from_bytes(hashlib.sha256(('903|FI894|'+ '|'.join(map(str,tags))).encode()).digest()[:8],'little')
    ns=dict(L=L,OPEN=OPEN,TREE=TREE,GROUPS=FRONTIERS,collections=collections,random=random,re=re,copy=copy,
            seed=seed894,BOOKS=RAW,WORDS={},BOOKPATH=None,D=P,read=lambda p:json.loads(Path(p).read_text()))
    load_functions(ORIG/'common894.py',['UF'],ns)
    ns['SETTINGS']={law:[dict(id=f'{law}_{n}_{w}_{v}',law=law,count=n,words=w,variant=v)for n in (2,3)for w in (4,5,6)for v in (0,1)]for law in ('C1','G3L')}
    load_functions(ORIG/'law894.py',['book_for','lex','pattern','prefix','bad24','generate'],ns)
    f=types.SimpleNamespace(**ns)
    sn=dict(ns,F=f,SPEC=next(x for x in ns['SETTINGS']['C1']if x['id']=='C1_2_5_0'),
            BYID={'RW_HEADER_W9_H32':dict(law='RW_HEADER',width=9,H=32,S=0),'RW_HEADER_W12_H24':dict(law='RW_HEADER',width=12,H=24,S=0)},
            INPUTS=['public book','body lengths','supplied opening tree','C1_2_5_0','law','seed'])
    load_functions(ORIG/'source894.py',['source','validate_source'],sn)
    # Key constructor body equality establishes that frozen key instrumentation
    # is the original894 I key law, with only the required fresh seed adapter.
    def key_ast(path):return ast.dump(next(x for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)and x.name=='make_key'),include_attributes=False)
    assert key_ast(ORIG/'codec894.py')==key_ast(P/'vendor/codec878.py')
    return sn['source'],ns['prefix']
ORIGINAL,PREFIX894=original_factory()

@lru_cache(None)
def book(i,mode='base'):
    z=B.getbook('study',2*i+1);z=dict(z,text=BYBOOK[str(z['label'])]['text'])
    if mode=='fold_ASCII':
        z['text']=z['text'].translate(str.maketrans({'Ä':'A','Ö':'O','Å':'A'}));z['words']=z['text'].split();z['A']=27
    return z

def variant_build(bk,cell,tag,flags):
    # This is the independent rebuild plus explicitly switched one-factor
    # semantics. It is diagnostic code, never used to grade English.
    r=random.Random(seed(tag));W=9 if cell=='HDR_I'else 12;H=32 if cell=='HDR_I'else 24
    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ 'if 'fold_ASCII'in flags else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ 'if 'alphabet894'in flags else B.ALPH['fi']
    def public(n):
        at=r.randrange(len(bk['text'])-n);return list(bk['text'][at:at+n])
    def filler(n):return public(n)if 'reading2'in flags else list(B.stream(bk,r,n))
    rejects=collections.Counter()
    for attempt in range(1,10001):
        pt=[filler(n)for n in L]
        if 'frame894'in flags:
            pre=PREFIX894(r,len(alphabet))
            for body,p in enumerate(pre):pt[body][:len(p)]=[alphabet[x]for x in p]
        else:
            # Exact frozen901 framing conditional on the already sampled filler.
            for t in range(max(OPEN)+1):
                active=[b for b in range(9)if t<=OPEN[b]];u={b:b for b in active}
                def root(b):
                    while u[b]!=b:b=u[b]
                    return b
                for a,b,f in TREE:
                    if f>t and a in u and b in u:u[root(b)]=root(a)
                groups=collections.defaultdict(list)
                for b in active:groups[root(b)].append(b)
                chosen={}
                for rr,members in sorted(groups.items()):
                    forbidden={chosen[root(b)]for a,b,f in TREE if f==t and a in members and b in u and root(b)in chosen}|{chosen[root(a)]for a,b,f in TREE if f==t and b in members and a in u and root(a)in chosen}
                    chosen[rr]=r.choice([c for c in alphabet if c not in forbidden])
                    for b in members:pt[b][t]=chosen[rr]
        masks=[[False]*n for n in L];appendix=[[False]*n for n in L];failed=False;omitted=0;placements=[]
        for group in FRONTIERS:
            objs=[list(B.draw(bk,r,5))for _ in range(2)]
            if 'reading2'in flags:
                common=sum([public(W-1)+['?']for _ in range((max(L)+W-1)//W)],[])
            else:common=list(B.stream(bk,r,max(L)))
            admitted={}
            if 'reading3'in flags:
                # Original grammar adds1..3 whole gap words then each object,
                # silently omitting an object that exceeds the forward capacity.
                for b in r.sample(list(group),len(group)):
                    used=0;order=[];cap=L[b]-OPEN[b]-1
                    for oi in r.sample(range(2),2):
                        gap=B.draw(bk,r,1+r.randrange(3))
                        if used+len(gap)<=cap:used+=len(gap)
                        if used+len(objs[oi])<=cap:used+=len(objs[oi]);order.append(oi)
                        else:omitted+=1
                    admitted[b]=order
            for b in group:
                order=admitted[b]if 'reading3'in flags else r.sample(range(2),2)
                end=L[b]-r.randint(1,7)
                for oi in reversed(order):
                    start=end-len(objs[oi])
                    if start<=OPEN[b]:failed=True;break
                    pt[b][start:end]=objs[oi];appendix[b][start:end]=[True]*len(objs[oi]);placements.append(dict(body=b,start=start,length=len(objs[oi])));end=start-r.randint(0,3)
                if failed:break
            if failed:break
            markers={}
            if 'reading4'in flags:
                for col in range(W-1,max(L),W):
                    for body,c in zip(group,r.sample(list(alphabet),len(group))):markers[body,col]=c
            for b in group:
                for pos in range(OPEN[b]+1,L[b]):
                    if appendix[b][pos]:continue
                    if pos%W==W-1:
                        if 'reading4'in flags:pt[b][pos]=markers[b,pos]
                        continue
                    if pos<=OPEN[b]+H:pt[b][pos]=common[pos];masks[b][pos]=True
        if failed:rejects['appendix_not_fit']+=1;continue
        if not B.valid(pt):rejects['run24_or_fork']+=1;continue
        out=[[alphabet.index(c)for c in row]for row in pt]
        return dict(pt=out,A=len(alphabet),book=bk['label'],language='fi',cell=cell,attempts=attempt,rejections=dict(rejects),omitted_objects=omitted,placements=placements,flags=sorted(flags),tag=tag)
    raise RuntimeError(('source cap',tag,dict(rejects)))

def run_cell(name,cell,flags=(),original=False):
    clock('FI_'+name+'_'+cell+'_BEFORE');start=time.monotonic();folder=G/('FI_'+name+'_'+cell);folder.mkdir(exist_ok=False);ss=[]
    for i in range(N):
        tag=f'903|FI|{name}|{cell}|source|{i}'
        if original:
            law='RW_HEADER_W9_H32'if cell=='HDR_I'else'RW_HEADER_W12_H24';s=ORIGINAL(law,seed(tag),2*i+1)
        else:s=variant_build(book(i%6,'fold_ASCII'if 'fold_ASCII'in flags else'base'),cell,tag,set(flags))
        ss.append(s)
        if i%256==255:fi_clock('FI_'+name+'_'+cell+'_SOURCE',n=i+1)
    machine='I_ARC'if cell=='HDR_I'else'K_N1';tags=[f'903|FI|{name}|{cell}|key|{i}'for i in range(N)]
    bb=[None]*N if machine=='I_ARC'else bases(tags,[s['A']for s in ss],folder/'keys')
    rows=[]
    with(folder/'packets.jsonl').open('w')as out:
        for i,(s,base)in enumerate(zip(ss,bb)):
            k=key(tags[i],s['A'],machine,base);S,guards=encode(s['pt'],k);a=measure_source(s['pt']);a.update(observe(S));a['joint']=bool(a['MAPW']and a['LATE5']);assert not a['doubles'];rows.append(a)
            out.write(canonical(dict(index=i,source=s,key=k,S=S,row=a))+'\n')
            if i%256==255:fi_clock('FI_'+name+'_'+cell+'_ENC',n=i+1)
    ref=REFERENCE[cell];e={x:sum(bool(a[x])for a in rows)for x in ['MAPW','LATE5','joint']}
    tests={x:dict(new=e[x],reference=ref[x],p=prop(e[x],N,ref[x],1024))for x in ['MAPW','LATE5']}
    result=dict(name=name,cell=cell,n=N,events=e,tests=tests,restores=all(z['p']>=.01 for z in tests.values()),scope_line=SCOPE,flags=list(flags),original894_source_functions=original,CMm5='NOT_COMPUTED_REPORT_ONLY_DIAG',omitted_objects=sum(14-len(s['placements'])if original else s['omitted_objects']for s in ss),machine_seconds=time.monotonic()-start,independent_inverse_bodies=9*N)
    results[name+'/'+cell]=result;save('FI_'+name.upper()+'_'+cell+'.json',result);save_partial();fi_clock('FI_'+name+'_'+cell+'_CHECKPOINT',events=e,restores=result['restores']);return result

REFERENCE={};results={};FI_START=None;MACHINE_START=None
def fi_clock(stage,**kwargs):
    elapsed=time.monotonic()-FI_START
    if elapsed>900:raise RuntimeError('15-minute Finnish numerical cap')
    return clock(stage,FI_running_seconds=elapsed,**kwargs)
def save_partial():
    save('FINNISH_DIAG.json',dict(label='FI_CAUSE_UNNAMED',status='RUNNING',scope_line=SCOPE,cells=results,machine_seconds=time.monotonic()-FI_START))
def run():
    global FI_START,MACHINE_START,REFERENCE
    committed=json.loads((P/'STAGE4_COMMIT.json').read_text());assert sha(P/'MAIN.json')==committed['MAIN_sha256']
    import subprocess
    assert subprocess.check_output(['git','show',committed.get('rebased_commit',committed['commit'])+':'+str((P/'MAIN.json').relative_to(ROOT))])==(P/'MAIN.json').read_bytes()
    clock('FI_NUMERICAL_BEFORE');FI_START=time.monotonic();MACHINE_START=machine_seconds()
    old=json.loads((ROOT/'results/record_window_20261102/CONFIRM.json').read_text())
    for c,k in [('HDR_I','RW_HEADER_W9_H32__I_ARC'),('HDR_K','RW_HEADER_W12_H24__K_N1')]:
        q=old['study']['groups'][k]['languages']['fi']['events'];REFERENCE[c]={'MAPW':q['MAPW'],'LATE5':q['LATE5']}
    # Fixed diagnostic plan, before seeing any new Finnish counts.
    plan=[('own894',(),True),('baseline901',(),False),('reading2_char_fields',('reading2',),False),('reading3_capacity',('reading3',),False),('reading4_distinct_markers',('reading4',),False),('alphabet_order894',('alphabet894',),False),('normalization894',(),False),('fold_ASCII',('fold_ASCII',),False),('framing894',('frame894',),False)]
    save('FI_PLAN.json',dict(scope_line=SCOPE,reference=REFERENCE,plan=plan,conditional_combinations='If no single swap restores both MAPW/LATE5 on both machines: reading2+reading3, then reading2+reading3+reading4+alphabet894+frame894,1024 each per cell, within900s. No English regrading.',normalization='Pinned raw text is already identical to901 normalization for all9 books. This arm changes no scientific source behavior; fresh seeds test ordinary replicate variability.',actual894_preserves_Finnish_letters=True))
    for name,flags,original in plan:
        for cell in ['HDR_I','HDR_K']:run_cell(name,cell,flags,original)
    singles=[name for name,flags,orig in plan if flags and name!='fold_ASCII'and all(results[name+'/'+c]['restores']for c in ['HDR_I','HDR_K'])]
    label='FI_CAUSE_NAMED'if singles else'FI_CAUSE_UNNAMED';cause='';combo=[]
    if not singles:
        for name,flags in [('reading2_plus3',('reading2','reading3')),('all894_differences',('reading2','reading3','reading4','alphabet894','frame894'))]:
            for cell in ['HDR_I','HDR_K']:run_cell(name,cell,flags)
            if all(results[name+'/'+c]['restores']for c in ['HDR_I','HDR_K']):label='FI_CAUSE_JOINT';combo=[name];break
    dt=time.monotonic()-FI_START;charge('Finnish diagnosis including all variant generation, keys and inverses',FI_START)
    table=['|Finnish variant;1024 each|Cell|MAPW; p vs894|LATE5; p vs894|Both restore|','|---|---|---|---|---|']
    for k,r in results.items():table.append(f"|{r['name']}|{r['cell']}|{r['events']['MAPW']}; {r['tests']['MAPW']['p']:.8g}|{r['events']['LATE5']}; {r['tests']['LATE5']['p']:.8g}|{r['restores']}|")
    save('FINNISH_DIAG.json',dict(label=label,status='COMPLETE',scope_line=SCOPE,cells=results,single_swaps_restoring=singles,combinations_restoring=combo,own894_reproduces=all(results['own894/'+c]['restores']for c in ['HDR_I','HDR_K']),cause=cause,prose_status='See diagnostic interpretation added after the fixed plan completes.',table_markdown=table,machine_seconds=dt,reference=REFERENCE,actual894_preserves_Finnish_letters=True,normalization_raw_equals901=True,English_labels_unchanged=True))
    fi_clock('STAGE5_CHECKPOINT',label=label,numerical_seconds=dt)
if __name__=='__main__':run()
