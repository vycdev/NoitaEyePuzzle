import copy,json,pathlib
import census as c, audit,consumer
P=pathlib.Path(__file__).resolve().parent
checks={}
def test(k,x,y):
 checks[k]={'observed':x,'expected':y};assert x==y,(k,x,y)
test('shared_opening_and_unequal_exposure',c.runs([[0,1,2,2],[0,1,2,3,4]])['16']['denominator'],3)
test('zero_exposure',c.runs([[1,2],[1,2]])['16']['rate'],None)
test('overlapping_runs',c.runs([[0]+[1]*18,[2]+[1]*17])['16'],{'covered':35,'denominator':37,'rate':35/37})
test('lag_opening_boundary',c.lag([[0,1,2,3,3],[0,1,4,3,3]])['lag_counts'][:3],[1,1,0])
test('lag_opportunities',c.lag([[0,1,2,3,3],[0,1,4,3,3]])['opportunities'][:3],[1,1,0])
test('zero_E8',c.lag([[1],[1]])['E8'],None)
for n in (26,41,58,60,98):
 o=c.order(653900000,0,n);test(f'order_{n}',sorted(o),list(range(25,n)))
 for q in c.D:test(f'budget_{n}_{q}',len(set(o[:q*(n-25)//100])),q*(n-25)//100)
a=list(range(41));z=a[:25]+[100+i for i in range(16)];z[25]=a[25];o=c.order(653900000,0,41);chosen=set(o[:90*16//100]);mixed=[a[i] if i in chosen else z[i] for i in range(41)]
test('coincident_endpoint_vs_mask',[len(chosen),sum(mixed[i]==a[i] for i in range(25,41))],[14,14+int(25 not in chosen)])
def edge(i,j,n):return dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,arrows=[[x,x] for x in range(n)],distinct=n,strength=0,literal_equalities=n)
for n in (24,25):
 g,h=c.graph([list(range(n))]*3,[edge(0,1,n),edge(1,2,n),edge(0,2,n)]);test('triangle_'+str(n),[g['triangle_agreements'],h['triangle_agreements']],[n,n==25])
g,h=c.graph([[0,1]]*2,[edge(0,1,2)]*2,cap=0);test('unknown_closure',h['closures'],None)
bs=[json.loads(s) for s in open(c.SRC/'main/packets.jsonl')];b=bs[0];test('mask_audit',isinstance(c.source_check(b),int),True)
for label,mutator in [('budget',lambda x:x['carriers'][0]['pt'][0].__setitem__(x['orders'][0][0],999)),('opening',lambda x:x['carriers'][0]['pt'][0].__setitem__(24,999)),('role',lambda x:x['carriers'][0].__setitem__('dose',95))]:
 mutant=copy.deepcopy(b);mutator(mutant)
 try:c.source_check(mutant);caught=False
 except AssertionError:caught=True
 test('mutation_'+label,caught,True)
mutant=copy.deepcopy(b);mutant['carriers'][0]['dose'],mutant['carriers'][1]['dose']=mutant['carriers'][1]['dose'],mutant['carriers'][0]['dose']
try:c.source_check(mutant);caught=False
except AssertionError:caught=True
test('swapped_dose_roles',caught,True)
base=c.runs([[0]+[1]*18,[2]+[1]*17])['16'];test('numerator_mutation_caught',base['covered']!=34,True);test('denominator_mutation_caught',base['denominator']!=35,True)
for c0 in b['carriers']:
 r=c.row(b,c0);h,o,v=audit.recount(c0['S'],c0['pt']);test('recount_'+str(c0['dose']),[h,o,v],[r['lag_counts'],r['opportunities'],r['coverage']]);c.physical(c0)
# Coherent patterns exercise every dose, gain and loss through actual consumer.
r0=c.row(b,b['carriers'][0]);patterns=[(0,1,1,1)]*8+[(0,0,1,1)]*8+[(0,0,0,1)]*8+[(1,0,0,0)]*4+[(1,1,0,0)]*4+[(1,1,1,0)]*4+[(0,0,0,0)]*28;rows=[]
for i,pat in enumerate(patterns):
 for q,v in zip(c.D,pat):
  r=copy.deepcopy(r0);r.update(trial=653900100+i,language='en' if i%2==0 else 'fi',dose=q,J5=bool(v),J6=bool(v),C5=False,C6=False);r['graph'].update({k:(threshold if v or k!='passages' else threshold-1) for k,threshold in c.T.items()});r['graph']['triangle_failures']=0;r['graph']['closure_status']='EXACT';r['hits']={k:r['graph'][k]>=threshold for k,threshold in c.T.items()};rows.append(r)
t=consumer.build(rows);test('coherent_J_counts',[t['curves']['all'][str(q)]['J5']['pass'] for q in c.D],[12,16,20,24]);test('paired_gain_loss',[len(t['contrasts']['all']['90-95']['J5'][x]) for x in ('gained_ids','lost_ids')],[8,4]);test('markdown_fixture', '12 | 12' in consumer.markdown(t),True)
for name,rr,kw,want in [('missing',rows[:-1],{},'MISSING_MAIN'),('empty',[],{},'MISSING_MAIN'),('control',rows,{'control':'FAIL'},'FAILED_CONTROL'),('budget',rows,{'runtime':'STOP'},'UNPOWERED_RUNTIME')]:test(name,consumer.build(rr,**kw)['verdict'],want)
try:consumer.build(rows+[rows[0]]);raise RuntimeError('duplicate accepted')
except ValueError:checks['duplicate']='caught'
u=copy.deepcopy(rows);u[0]['hits']['closures']=None;u[0]['J5']=None;test('consumer_unknown',len(consumer.build(u)['contrasts']['all']['90-95']['J5']['unknown_ids']),1)
(P/'CONTROLS.json').write_text(json.dumps({'status':'PASS','checks':checks},indent=2)+'\n')
print('controls PASS',len(checks))
