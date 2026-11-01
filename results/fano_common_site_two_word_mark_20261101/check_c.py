"""Independent C: row-bit rank/group, common kernels, original physical equations.
No imports of either scientific route or shared catalogue builder.
"""
from collections import deque
from runtime import parse,dump,sha

def col(code):return [code>>k&7 for k in (0,3,6)]
def rows(code):
    c=col(code)
    return [sum(((c[j]>>i)&1)<<j for j in range(3)) for i in range(3)]
def apply(code,x):return sum(((r&x).bit_count()%2)<<i for i,r in enumerate(rows(code)))
def product(a,b):return sum(apply(a,x)<<(3*j) for j,x in enumerate(col(b)))
def rank_rows(rr):
    rr=rr[:];pivot=0
    for bit in range(3):
        found=next((k for k in range(pivot,len(rr)) if rr[k]>>bit&1),None)
        if found is None:continue
        rr[pivot],rr[found]=rr[found],rr[pivot]
        for k in range(len(rr)):
            if k!=pivot and rr[k]>>bit&1:rr[k]^=rr[pivot]
        pivot+=1
    return pivot
def point_mask(code):return sum(1<<(x-1) for x in range(1,8) if apply(code,x)==x)
def normal_image(code,y):
    # Incidence equation M^T z=y, solved by a separate exhaustive 3-bit system.
    return next(z for z in range(1,8) if all((z&c).bit_count()%2==(y>>k&1) for k,c in enumerate(col(code))))
def normal_mask(code):
    # Fixed dual normals equivalently satisfy (M^T-I)y=0.
    equations=[c^(1<<k) for k,c in enumerate(col(code))]
    mask=sum(1<<(y-1) for y in range(1,8) if all((e&y).bit_count()%2==0 for e in equations))
    assert mask.bit_count()==2**(3-rank_rows(equations))-1
    return mask
def cg():
    gens=(2+4*8+3*64,2+6*8+3*64);identity=1+2*8+4*64
    queue=deque([(identity,'')]);seen={identity};result=[]
    while queue:
        code,w=queue.popleft();assert len(w)<=16
        result.append([len(result),code,w])
        for c,g in enumerate(gens):
            z=product(code,g)
            if z not in seen:seen.add(z);queue.append((z,w+str(c)))
    assert len(result)==168
    return result

def cp(word,A,rep,name,mode):
    names=[q if name=='id' else (q*q*q+7)%83 for q in range(83)]
    readers=[0]+[7+2*k for k in range(A-1)]
    gens=(2+4*8+3*64,2+6*8+3*64)
    def mapping(a,actual):
        code=gens[int(a==1)]
        use=rep if not actual or mode!='M1' else 'point'
        head=[(apply(code,x) if use=='point' else normal_image(code,x))-1 for x in range(1,8)]
        step=2 if actual and mode=='M2' else 1
        return head+[7+(q+step)%76 for q in range(76)]
    act=[mapping(a,True) for a in (0,1)];orig=[mapping(a,False) for a in (0,1)]
    permutation=list(range(83));law=list(range(83));dec=list(range(83));decoded=[];broken=False;events=[];replay=[]
    for ch in word:
        a=int(ch);q=permutation[readers[a]];label=names[q]
        events.append([a,q,label]);replay.append(names[law[readers[a]]])
        if not broken:
            choices=[b for b in range(A) if names[dec[readers[b]]]==label]
            if not choices:broken=True
            else:
                assert len(choices)==1;b=choices[0];decoded.append(b)
                dec=[dec[z] for z in orig[int(b==1)]]
        permutation=[permutation[z] for z in act[a]]
        law=[law[z] for z in orig[a]]
    final=[names[q] for q in permutation]
    return {'events':events,'final':final,'inverse_final':[next(k for k,q in enumerate(final) if q==label) for label in range(83)],
       'decoded':None if broken else decoded,'replay':replay,'source_bad':sum(event[2]!=label for event,label in zip(events,replay)),
       'source_ok':not broken and decoded==[int(c) for c in word],'law_deck':permutation==law}

