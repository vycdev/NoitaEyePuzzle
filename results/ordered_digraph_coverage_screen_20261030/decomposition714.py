#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,math,collections
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';rows=[json.loads(s) for s in (G/'sufficient.jsonl').open()];target=json.loads((P/'TARGET_REBUILD.json').read_text())['reconstructed_scalar'];out={}
def rank(seq,t):
 seq=sorted(seq);n=len(seq);below=sum(x<t for x in seq);eq=seq.count(t)
 return {'n':n,'band':[seq[math.ceil(n*.025)-1],seq[math.ceil(n*.975)-1]] if n else [None,None], 'below':below,'equal':eq,'above':n-below-eq,'midquantile':(below+eq/2)/n if n else None}
for c,roles in {'644':['R_6_3','R_6_3_NULL','K0'],'662':['DP24','DP24_NULL','K0']}.items():
 for role in roles:
  for lang in ('all','en','fi'):
   for scope in ('all','corner'):
    key='/'.join((c,role,lang,scope));s=[r for r in rows if r['cohort']==c and r['role']==role and (lang=='all' or r['language']==lang) and (scope=='all' or r['corner'])];out[key]={f:rank([r[f] for r in s],target[f]) for f in ('within','cross')}
    # Separate histogram route checks all bands and rank counts.
    for f,x in out[key].items():
     h=collections.Counter(r[f] for r in s);n=sum(h.values());assert n==x['n'] and sum(v for k,v in h.items() if k<target[f])==x['below'] and h[target[f]]==x['equal'] and sum(v for k,v in h.items() if k>target[f])==x['above']
     if n:
      def at(p):
       i=math.ceil(p*n);v=0
       for k in sorted(h):
        v+=h[k]
        if v>=i:return k
      assert [at(.025),at(.975)]==x['band']
(P/'DECOMPOSITION.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'status':'PASS','tables':len(out),'independent_histogram_match':True,'raw_reads':0},indent=2))
