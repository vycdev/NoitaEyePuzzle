"""Copy pinned puzzle consumers and apply the bounded-letter-cost extension."""
from tol1001_common import *
def main():
 for A,prefix in [(27,'fpm991'),(30,'a30fn993')]:
  (ROOT/f'scripts/tol1001_exact{A}.cpp').write_bytes((ROOT/f'scripts/{prefix}_engine.cpp').read_bytes())
 (ROOT/'scripts/tol1001_physical27.py').write_bytes((ROOT/'scripts/fpm991_physical.py').read_bytes())
 (ROOT/'scripts/tol1001_physical.py').write_bytes((ROOT/'scripts/a30fn993_physical.py').read_bytes())
 (ROOT/'scripts/tol1001_models.py').write_text((ROOT/'scripts/a30fn993_models.py').read_text().replace('from a30fn993_common import *','from tol1001_common import *'))
 (ROOT/'scripts/tol1001_nulls.py').write_text((ROOT/'scripts/fpm991_nulls.py').read_text().replace('from fpm991_common import *','from tol1001_common import *').replace('null991.dylib','null1001.dylib').replace('from tol1001_common import *','from tol1001_common import *\nfrom tol1001_source import flatten,split,validate_framing'))
 s=(ROOT/'scripts/tol1001_exact30.cpp').read_text()
 s=s.replace('int t[BB];','int t[BB],errors[BB];')
 s=s.replace('int N,A,B,base,mode,fault,limit,skip;', 'int N,A,B,base,mode,fault,limit,skip,budget,orth;')
 s=s.replace('void advance(State &s,int b,int a){', '''int classid(int a){
 if(!orth)return a;
 if(a==22)return 21; // v/w
 if(a==10)return 2;  // c/k
 if(A==30){if(a==26||a==28)return 0;if(a==27)return 14;} // a/ä/å, o/ö
 return a;
}
int cost(int expected,int actual){return fault==3?0:classid(expected)!=classid(actual);}
bool admissible(const State&s,int b,int a){return s.t[b]>=(int)crib[b].size()||s.errors[b]+cost(crib[b][s.t[b]],a)<=budget;}
void advance(State &s,int b,int a){
 if(s.t[b]<(int)crib[b].size())s.errors[b]+=cost(crib[b][s.t[b]],a);''')
 s=s.replace('if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)return;', 'if(!admissible(s,b,a))return;')
 s=s.replace('s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]==a', 'admissible(s,c,a)')
 s=s.replace('for(int b=0;b<B;b++)for(int a:crib[b]){','if(budget==0&&!orth)for(int b=0;b<B;b++)for(int a:crib[b]){')
 s=s.replace('cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip;', 'cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip>>budget>>orth;')
 # The exact-mode witness stream remains byte-identical. Tolerant records expose
 # each physical correction; callers group shared-opening coordinates for display.
 s=s.replace('cout<<"]}\\n";', '''cout<<"]";
  if(budget||orth){cout<<",\\"errors\\":[";for(int b=0;b<B;b++)cout<<(b?",":"")<<s.errors[b];cout<<"],\\"corrections\\":[";bool first=true;
   for(int b=0;b<B;b++)for(int t=0;t<(int)crib[b].size();t++)if(crib[b][t]!=s.text[b][t]){cout<<(first?"":",")<<"["<<b<<","<<t<<","<<crib[b][t]<<","<<(int)s.text[b][t]<<","<<cost(crib[b][t],s.text[b][t])<<"]";first=false;}cout<<"]";}
  cout<<"}\\n";''')
 # Capture the keyword where a capped search stopped, without altering exact output.
 s=s.replace('<<seconds()<<"}\\n";', '<<seconds();if(budget||orth){cout<<",\\"last_keyword\\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"]";}cout<<"}\\n";')
 (ROOT/'scripts/tol1001_engine.cpp').write_text(s)
 for source,binary in [('tol1001_engine.cpp','engine'),('tol1001_exact27.cpp','exact27'),('tol1001_exact30.cpp','exact30')]:
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/source),'-o',str(G/binary)],check=True,capture_output=True)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1001.dylib')],check=True,capture_output=True)
 from tol1001_models import write_table
 tables=[]
 for A in [27,30]:
  for model in ['M61_A4','M61_A1']:tables.append(dict(A=A,**write_table(model,G/'tables'/f'{A}_{model}.actions',A)))
 write(R/'BUILD1001.json',dict(engine_sha256=sha(ROOT/'scripts/tol1001_engine.cpp'),binary_sha256=sha(G/'engine'),tables=tables))
if __name__=='__main__':main()
