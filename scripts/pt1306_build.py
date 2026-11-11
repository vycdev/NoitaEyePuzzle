"""Build a task-owned native supplied-key Noita calibration program."""
from pt1306_common import *

def run():
    s=(ROOT/'scripts/pq1274_native.cpp').read_text().split('int main(')[0]
    s=s.replace('// POSTDIVTEXT1274:', '// PDTIES1306:').replace('int s=law==2?4:8;', 'int s=law==2?4:law==3?8:16;')
    extra=r'''
constexpr int B=16;
vector<vector<int>> projection; vector<int> edits; int cls[9][M],anchor[9][M];
pair<int,int> cell(int k){for(int b=0;b<9;++b){if(k<lens[b])return {b,k};k-=lens[b];}assert(false);return {0,0};}
void geometry(const string&file){ifstream f(file);int ng;f>>ng;for(int g=0;g<ng;++g){int n;f>>n;vector<int>v(n);for(int&x:v)f>>x;projection.push_back(v);}int ne;f>>ne;edits.resize(ne);for(int&x:edits)f>>x;for(int b=0;b<9;++b)for(int t=0;t<lens[b];++t)f>>cls[b][t]>>anchor[b][t];assert(f.good());}
Text packet_source(const vector<int>&corp,uint64_t seed,int model){auto p=source(corp,seed,model);auto original=p;for(auto&v:projection){auto [i,t]=cell(v[0]);int a=original[i][t];for(int k:v){auto [j,u]=cell(k);p[j][u]=a;}}RNG r{seed+3000000000000ULL};for(int k:edits){auto [b,t]=cell(k);int a=r.below(A-1);p[b][t]=a+(a>=p[b][t]);}return p;}
int runbin(int n){return n==1?0:n==2?1:n<=4?2:3;}
int distbin(int d){return d<=4?0:d<16?1:d<32?2:3;}
int posbin(int t){return t<32?0:t<64?1:2;}
using Counts=array<array<uint16_t,2>,B>;
struct Tot {uint64_t e=0,h=0,ee=0,hh=0,eh=0,nonzero=0;void add(int x,int y){e+=x;h+=y;ee+=x*x;hh+=y*y;eh+=x*y;nonzero+=x>0;}};
Counts measure(const Text&c,const Text&p,uint64_t hist[4][M][2]){Counts out{};for(auto v:pairs){int end=min(lens[v.i],lens[v.j]);for(int t=v.l;t<end;){if(c[v.i][t]!=c[v.j][t]){++t;continue;}int last=t+1;while(last<end&&c[v.i][last]==c[v.j][last])++last;int rn=last-t;for(int u=t;u<last;++u){int h=p[v.i][u]==p[v.j][u];out[14][0]++;out[14][1]+=h;bool tied=cls[v.i][u]==cls[v.j][u];if(tied){assert(h);out[15][0]++;out[15][1]+=h;continue;}int an=anchor[v.i][u]||anchor[v.j][u];int bins[]={0,1+runbin(rn),5+distbin(u-v.l),9+posbin(u),12+an};for(int z:bins){out[z][0]++;out[z][1]+=h;}int values[]={rn,u-v.l,u,an};for(int k=0;k<4;++k)hist[k][values[k]][h]++;}t=last;}}return out;}
int main(int argc,char**argv){assert(argc==11);init();string corpfile=argv[1],prefix=argv[2];int law=stoi(argv[3]),lang=stoi(argv[4]),model=stoi(argv[5]),phase=stoi(argv[6]),count=stoi(argv[7]),start=stoi(argv[8]);geometry(argv[9]);bool verbose=stoi(argv[10]);ifstream f(corpfile);vector<int>corp[2];int v,book=0;while(f>>v){if(v<0)book=1;else corp[book].push_back(v);}assert(corp[0].size()>M+1&&corp[1].size()>M+1);ofstream binary(prefix+".bin",ios::binary);array<Tot,B>tot{};uint64_t hist[4][M][2]={};
 for(int k=start;k<start+count;++k){uint64_t ss=1306000000000ULL+uint64_t(phase)*10000000000ULL+uint64_t(lang)*1000000000ULL+uint64_t(model)*100000000ULL+k,ks=ss+uint64_t(law+1)*1000000000000ULL;auto p=packet_source(corp[k%2],ss,model);Row deck;Moves u;key(law,ks,deck,u);auto c=encode(p,deck,u);for(auto v:pairs){int n=0;while(n<min(lens[v.i],lens[v.j])&&c[v.i][n]==c[v.j][n])++n;assert(n==v.l);}auto row=measure(c,p,hist);for(int b=0;b<B;++b)tot[b].add(row[b][0],row[b][1]);binary.write(reinterpret_cast<const char*>(row.data()),sizeof(row));if(k<start+2||verbose)sample(prefix+"_sample"+to_string(k)+".json",ss,ks,law,p,deck,u,c);}
 ofstream o(prefix+"_aggregate.json");o<<"{\"N\":"<<count<<",\"bins\":[";for(int b=0;b<B;++b){if(b)o<<',';auto z=tot[b];o<<'['<<z.e<<','<<z.h<<','<<z.ee<<','<<z.hh<<','<<z.eh<<','<<z.nonzero<<']';}o<<"],\"hist\":[";for(int k=0;k<4;++k){if(k)o<<',';o<<'[';for(int x=0;x<M;++x){if(x)o<<',';o<<'['<<hist[k][x][0]<<','<<hist[k][x][1]<<']';}o<<']';}o<<"]}\n";}
'''
    (ROOT/'scripts/pt1306_native.cpp').write_text(s+extra)
    clock('native_compile_before')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/pt1306_native.cpp'),'-o',str(G/'native')],check=True,timeout=60)
    dump('NATIVE_BUILD',dict(native=pin(G/'native'),source=pin(ROOT/'scripts/pt1306_native.cpp'),predecessor=pin(ROOT/'scripts/pq1274_native.cpp'),changes='Frozen1274 sampler plus W16, exact1279 full-class projection and repaired cells, all-tail feature counters. No Eye ciphertext passed to native; only public class geometry.'))
    clock('native_compile_checkpoint')
if __name__=='__main__':run()
