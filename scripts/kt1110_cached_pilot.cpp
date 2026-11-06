// Equivalent circuit reuse for the SAME frozen price sample, no new puzzle model.
// The baseline checker remains unchanged and is used for semantic crosschecks.
#define main kt1110_reference_main
#include "kt1110_native.cpp"
#undef main
#include <memory>
#include <stdexcept>
static vector<array<int,83>> states(const Model&M,const Packet&p){vector<Node>nodes(1);for(int j=0;j<83;j++)nodes[0].state[j]=j;vector<int>ends;for(auto [a,b]:M.edges){ends.push_back(a);ends.push_back(b);}sort(ends.begin(),ends.end());ends.erase(unique(ends.begin(),ends.end()),ends.end());int next=83;vector<array<int,83>>out;
 for(auto row:p.rows){int node=0;for(int g:row){auto it=nodes[node].children.find(g);if(it!=nodes[node].children.end()){node=it->second;continue;}out.push_back(nodes[node].state);Node child;for(int j=0;j<83;j++)child.state[j]=nodes[node].state[(j+1)%83];for(int e:ends)child.state[(e+82)%83]=next++;int ni=nodes.size();nodes[node].children[g]=ni;nodes.push_back(child);node=ni;}}
 return out;}
struct Cache{Model&M;const Packet&p;long long last=-1;unique_ptr<Domain>base,work;vector<array<int,83>>readstate;
 Cache(Model&m,const Packet&packet):M(m),p(packet){}
 Cert call(long long edgeid){array<Bits,83>names;Cert z=tierA(M,p,&names);if(z.tier)return z;if(!matching(names,83,false)){z.tier=4;return z;}
 if(last!=edgeid){base=make_unique<Domain>(M,p);readstate=states(M,p);if(base->obs.size()!=readstate.size())throw runtime_error("Cache source-node count mismatch");for(int i=0;i<(int)readstate.size();i++)for(int a=0;a<27;a++)if(base->obs[i].refs[a]!=readstate[i][M.bank[a]])throw runtime_error("Cache origin-reference mismatch");work=make_unique<Domain>(*base);last=edgeid;}
 work->v=base->v;work->names=base->names;work->obs=base->obs;work->rounds=0;
 for(int i=0;i<(int)readstate.size();i++)for(int a=0;a<27;a++)work->obs[i].refs[a]=readstate[i][M.bank[a]];
 return work->solve();}
};
static bool equal(const Cert&a,const Cert&b){return a.tier==b.tier&&a.g==b.g&&a.b1==b.b1&&a.t1==b.t1&&a.b2==b.b2&&a.t2==b.t2&&a.n1==b.n1&&a.n2==b.n2&&a.rounds==b.rounds&&a.sum==b.sum;}
int main(int argc,char**argv){if(argc!=9){cerr<<"packet edgefile phase output summary limit_seconds sample_count resume_index\n";return 2;}ifstream pp(argv[1]),ee(argv[2]);Packet p=load(pp);vector<vector<pair<int,int>>>edges;int a,b,c,d;while(ee>>a>>b>>c>>d)edges.push_back({{a,b},{c,d}});long long N=edges.size()*6806LL,S=stoll(argv[7]),phase=stoll(argv[3]),startix=stoll(argv[8]);int limit=stoi(argv[6]);Model M;Cache cache(M,p);
 auto setup=[&](long long j){long long id=(phase+(j*N)/S)%N;long long ei=id/6806,bank=id%6806;M.m=bank/83+1;M.s=bank%83;M.edges=edges[ei];M.init();return pair<long long,long long>(id,ei);};
 double baseline_seconds=0,cached_seconds=0;int validated=0;
 for(long long j=startix;j<min(S,startix+1000);j++){auto [id,ei]=setup(j);auto t=chrono::steady_clock::now();Cert expected=check(M,p,2);baseline_seconds+=chrono::duration<double>(chrono::steady_clock::now()-t).count();t=chrono::steady_clock::now();Cert got=cache.call(ei);cached_seconds+=chrono::duration<double>(chrono::steady_clock::now()-t).count();if(!equal(expected,got))throw runtime_error("Cache versus frozen checker certificate mismatch at sample index "+to_string(j));validated++;}
 cerr<<"cache validation "<<validated<<" baseline "<<baseline_seconds<<" cached "<<cached_seconds<<'\n';
 ofstream out(argv[4],startix?ios::binary|ios::app:ios::binary);long long counts[5]={},done=startix;auto start=chrono::steady_clock::now();
 for(long long j=startix;j<S;j++){if(j%1000==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=limit)break;auto[id,ei]=setup(j);Cert z=cache.call(ei);counts[z.tier]++;uint64_t word=(uint64_t(id)<<3)|z.tier;out.write(reinterpret_cast<char*>(&word),8);done=j+1;if(done%100000==0)cerr<<"sampled "<<done<<"/"<<S<<" continuation seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';}
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();ofstream sum(argv[5]);sum<<"{\"N\":"<<N<<",\"S\":"<<S<<",\"start_index\":"<<startix<<",\"completed_to\":"<<done<<",\"seconds\":"<<elapsed<<",\"counts\":[";for(int i=0;i<5;i++)sum<<(i?",":"")<<counts[i];sum<<"],\"complete\":"<<(done==S?"true":"false")<<",\"cache_validation_calls\":"<<validated<<",\"baseline_validation_seconds\":"<<baseline_seconds<<",\"cached_validation_seconds\":"<<cached_seconds<<"}\n";return 0;}
