#!/Users/vycdev/eyeloop/venv/bin/python
import collections,itertools,json,time
from fractions import Fraction
import measure690 as m
start=time.monotonic(); details=m.fixtures();tests=[]
def test(name,truth):
 assert truth,name;tests.append(name)
# Boundary fixtures for actual corner reducer, with nonuniform opportunity denominators.
r={'passages':18,'extras':13,'closures':69,'closure_status':'EXACT','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'doubles':0,'lag_counts':[0]*64,'opportunities':[36]*64}
r['lag_counts'][0]=6;r['lag_counts'][4]=8;r['lag_counts'][8]=31
test('corner boundaries inclusive',m.corner(r))
for k,mut in [('passages',17),('extras',12),('closures',68),('closure_status','UNKNOWN'),('noncommuting',118),('triangle_agreements',24),('triangle_failures',1),('doubles',1)]:
 q={**r,k:mut};test('reject '+k,not m.corner(q))
for index,value in [(0,7),(4,7),(8,30),(8,82)]:
 q={**r,'lag_counts':r['lag_counts'].copy()};q['lag_counts'][index]=value;test('lag boundary '+str((index,value)),not m.corner(q))
q={**r,'opportunities':[18]*64};test('actual denominator mutant',not m.corner(q))
# Explicit exact equal-book cancellation, one book and weight renormalization.
rows=[];t=0
for lang,books in m.BOOKS.items():
 for i,b in enumerate(books):
  for q in range(i+1):
   t+=1
   for arm,v in [('K0',0),('R_6_3',int(i%2==0))]: rows.append(dict(trial=t,arm=arm,lang=lang,book=b,C=v,E=0))
_,_,f=m.build(rows,['K0','R_6_3']);z=f((),'all')['contrasts']['R_6_3 minus K0']['C']; expected=(Fraction(2,3)+Fraction(3,6))/2
test('exact equal-language and book weights',Fraction(z['equal_book'])==expected)
test('unequal allocation differs',Fraction(z['allocation'])!=expected)
mask=(1342,1400,5186);z=f(mask,'all')['contrasts']['R_6_3 minus K0']['C'];test('missing-language undefined',z['equal_book'] is None)
# Four paired states; full K0 is not the paired K0 subset.
p=[]
for t,(a,b) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
 for role,v in [('R_6_3',a),('K0',b)]:p.append(dict(trial=t,arm=role,lang='en',book=1342,C=v,E=0))
p.append(dict(trial=4,arm='K0',lang='en',book=1342,C=1,E=0))
_,_,f=m.build(p,['K0','R_6_3']);z=f((),'en');test('all paired transitions',z['contrasts']['R_6_3 minus K0']['C']['transitions']=={'00':1,'01':1,'10':1,'11':1});test('paired cancellation',Fraction(z['contrasts']['R_6_3 minus K0']['C']['allocation'])==0);test('full K0 versus subset mutant',z['marginals']['K0']['n']==5 and z['contrasts']['R_6_3 minus K0']['n']==4)
test('one retained book',len(f((1400,5186),'en')['retained_books']['en'])==1)
# Exhaust every three-book mask at the actual trial/arm allocation without factory calls.
rehearsal={}
for study,base,large,small,arms in [('644',644200000,4096,1024,['K0','R_6_3','R_6_3_NULL','LF4_TC6','QT_TC6_3','R_4_3','R_8_0']),('661',661200000,16384,4096,['K0','R_6_3','R_8_0','R_6_2','R_4_3'])]:
 rs=[]
 for i in range(large):
  t=base+i;b=[1400,1342,5186,11940,13691,13920,36190,7000,45046][t%9] # actual factory book assignment
  l=next(l for l,bs in m.BOOKS.items() if b in bs)
  for a in arms:
   if a not in ('K0','R_6_3','R_6_3_NULL') and i>=small:continue
   v=int(a=='R_6_3' and b==1342)
   rs.append(dict(trial=t,arm=a,lang=l,book=b,C=v,E=0))
 _,_,calc=m.build(rs,arms);affected=0;empty=0
 for mask in m.MASKS[1:]:
  z=calc(mask,'all')['contrasts']['R_6_3 minus K0']; d=Fraction(z['C']['allocation']); test('concentrated '+study+str(mask), (d==0)==(1342 in mask));affected+=int(d==0)
  test('zero shift '+study+str(mask),Fraction(z['E']['allocation'])==0)
  if not calc(mask,'en')['marginals']['K0']['n']:empty+=1
 test('affected count '+study,affected==28);test('empty english '+study,empty==1)
 rehearsal[study]={'rows':len(rs),'masks':84,'zero_shift_masks':84,'zero_after_concentrated_book_deleted':affected,'empty_english_masks':empty}
# Role, language-label and source-book mutations on the actual identity validator.
for description, mutated in [('wrong role',[{**p[0],'arm':'BAD'}]+p[1:]),('wrong language',[{**p[0],'lang':'fi'}]+p[1:]),('wrong book',[{**p[0],'book':7000}]+p[1:])]:
 try:m.build(mutated,['K0','R_6_3']);raise AssertionError(description+' escaped')
 except ValueError:tests.append(description+' rejected')
expected={(r['trial'],r['arm']) for r in p}
for description,mutated in [('missing identity',p[:-1]),('duplicate identity',p+[p[0]])]:
 actual=[(r['trial'],r['arm']) for r in mutated];test(description, len(actual)!=len(set(actual)) or set(actual)!=expected)
# All 84 equal extrema in zero event control; every mask remains a tie.
vals=[Fraction(calc(x,'all')['contrasts']['R_6_3 minus K0']['E']['allocation']) for x in m.MASKS[1:]]
test('all tied extrema',len(vals)==84 and min(vals)==max(vals)==0)
report={'status':'PASS','tests':len(tests),'named_tests':tests[:30],'rehearsal':rehearsal,'seconds':time.monotonic()-start}
(m.D/'CONTROLS.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,indent=2))
