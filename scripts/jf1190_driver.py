"""Replace monitored child with the one-thread exact native puzzle solver."""
from jf1190_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
if __name__=='__main__':
 x=read(sys.argv[1]);seen={}
 for b,row in enumerate(x['ct']):
  if row and b<len(x.get('crib',[]))and x['crib'][b]and x['crib'][b][0]>=0:
   a=x['crib'][b][0];g=row[0]
   if any((a==aa)!=(g==gg)for aa,gg in seen.items()):
    write(sys.argv[2],dict(status='UNSAT',seconds=0,proof='Common reset clock, injective source and naming'));sys.exit(0)
   seen[a]=g
 c=x['config'];name=c['family'];kind=0 if name.startswith('PAIR')else 1 if name.startswith('RESET')else 2 if name.startswith('VOWEL')else 3 if name.startswith('SPACE')else 4 if name.startswith('COUNT')else 5;k=x.get('supplied');tau=x.get('tau');s=f"{x['seconds']} {2 if x.get('first_death')else 0} {kind} {c['r']}\n"+''.join(vec(c[k])for k in ('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in c['body_offsets'])+str(c['table_entries'])+'\n'+''.join(f'{a} {b}\n'for a,b in c['context_pairs'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(k is not None))+'\n'
 if k:s+=' '.join(map(str,[k['period'],k['rank'],k['multiplier'],k['power'],k['shift'],*k['offsets']]))+'\n'
 s+=str(int(tau is not None))+'\n'
 if tau is not None:s+=' '.join(map(str,tau))+'\n'
 s+='1\n'+rows(x['reference'])+str(x['min_differences'])+'\n'if x.get('reference')else'0\n'
 p=G/f'tmp/{Path(sys.argv[1]).stem}.txt';p.write_text(s);binary=G/('jf1190_solver_alt'if x.get('reference')else'jf1190_solver');os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
