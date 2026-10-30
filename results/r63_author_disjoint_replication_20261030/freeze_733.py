import json,pathlib,datetime,hashlib
D=pathlib.Path(__file__).resolve().parent
books=json.loads((D/'NORMALIZATION.json').read_text())['books']; assert len(books)==12

def alloc(n,base,stage):
 assert base%12==0 and n%2==0
 return [dict(trial=base+12*(k//6)+off+k%6,book=books[off+k%6]['id'],language=lang,stage=stage) for lang,off in [('en',0),('fi',6)] for k in range(n//2)]
main=alloc(1024,733100004,'main'); pilot=alloc(32,733010004,'pilot')
slow=[]
for lang in ('en','fi'):
 group=[j for j in main if j['language']==lang];first=[next(j for j in group if j['book']==b['id']) for b in books if b['language']==lang]; slow+=first+[j for j in group if j not in first][:2]
regen=[j for l in ('en','fi') for j in [x for x in slow if x['language']==l][:4]]
protocol={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-30T14:07:10Z','deadline_utc':'2026-10-30T18:07:10Z','reserve_seconds':1500,'bibliography_sha256':hashlib.sha256((D/'BIBLIOGRAPHY_FREEZE.json').read_bytes()).hexdigest(),'main':main,'pilot':pilot,'slow_audit':slow,'regenerate':regen,'adapter_namespace':733001004,'bootstrap_seed':73320261030,'book_resample_seed':73320261031,'power_seed':73320261032,'reference_resample_seed':73320261033,'trials':'base+12*within-book ordinal+slot; 512/language; 85/86 per book; retain every failure','model':'707 unchanged TB3/A+BE3, TC/core8 shared key/deck, R_6_3 six rail pairs delay3; guarded K0 core8 zero delay; c1; 9 body reset','j5':'passages/extras/known closures/noncommutation/triangle support >=18/13/69/119/25; zero triangle conflicts; UNKNOWN is missing; closure >=69 certified lower bound; offset report-only','c5':'J5 and zero doubles and 45<=S2<=95 and actual positive opportunity in both bins and 144*hits1..4<=6*opps1..4 and 144*hits5..8>=8*opps5..8','test':'unweighted one-sided exact discordant-arm p<.01','descriptive':'equal language and equal book, whole-pair fixed-stratum 2000 resamples and single-book deletions; independently resampled old cohorts','control':'all instrument, actual serialized 1024 consumer and independent renderer plus mutation tests and planning power before any natural pilot; positive power exact 95% lower >=.80; twice full measured forecast plus 1500s must fit before main'}
with (D/'PROTOCOL_733.json').open('x') as f:json.dump(protocol,f,indent=2,ensure_ascii=False);f.write('\n')
print('frozen',len(main),len(pilot),len(slow),len(regen))
