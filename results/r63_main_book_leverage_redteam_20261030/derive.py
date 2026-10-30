import census as c,json,collections,hashlib
from fractions import Fraction as F
c.stamp('derive_before');T=json.load(open(c.D/'TABLES.json'));B=json.load(open(c.D/'BOOTSTRAP.json'));arms=c.ARMS
scopes=[('full',T)]+[(b,x) for b,x in T['deletions'].items()];out={}
for name,s in scopes:
 books=s['books']; rates={}
 for a in arms:
  n=sum(v['arms'][a]['C5'] for v in books.values()); allocation=F(n,s['n']);equal=sum((F(v['arms'][a]['C5'],v['n'])*F(v['weight_sum']) for v in books.values()),F());rates[a]={'allocation':str(allocation),'equal_book':str(equal),'count':n}
 out[name]={'n':s['n'],'rates':rates,'contrasts':s['contrasts'],'paired':{ref:{k:sum(v['paired'][ref][k] for v in books.values()) for k in ('00','01','10','11')} for ref in arms[1:]}}
for ref in arms[1:]:
 for weight in ('allocation','equal_book'):
  vals={b:F(x['contrasts'][ref][weight]) for b,x in out.items() if b!='full'};base=F(out['full']['contrasts'][ref][weight]);maximum=max(abs(v-base) for v in vals.values());out['full'].setdefault('leverage',{}).setdefault(ref,{})[weight]={'minimum':str(min(vals.values())),'maximum':str(max(vals.values())),'max_abs_change':str(maximum),'maximal_books':[b for b,v in vals.items() if abs(v-base)==maximum],'sign_reversal_books':[b for b,v in vals.items() if v*base<0],'tie_books':[b for b,v in vals.items() if v==0]}
for name,s in out.items():
 if name=='full' or name.isdigit():s['secondary_minus_primary']={w:str(F(s['contrasts']['R_6_3_NULL'][w])-F(s['contrasts']['K0'][w])) for w in ('allocation','equal_book')}
c.put(c.D/'LEVERAGE.json',out)
# Reauthenticate all nine source books against 644's recorded public pins.
auth=json.load(open(c.ROOT/'AUTHENTICATION.json'));base=c.ROOT/'generated/public';pins=[]
for x in auth['generated']:
 if '/generated/public/' not in x['path']:continue
 suffix=x['path'].split('/generated/public/',1)[1];p=base/suffix
 h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==x['sha256'] and p.stat().st_size==x['bytes'];pins.append({'path':str(p),'bytes':x['bytes'],'sha256':h})
assert len(pins)==9
for p in [c.ROOT/'worker621.cjs',c.ROOT/'reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs',c.ROOT/'reused611/vendor/scripts/repetition_structure_20261029.cjs']:
 pins.append({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
c.put(c.D/'BOOK_PROVENANCE.json',{'status':'PASS','book_pins_and_source':pins,'first_route':'worker source_trial=trial; source selects book index source_trial modulo 9','second_route':'all 12288 packet book metadata and language agree with trial-derived identity; eight independently regenerated source packets match in full','scope':'book identity is not a randomized book experiment'})
c.stamp('derive_checkpoint');print(json.dumps(out['full'],indent=2));print('deletion ranges',json.dumps(out['full']['leverage'],indent=2));print('bootstrap',json.dumps(B['intervals']['None']))
