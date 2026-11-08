"""Create an owned variant of the preserved native puzzle engine."""
from hv1201_common import *
a=(ROOT/'scripts/pm1196_afhost.cpp').read_text().replace('27','30');(ROOT/'scripts/hv1201_afhost.cpp').write_text('// Derived from preserved pm1196_afhost.cpp; storage enlarged for A30.\n'+a)
s=(ROOT/'scripts/pm1196_baseline.cpp').read_text().replace('pm1196_afhost.cpp','hv1201_afhost.cpp').replace('27','30')
s=s.replace('int A=30;bool enumerate','int A=27;bool carry=false;bool enumerate')
s=s.replace('memcpy(s.data()+35','memcpy(s.data()+38')
s=s.replace('int cr=known(b,t),pv=t?known(b,t-1):-1;', 'int cr=known(b,t),pv=t?known(b,t-1):(carry&&b?known(b-1,(int)ct[b-1].size()-1):-1);bool hasprev=t||(carry&&b);')
s=s.replace('int vs=!t?1:', 'int vs=!hasprev?1:')
s=s.replace('int g=ct[b][t];unsigned pd=t?', 'int g=ct[b][t];bool hasprev=t||(carry&&b);unsigned pd=hasprev?')
s=s.replace('bool avail=!t?v==0:false;', 'bool avail=!hasprev?v==0:false;').replace('if(t)for(unsigned pp=pd;', 'if(hasprev)for(unsigned pp=pd;').replace('if(!t){current=ca[0];', 'if(!hasprev){current=ca[0];')
s=s.replace('int g=ct[b][t],vs=t?td[prev]:1;', 'int g=ct[b][t];bool hasprev=t||(carry&&b);int vs=hasprev?td[prev]:1;').replace('if(t)nt[prev]=1<<v;', 'if(hasprev)nt[prev]=1<<v;')
s=s.replace('cells[idx+1].second? a:-1;', '(cells[idx+1].second||carry)? a:-1;')
s=s.replace('in>>seconds>>fd>>en.r;', 'in>>seconds>>fd>>en.r>>en.A>>en.carry;')
(ROOT/'scripts/hv1201_solver.cpp').write_text('// Derived from preserved pm1196_baseline.cpp; HOSTVAR one-letter puzzle clock.\n'+s)
if __name__=='__main__':
 from hv1201_harness import child
 m=child(['/usr/bin/clang++','-O2','-std=c++17','scripts/hv1201_solver.cpp','-o',G/'solver'],120,'build_variant',native=True);assert m['reason']=='EXIT'
 write(R/'NATIVE_LINEAGE1201.json',dict(base_sources=[pin('scripts/pm1196_afhost.cpp'),pin('scripts/pm1196_baseline.cpp')],owned_sources=[pin('scripts/hv1201_afhost.cpp'),pin('scripts/hv1201_solver.cpp')],binary=pin(G/'solver'),changes='Storage30, alphabet mask26/27/30, optional cross-body predecessor; RTL handled by reversible input/output adapter.'))