def verify(obj,expected_mode,receipt):
    receipt.append('C_ENTER')
    assert obj['schema']=='864' and obj['mode']==expected_mode
    kind=obj['kind']
    if kind!='full':
        assert kind in ('empty','cap0')
        expected={'schema':'864','kind':kind,'mode':'law','complete':kind=='empty','selection':None,'group':[],'ranks':[],'single':[],'atlas':{},'physical':[],
          'observer':{'constructed':0,'requested':int(kind=='cap0')},'decision':{'status':'EMPTY' if kind=='empty' else 'INCOMPLETE'}}
        assert obj==expected
        receipt.append('C_BOUNDARY_ALL_FIELDS');return {'status':'ACCEPT_'+kind,'records':0}
    assert obj['complete'] is True
    gr=cg();assert obj['group']==gr
    assert obj['ranks']==[[n,rank_rows(rows(n))] for n in range(512)]
    codes={c for i,c,w in gr};assert codes=={n for n in range(512) if rank_rows(rows(n))==3}
    masks={'point':[point_mask(c) for i,c,w in gr],'plane':[normal_mask(c) for i,c,w in gr]}
    choice=next([i,j] for i in range(168) for j in range(168) if (masks['point'][i]&masks['point'][j]).bit_count()!=(masks['plane'][i]&masks['plane'][j]).bit_count())
    assert obj['selection']==choice
    assert all(a.bit_count()==b.bit_count() for a,b in zip(masks['point'],masks['plane']))
    if expected_mode=='M1':masks['plane']=masks['point'][:]
    assert obj['single']==[[i,masks['point'][i],masks['plane'][i],76 if len(w)%76==0 else 0] for i,c,w in gr]
    i,j=choice;u=gr[i][2];v=gr[j][2]
    fixtures=[('epsilon',''),('zero','0'),('one','1'),('01','01'),('10','10'),('zero7','0'*7),('one76','1'*76),('u',u),('v',v),('uv',u+v),('vu',v+u)]
    assert len(obj['physical'])==88
    k=0;bad_events=0;bad_paths=0
    for rep in ('point','plane'):
        for A in (27,30):
            for name in ('id','rho'):
                for tag,word in fixtures:
                    data=cp(word,A,rep,name,expected_mode)
                    assert obj['physical'][k]=={'tag':tag,'rep':rep,'A':A,'name':name,'word':word,'data':data};k+=1
                    bad_events+=data['source_bad'];bad_paths+=not data['source_ok'] or not data['law_deck']
    if expected_mode=='M1':masks['plane']=masks['point'][:]
    counts=[(masks[r][i]&masks[r][j]).bit_count() for r in ('point','plane')]
    observer={'pairs_per_menu':28224,'atlas_records':112896,'physical_records':88,
       'seven_site_labels':{'id':list(range(7)),'rho':[(q**3+7)%83 for q in range(7)]},
       'bad_events':bad_events,'bad_paths':bad_paths,'epsilon':8,'selected_counts':counts}
    assert obj['observer']==observer
    assert obj['decision']=={'status':'ORIGINAL_LAW' if expected_mode=='law' else 'TRUTHFUL_MUTANT_ORIGINAL_LAW_FAILS',
        'minimum_words':2,'separates':counts[0]!=counts[1],'single_equal':True}
    assert set(obj['atlas'])=={'point/id','point/rho','plane/id','plane/rho'}
    checked=0;rate=2 if expected_mode=='M2' else 1
    for rep in ('point','plane'):
        for name in ('id','rho'):
            data=obj['atlas'][rep+'/'+name];assert len(data)==28224
            for a,ca,wa in gr:
                for b,cb,wb in gr:
                    mask=masks[rep][a]&masks[rep][b]
                    clock=76 if rate*len(wa)%76==0 and rate*len(wb)%76==0 else 0
                    assert data[a*168+b]==[a,b,wa,wb,len(wa),len(wb),mask,mask.bit_count(),clock,mask.bit_count()+clock]
                    checked+=1
    assert set(obj)=={'schema','kind','mode','complete','selection','group','ranks','single','atlas','physical','observer','decision'}
    receipt.append('C_ALL_RECORDS')
    return {'status':'ACCEPT_TRUTHFUL','records':checked+88,'selection':choice,'counts':counts,'bad_events':bad_events,'bad_paths':bad_paths}

def consume(data,mode,receipt):
    receipt.append('C_WHOLE_PARSE');obj=parse(data)
    result=verify(obj,mode,receipt)
    return result
