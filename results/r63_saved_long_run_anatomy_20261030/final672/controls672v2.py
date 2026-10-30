import sys,json,time,collections,pathlib
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent));import anatomy672 as a
from consumer672v2 import consume,write
G=P/'generated';G.mkdir(exist_ok=True)
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def run():
 start=time.monotonic();a.stamp('rerun_controls_start');a.controls();
 # Full-size serialized plant: actual legal encode -> dual scan -> trace -> actual consumer.
 k=dict(deck=list(range(9)),read=[0,2,4,6],d=1,kind='RAIL',guard=False,spare=8,S=list(range(9)),actions=[list(range(9)) for _ in range(4)])
 x=[0,1]+[2]*14+[3]*5;y=[0,3]+[2]*14+[0]*5;cx=[v['output'] for v in a.engine(k,x)];cy=[v['output'] for v in a.engine(k,y)]
 plant={'trial':0,'id':'R_6_3','language':'en','book':{'id':1342,'language':'en'},'key':k,'pt':[x,y]+[x]*7,'S':[cx,cy]+[cx]*7}
 null={'trial':4097,'id':'R_6_3_NULL','language':'fi','book':{'id':7000,'language':'fi'},'S':plant['S']}
 seed={'trial':0,'id':'R_6_3','language':'en','book':{'id':1342,'language':'en'},'S':[[0]*20 for _ in range(9)]}
 meta=collections.Counter();books=collections.Counter();records=[];total=0;traces=[]
 with (G/'fixture_intervals.jsonl').open('w') as f:
  for trial in range(16384):
   arm=(['R_6_3']*4096+['R_6_3_NULL']*4096+['K0']*4096+['LF4_TC6']*1024+['QT_TC6_3']*1024+['R_4_3']*1024+['R_8_0']*1024)[trial];language='en' if trial%2==0 else 'fi';books_by_language={'en':[1342,1400,5186],'fi':[7000,11940,13691,13920,36190,45046]};bookid=books_by_language[language][(trial//2)%len(books_by_language[language])];p=plant if trial==0 else null if trial==4097 else {**seed,'trial':trial,'id':arm,'language':language,'book':{'id':bookid,'language':language}};meta[p['id'],p['language']]+=1;books[p['id'],p['language'],p['book']['id']]+=1
   z=a.intervals(p,a.scan_loop);assert z==a.intervals(p,a.scan_boolean);total+=len(z)
   for r in z:
    f.write(json.dumps(r,separators=(',',':'))+'\n')
    if r['length']<13:continue
    if p is null:traces.append({'type':'null','interval':r,'constraints':'PASS','physical_mechanism':'UNDEFINED'});continue
    tr=a.trace(p,r);i,j=r['pair'];b=[u==v for u,v in zip(p['pt'][i],p['pt'][j])];sp=[];t=0
    while t<len(b):
     if not b[t]:t+=1;continue
     s=t
     while t<len(b) and b[t]:t+=1
     sp.append([s,t-1])
    tr['source_equal_intervals']=sp;tr['source_intervals_overlapping_run']=[v for v in sp if v[0]<=r['end'] and v[1]>=r['start']];traces.append({'type':'original','trace':tr})
 census={'all_maximal_intervals':total,'allocations':[{'arm':k[0],'language':k[1],'carriers':v} for k,v in sorted(meta.items())],'books':[{'arm':k[0],'language':k[1],'book':k[2],'carriers':v} for k,v in sorted(books.items())]};dump(G/'fixture_census.json',census);dump(G/'fixture_traces.json',traces)
 paths=[G/'fixture_census.json',G/'fixture_intervals.jsonl',G/'fixture_traces.json'];result=consume(*paths,expected=(2,16));assert result['status']=='PASS',(result.get('status'),result.get('reason'));assert len(result['categories'])==16 and any(v['interval']['pair']==[1,8] for v in result['categories']);write(G/'fixture_output',result)
 assert consume(*paths,control=False)['status']=='FAIL';assert consume(*paths,budget=False)['status']=='UNPOWERED_RUNTIME';assert consume(G/'absent',*paths[1:])['status']=='MISSING';assert consume(*paths,expected=(16,16))['status']=='DISCREPANCY'
 empty=G/'empty';empty.mkdir(exist_ok=True);dump(empty/'census.json',{'all_maximal_intervals':0,'allocations':[],'books':[]});(empty/'intervals.jsonl').write_text('');dump(empty/'traces.json',[]);assert consume(empty/'census.json',empty/'intervals.jsonl',empty/'traces.json')['status']=='EMPTY'
 bad=G/'bad_traces.json';dump(bad,traces[:-1]);assert consume(paths[0],paths[1],bad)['status']=='DISCREPANCY'
 # Re-read serialized consumer artifacts, including exact markdown.
 assert json.loads((G/'fixture_output/categories.json').read_text())==result['categories'];assert (G/'fixture_output/witnesses.md').read_bytes()==result['markdown'].encode()
 receipt={'status':'PASS','serialized_carriers':16384,'arms_in_fixture':sorted(set(k[0] for k in meta)),'arm_allocations':{arm:sum(v for (a0,_),v in meta.items() if a0==arm) for arm in a.ARMS},'books_in_fixture':sorted(set(k[2] for k in books)),'expected_qualifying_carriers':2,'expected_intervals':16,'original_intervals':8,'null_intervals':8,'coherent_legal_encode_scan_trace_consumer':True,'late_pair':[1,8],'empty_missing_fail_runtime_discrepancy_branches':'PASS','seconds':time.monotonic()-start,'exposure':'Original 644 cohort was already exposed; this is a rerun control, not a blind experiment.'};dump(P/'CONTROLS_RERUN.json',receipt);a.stamp('rerun_controls_end',**receipt);print(json.dumps(receipt))
if __name__=='__main__':run()
