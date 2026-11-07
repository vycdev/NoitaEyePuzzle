"""Static affine clock: inherited exact natural-window/no-double source."""
import lp1180_source_gac as s
from lp1180_model import *
text0=(ROOT/'scripts/m101_1175_source.py').read_text();text0=text0[text0.index('class NatCap'):text0.index("if __name__=='__main__':")];text0=text0.replace('value(name, k[phase(name, b, t)], x)','value(name, k, b, t, x)')
def value(name,key,b,t,x):
 a=s.B.index(x);j=(t if t<49 else t-ALIGN[b]+key['offsets'][b])%key['period'];return permutation('PROUHET13',(j+key['period']*key['rank'])%13,(j+key['period']*key['rank'])//13)[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83]
def measures(ct):
 c=collections.Counter(sum(ct,[]));N=sum(map(len,ct));return dict(labels=len(c),doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),pearson=83/N*sum(v*v for v in c.values())-N,max_count=max(c.values()))
def checks(m):return dict(all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35)
s.__dict__.update(value=value,measures=measures,checks=checks);exec(compile(text0,str(ROOT/'scripts/m101_1175_source.py'),'exec'),s.__dict__)
if __name__=='__main__':write(sys.argv[2],s.plant(**read(sys.argv[1])))
