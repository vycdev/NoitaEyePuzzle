"""One delivery spacing-only repair, proving identical ordered numeric tokens."""
import pathlib,re,json,hashlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
number=re.compile(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
def tidy(s):
 s=re.sub(r'\b([A-Za-z]{2,})(?=\d)',r'\1 ',s)
 s=re.sub(r'\b(\d+)(copy|events|characters|packets)\b',r'\1 \2',s)
 s=re.sub(r',(?=[A-Za-z0-9])',', ',s)
 s=re.sub(r'%(?=[A-Za-z])','% ',s)
 s=s.replace('.231 exact','. 231 exact').replace('below.80','below .80')
 return s
records=[]
for p in [ROOT/'README.md',ROOT/'notes/REPEAT_MAP_REPAIR_FRONTIER_20261030.md',ROOT/'notes/IDEAS.md']:
 before=p.read_text()
 if p.name=='IDEAS.md':
  a=before.index('## Step680 ');b=before.index('\n## ',a+1);after=before[:a]+tidy(before[a:b])+before[b:]
 else:after=tidy(before)
 assert number.findall(before)==number.findall(after),p
 p.write_text(after)
 records.append(dict(path=str(p.relative_to(ROOT)),before_sha256=hashlib.sha256(before.encode()).hexdigest(),after_sha256=hashlib.sha256(after.encode()).hexdigest(),ordered_numeric_tokens_identical=True))
(D/'FORMATTING_REPAIR_1.json').write_text(json.dumps(dict(stage='delivery',formatting_only_repairs=1,scientific_values_unchanged=True,files=records),sort_keys=True,indent=2)+'\n')
print('One spacing-only delivery repair; all ordered numeric tokens identical')
