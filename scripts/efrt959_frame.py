"""Independent framing rebuild from FRAMING_SPEC959; never imports a 933 adapter."""
from efrt959_common import *
import copy, itertools
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def serialized(bodies):return (json.dumps({'ciphertext':bodies},indent=2,sort_keys=True)+'\n').encode()
def lcp(a,b):
    return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def facts(bodies):
    branches={}
    for n,size in [(2,9),(5,6),(9,4),(20,3),(24,3)]:
        groups={}
        for name,b in zip(NAMES,bodies):groups.setdefault(tuple(b[:n]),[]).append(name)
        branches[str(n)]=[v for v in groups.values()if len(v)>=size]
    pairs=[dict(a=NAMES[i],b=NAMES[j],length=lcp(bodies[i],bodies[j]))for i,j in itertools.combinations(range(9),2)]
    mask=[i for i,(a,b)in enumerate(zip(bodies[0],bodies[1]))if a==b]
    return dict(lengths=list(map(len,bodies)),total=sum(map(len,bodies)),labels=len({v for b in bodies for v in b}),
                legal_labels=all(type(v)is int and 0<=v<83 for b in bodies for v in b),
                doubles=sum(a==b for row in bodies for a,b in zip(row,row[1:])),branches=branches,
                opening_pairs=pairs,e1_w1_equal_positions_zero_based=mask,
                e1_w1_post24_equal_positions=[x for x in mask if x>=24])
def rebuild():
    clock('stage1_before');t=time.monotonic();pushed(R/'FRAMING_SPEC959.md')
    assert not (R/'RAW_READ_STARTED.json').exists(),'RAW_ONE_READ_ALREADY_CONSUMED'
    write(R/'RAW_READ_STARTED.json',dict(utc=utc(),source='data/derived/messages.json',reads=1))
    raw=(ROOT/'data/derived/messages.json').read_bytes() # sole authenticated-source read
    assert hashlib.sha256(raw).hexdigest()==RAW_SHA,'RAW_PIN'
    source=json.loads(raw)['messages']
    if isinstance(source,dict): records=source
    else:
        records={next(str(z[k])for k in ['name','id','key']if k in z):z for z in source}
    originals=[records[n]['values']for n in NAMES]
    bodies=[b[1:]for b in originals]
    data=serialized(bodies);old=(ROOT/read(R/'PINS.json')['packet_path']).read_bytes()
    f=facts(bodies);prior=facts(json.loads(old)['ciphertext'])
    checks=dict(source_pin=True,lengths=f['lengths']==LENGTHS,total=f['total']==1027,labels=f['labels']==83,
                legal_labels=f['legal_labels'],no_doubles=f['doubles']==0,branches=all(f['branches'][str(n)]for n in [2,5,9,20,24]),
                exact24=lcp(bodies[0],bodies[1])==lcp(bodies[0],bodies[2])==24,
                exact20=lcp(bodies[6],bodies[7])==lcp(bodies[6],bodies[8])==20,
                all36_opening_pairs=f['opening_pairs']==prior['opening_pairs'],
                e1_w1_mask=f['e1_w1_equal_positions_zero_based']==prior['e1_w1_equal_positions_zero_based'],
                exact_bytes=data==old,packet_pin=hashlib.sha256(data).hexdigest()==PACKET_SHA,packet_bytes=len(data)==10277)
    write(G/'EYE_INPUT.json',{'ciphertext':bodies})
    mutations={}
    z=copy.deepcopy(bodies);z[0],z[1]=z[1],z[0];mutations['swap_bodies']=z
    z=copy.deepcopy(bodies);z[3]=z[3][1:]+z[3][:1];mutations['shift_one_symbol']=z
    mutations['glyph_digit_significance']=[[(v%5)*25+(v//5%5)*5+v//25 for v in b]for b in bodies]
    z=copy.deepcopy(bodies);z[4].reverse();mutations['reverse_body']=z
    mutations['keep_c0']=originals
    mutations['remap_label0_to1']=[[1 if v==0 else v for v in b]for b in bodies]
    mr=[]
    for name,z in mutations.items():
        mf=facts(z);mr.append(dict(mutant=name,caught=serialized(z)!=data,sha256=hashlib.sha256(serialized(z)).hexdigest(),facts=mf))
    label='FAILED_CONTROL'if not all(x['caught']for x in mr)else('FRAMING_SOUND'if all(checks.values())else'FRAMING_MISMATCH')
    write(R/'FRAMING_RESULT.json',dict(label=label,checks=checks,facts=f,packet_sha256=sha(G/'EYE_INPUT.json'),packet_bytes=len(data),raw_reads=1,mutants=mr,mutants_caught=sum(x['caught']for x in mr)))
    charge('stage1_independent_rebuild',time.monotonic()-t);clock('stage1_checkpoint',label=label)
    print(label,checks,'mutants',sum(x['caught']for x in mr),'/6')
if __name__=='__main__':rebuild()
