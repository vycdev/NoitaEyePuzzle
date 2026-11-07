"""Build a complete named-family and body-offset alias proof from the prior audit."""
from lp1180_common import *
def source():
 s=(ROOT/'scripts/lp1180_aliasaudit.cpp').read_text();s=s.replace('int main(int argc,char** argv){',r'''
int minimum_named_support=83;
bool offset_unique(Engine& en,Item a){
 Bits U=0;vector<array<int,27>> T(a.P);for(int j=0;j<a.P;j++)for(int z=0;z<27;z++){int x=en.ranks[j+a.P*a.k][(a.u*en.powers[a.e][z]+a.c)%83];T[j][z]=x;U|=Bits(1)<<x;}
 Bits full=U;for(int b=1;b<9&&full!=ALL83;b++)for(int x=0;x<83;x++)if(U>>x&1)full|=Bits(1)<<en.charts[b][x];minimum_named_support=min(minimum_named_support,pop(full));
 for(int b=0;b<5;b++)for(int d=1;d<=3;d++){
  bool contradiction=false;
  for(int j=0;j<a.P&&!contradiction;j++)for(int z=0;z<27;z++){
   int x=en.charts[b][T[j][z]],y=en.charts[b][T[(j+d)%a.P][z]];
   if(x!=y&&(U>>x&1)&&(U>>y&1)){contradiction=true;break;}
  }
  if(!contradiction)return false;
 }
 return true;
}
int main(int argc,char** argv){''')
 s=s.replace('long groups=0,candidates=0;', 'long groups=0,candidates=0,offset_failures=0,offset_checked=0;')
 s=s.replace('Item a{P,k,u,e,c};auto s=', 'Item a{P,k,u,e,c};offset_checked++;if(!offset_unique(en,a))offset_failures++;auto s=')
 s=s.replace('long collisiongroups=0,largest=0,fullgroups=0,precomplete=0;', 'long collisiongroups=0,largest=0,fullgroups=0,precomplete=0,preclasses=0;')
 s=s.replace('if(ids.size()==1){fullgroups++;continue;}', 'if(ids.size()==1){fullgroups++;preclasses++;continue;}')
 s=s.replace('for(auto& z:exact){', 'preclasses+=exact.size();for(auto& z:exact){')
 s=s.replace('out<<"{\\\"status\\\":\\\"PASS\\\",\\\"canonical_global_tuples\\\":"', 'out<<"{\\\"status\\\":\\\"PASS\\\",\\\"pre49_named_family_classes\\\":"<<preclasses<<",\\\"global_offset_checks\\\":"<<offset_checked<<",\\\"offset_nonalias_failures\\\":"<<offset_failures<<",\\\"minimum_named_support\\\":"<<minimum_named_support<<",\\\"canonical_global_tuples\\\":"')
 return s
if __name__=='__main__':
 if sys.argv[1]=='build':
  p=ROOT/'scripts/lp1180_aliasproof.cpp';p.write_text(source());os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(p),'-o',str(G/'lp1180_aliasproof')])
 else:os.execv(str(G/'lp1180_aliasproof'),[str(G/'lp1180_aliasproof'),sys.argv[1]])
