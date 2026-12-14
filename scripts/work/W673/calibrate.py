from main import build,execute,targets,save
from collections import Counter
build('calibrate')
vec=next(v for g,k,v,r in targets() if k=='pairs-count')
raw,tm=execute('calibrate',' '.join(map(str,vec)))
out={'seconds':tm}
for key,values in zip(('header','counts'),zip(*(map(int,row.split()) for row in raw))):
    out[key]=dict(observed=values[0],null_hist=dict(sorted(Counter(values[1:]).items())),
                  p_any=(1+sum(x>0 for x in values[1:]))/len(values),
                  p_count=(1+sum(x>=values[0] for x in values[1:]))/len(values))
assert out['header']['observed']==3 and out['counts']['observed']==4
print(out)
save('calibration.json',out)
