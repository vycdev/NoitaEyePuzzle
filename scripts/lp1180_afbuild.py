"""Build the affine puzzle decoder from the pinned Hall-enumeration source."""
from lp1180_common import *
def source():
 src=(ROOT/'scripts/pw1176_solver.cpp').read_text();src=src[:src.index('int main(')]
 src=src.replace('struct Key{int P=13,k=0,u=1,e=5;', 'struct Key{int P=13,k=0,u=1,e=5,c=0;')
 src=src.replace('vector<int> periods,us,es;', 'vector<int> periods,ks,us,es,cs;')
 src=src.replace('key.u*powers[key.e][a]%83', '(key.u*powers[key.e][a]+key.c)%83')
 src=src.replace('for(int P:pp)for(int k=(supplied?held.k:0);k<(supplied?held.k+1:16);k++)for(int u:uu)for(int e:ee){', 'for(int P:pp)for(int k:(supplied?vector<int>{held.k}:ks))for(int u:uu)for(int e:ee)for(int c:(supplied?vector<int>{held.c}:cs)){')
 src=src.replace('key.e=e;preSeen.fill', 'key.e=e;key.c=c;preSeen.fill')
 src=src.replace('<<a.key.e<<",\\\"offsets\\\":"', '<<a.key.e<<",\\\"shift\\\":"<<a.key.c<<",\\\"offsets\\\":"')
 # Administrative correction if source formatting changes: assert new field is serialized.
 assert '\\"shift\\"' in src
 # Exact Hall matching with singleton locks, counting order and free-name completion.
 a=src.index(' bool match(');b=src.index(' const array<int,27>& table',a)
 src=src[:a]+r"""
 bool match(const Dom& d,array<int,83>& q){
  array<int,83> own;own.fill(-1);q.fill(-1);Bits used=0;array<int,84> count{},start{};array<int,83> order{},size{};
  for(int g=0;g<83;g++){int n=pop(d[g]);if(!n)return false;size[g]=n;if(n==1){int x=low(d[g]);if(own[x]>=0)return false;own[x]=g;q[g]=x;used|=Bits(1)<<x;}else if(n<83)count[n]++;}
  int m=0;for(int n=2;n<83;n++){start[n]=m;m+=count[n];}auto cursor=start;
  for(int g=0;g<83;g++)if(size[g]>1&&size[g]<83)order[cursor[size[g]]++]=g;
  function<bool(int,Bits&)> aug=[&](int g,Bits& seen){Bits bits=d[g]&~seen;while(bits){int x=low(bits);bits&=bits-1;seen|=Bits(1)<<x;if(own[x]>=0&&size[own[x]]==1)continue;if(own[x]<0||aug(own[x],seen)){own[x]=g;q[g]=x;return true;}}return false;};
  for(int i=0;i<m;i++){int g=order[i];Bits free=d[g]&~used;if(free){int x=low(free);used|=Bits(1)<<x;own[x]=g;q[g]=x;}else{Bits seen=0;if(!aug(g,seen))return false;used=0;for(int x=0;x<83;x++)if(own[x]>=0)used|=Bits(1)<<x;}}
  Bits free=ALL83&~used;for(int g=0;g<83;g++)if(size[g]==83){if(!free)return false;int x=low(free);free&=free-1;own[x]=g;q[g]=x;}return true;
 }
"""+src[b:]
 src=src.replace('};\nvector<int> readvec',r"""
 Answer frontier(const vector<vector<int>>& data,const vector<vector<int>>& cr,int& best,Answer& witness){
  auto slice=[](const vector<vector<int>>& v,int n){vector<vector<int>> out;for(auto& row:v){if(n<=0)break;int z=min(n,(int)row.size());out.emplace_back(row.begin(),row.begin()+z);n-=z;}return out;};
  auto trial=[&](int h){
   ct=slice(data,h);crib=slice(cr,h);key.o.fill(0);Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
   Answer a;for(int b=0;b<(int)ct.size();b++)if(!apply(d,b,0,min(49,(int)ct[b].size())))return a;
   array<int,83> q;if(!match(d,q))return a;if(!visit(0,d,a))return a;
   a.status=1;a.pt=ct;key=a.key;for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++){const auto& T=table(b,t);int x=a.q[ct[b][t]];a.pt[b][t]=find(T.begin(),T.end(),x)-T.begin();}return a;
  };
  int n=0;for(auto& row:data)n+=row.size();Answer result;nodes=globals=0;
  try{
   for(int P:periods)for(int k:ks)for(int u:us)for(int e:es)for(int c:cs){
    if((++globals&127)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;preSeen.fill(false);for(auto& v:postSeen)v.fill(false);
    auto a=trial(best+1);if(a.status!=1)continue;best++;witness=a;
    int lo=best,hi=n+1;while(hi-lo>1){int h=(lo+hi)/2;auto b=trial(h);if(b.status==1){lo=h;best=h;witness=b;}else hi=h;}
    if(best==n){result=witness;result.nodes=nodes;result.globals=globals;return result;}
   }
  }catch(runtime_error&){result.status=2;}result.nodes=nodes;result.globals=globals;return result;
 }
};
vector<int> readvec""")
 src+='''
int main(int argc,char** argv){
 if(argc!=3)return 2;if(string(argv[1])=="--selftest")return selftest(argv[2]);ifstream in(argv[1]);Engine en;double seconds;int fd;in>>en.name>>seconds>>fd;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto& o:en.offsets)o=readvec(in);auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int& o:en.held.o)in>>o;}if(!in)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));en.init();Answer a,last;int n=0;for(auto& r:data)n+=(int)r.size();int lo=0,hi=n;vector<tuple<int,int>> trace;long pn=0;
 if(fd&&!en.supplied){a=en.frontier(data,crib,lo,last);if(a.status==0)hi=lo+1;}
 else {a=en.decode(data,crib);if(a.status==0&&fd)while(hi-lo>1){int h=(hi+lo)/2;Answer r=en.decode(cut(data,h),cut(crib,h));pn+=r.nodes;trace.emplace_back(h,r.status);if(r.status==1){lo=h;last=r;}else if(r.status==0)hi=h;else break;}}
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();ofstream out(argv[2]);out.precision(15);out<<"{\\\"status\\\":\\\""<<(a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED")<<"\\\",\\\"complete\\\":"<<(a.status==2?"false":"true")<<",\\\"seconds\\\":"<<elapsed<<",\\\"nodes\\\":"<<a.nodes<<",\\\"prefix_nodes\\\":"<<pn<<",\\\"global_settings\\\":"<<a.globals<<",\\\"solved_horizon\\\":"<<(a.status==1?n:lo);
 if(a.status==1){out<<",\\\"exact_reencryption\\\":true,";witnessjson(out,a);}
 if(a.status==0&&fd){out<<",\\\"first_death_cell\\\":";if(hi-lo==1)out<<hi;else out<<"null";out<<",\\\"first_death_bracket\\\":["<<lo+1<<','<<hi<<"],\\\"first_death_trace\\\":[";bool first=true;for(auto [h,s]:trace){if(!first)out<<',';first=false;out<<"{\\\"horizon\\\":"<<h<<",\\\"status\\\":\\\""<<(s==1?"SAT":s==0?"UNSAT":"CAPPED")<<"\\\"}";}out<<']';if(last.status==1){out<<",\\\"prefix_witness\\\":{";witnessjson(out,last);out<<'}';}}
 out<<"}\\n";return 0;
}
'''
 return src
if __name__=='__main__':
 p=ROOT/'scripts/lp1180_affine.cpp';p.write_text(source());os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(p),'-o',str(G/'lp1180_affine')])
