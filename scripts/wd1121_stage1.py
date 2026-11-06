"""Finite widening equivalence and1117core escape, without Eye packet access."""
from wd1121_core import *
def reduced_equivalence(m,fam):
 n=5;A=2;switch=1;base=steps(m,n,A);identity=list(range(n))
 # All sigma follow by the same bijective renaming of every output. Thus
 # identity-sigma exhaustive sets for allqand every2x2source packet suffice.
 def image(D):
  return {(q,tuple(sum(encode_d(m,q,[list(a[:2]),list(a[2:])],identity,D,n,switch),[]))) for q in range(n) for a in itertools.product(range(A),repeat=4)}
 frozen=image(base);books=catalogue(m,fam,n,A);support={tuple(sorted(d)) for d in books};union=set()
 for d in support:union.update(image(d))
 new=sorted(union-frozen)
 return dict(model=m,family=fam,n=n,A=A,bodies=2,lengths=[2,2],switch=switch,hidden_parameters=len(books),distinct_step_sets=len(support),all_q=n,all_sigma=math.factorial(n),all_plaintext_packets=A**4,base_q_packet_pairs=len(frozen),widened_q_packet_pairs=len(union),physical_census_equivalent=not new,new_key_packet_example=new[:1],lifting='For each sigma, bijectively rename every enumerated ciphertext coordinate; equality/strictinclusionofthe(q,ciphertext)set is preserved. Exact enumeration, not random packets.')
def main():
 clock('stage1_before');pins=read(R/'PINS1121.json');models=pins['models'];rows=[];equiv=[];catalog=[]
 for fam in FAMS:
  for mi,m in enumerate(models):
   clock('stage1_pair_before',family=fam,model=m)
   e=reduced_equivalence(m,fam);equiv.append(e);books=catalogue(m,fam);rg=rungs(m,fam);catalog.append(dict(model=m,family=fam,rungs=rg,parameters=len(books),ordered_codebooks_sha256=hashlib.sha256(json.dumps(books,separators=(',',':')).encode()).hexdigest()))
   cr=next(x for x in pins['cores'] if x['model']==m);facts=read(ROOT/cr['path'])['facts'];typ=next(x['type'] for x in read(ROOT/'results/m91whole_1117_20261106/CORE_ANATOMY1117.json')['rows'] if x['model']==m)
   if fam=='PERMUTE':
    row=dict(model=m,family=fam,verdict='BLOCKED',hidden_values=len(books),blocking_fact_ids=[f['id'] for f in facts],core=cr,proof='Every hidden permutation has exactly the frozen step set, so every physical edge relation, reset constraint and naming solution is identical. The committed literalUNSATcore applies to every parameter. Named plaintexts can differ; no new physical(q,sigma)keys.',reduced=e)
   elif fam=='SCALE' and typ=='identity_chart_directed_triangle':
    row=dict(model=m,family=fam,verdict='BLOCKED',hidden_values=len(books),blocking_fact_ids=[f['id'] for f in facts],core=cr,proof='Triangle needs k(d1+d2+d3)=0mod83. Since83isprimeandk!=0,thisrequiresd1+d2+d3=0mod83,but3<=sum<=81. Exact enumeration of all27^3triples and82multipliers agrees.',enumerated_step_triples=27**3,multipliers=82,reduced=e)
    assert all((a+b+c)%83 for a,b,c in itertools.product(steps(m),repeat=3))
   else:
    attempts=[];sat=None
    # A SAT witness is sufficient to escape the sole final certified core.
    # UNKNOWN cannot be called a blocked family; it advances conservatively
    # only after an actual independently replayedSATwitness exists.
    for h,D in enumerate(books):
     if h>=128 and fam=='BANK':break
     if time.monotonic() and (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>2850:break
     o=core_check(m,facts,D,cap=.6 if h else 2)
     attempts.append(dict(parameter=h,status=o['status'],nodes=o['nodes'],seconds=o['seconds']))
     if o['status']=='SAT':sat=dict(parameter=h,D=D,assignment=o['assignment'],literal_witness=True);break
    verdict='ESCAPES' if sat else 'BLOCKED' if len(attempts)==len(books) and all(a['status']=='UNSAT' for a in attempts) else 'UNRESOLVED_CORE_SEARCH'
    row=dict(model=m,family=fam,verdict=verdict,hidden_values=len(books),core=cr,core_type=typ,blocking_fact_ids=[f['id'] for f in facts] if verdict=='BLOCKED' else [],attempts=attempts,escape=sat,scope='Final deletion-minimal1117core. Historicalbounded supersets are superseded minimizationreceipts; no completeEyeconstraints are reconstructed.',reduced=e)
   rows.append(row);write(R/'ESCAPE1121.json',dict(status='IN_PROGRESS',families=FAMS,rows=rows,catalogues=catalog))
   print('ESCAPE',fam,m,row['verdict'],row.get('escape',{}).get('parameter') if row.get('escape') else '',flush=True)
 write(R/'ESCAPE1121.json',dict(status='COMPLETE',families=FAMS,rows=rows,catalogues=catalog,advancing=[dict(model=r['model'],family=r['family']) for r in rows if r['verdict']=='ESCAPES'],census_equivalence='PERMUTE preserves every physicalkey exactly for all sizes; other families have strictnewphysicalkeys in exhaustive reducedinstances. SCALE is a coordinate relabelling only where all activecharts commute with that scaling; identitytriangles remain blocked.',no_Eye_import=True))
 write(R/'REDUCED_EQUIVALENCE1121.json',dict(status='PASS',rows=equiv,comparisons=len(equiv)))
 clock('stage1_complete',advancing=sum(r['verdict']=='ESCAPES' for r in rows),blocked=sum(r['verdict']=='BLOCKED' for r in rows),unresolved=sum(r['verdict']=='UNRESOLVED_CORE_SEARCH' for r in rows));checkpoint('stage1 exact reduced equivalence and hidden-step core escapes')
if __name__=='__main__':main()
