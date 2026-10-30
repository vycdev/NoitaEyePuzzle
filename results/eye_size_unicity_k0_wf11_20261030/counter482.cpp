// Step482. Exact complete-action K0 transducer and independent physical oracle.
// The support and D<-D U convention are the unchanged step388/402 definitions.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using P=std::array<int,6>; using Key=uint64_t;
int N,A; P ID;
int parity(P p){int z=0;for(int i=0;i<N;i++)for(int j=i+1;j<N;j++)z^=p[i]>p[j];return z;}
Key pack(const std::vector<int>&r,const std::vector<P>&u){Key z=0;int b=0;for(int x:r){z|=Key(x)<<b;b+=3;}for(auto p:u)for(int i=0;i<N;i++){z|=Key(p[i])<<b;b+=3;}return z;}
void unpack(Key z,std::vector<int>&r,std::vector<P>&u){for(int &x:r){x=z&7;z>>=3;}for(auto &p:u)for(int i=0;i<N;i++){p[i]=z&7;z>>=3;}}
P conjugate(P p,P g){P q=ID;for(int i=0;i<N;i++)q[g[i]]=g[p[i]];return q;}
// Separate fixed-key physical deck machine: no normalized-state transitions.
std::string physical(Key k){std::vector<int>r(A);std::vector<P>u(A);unpack(k,r,u);
 std::vector<P>d(1,ID);std::map<P,int>lookup{{ID,0}};std::vector<std::array<int,3>>next,outs;
 for(size_t j=0;j<d.size();j++){std::array<int,3>v{},o{};for(int a=0;a<A;a++){o[a]=d[j][r[a]];P e=ID;for(int x=0;x<N;x++)e[x]=d[j][u[a][x]];auto [it,fresh]=lookup.emplace(e,d.size());if(fresh)d.push_back(e);v[a]=it->second;}next.push_back(v);outs.push_back(o);}
 std::vector<int>c(d.size(),0),nc(d.size());size_t old=1;
 for(;;){std::map<std::array<int,6>,int>m;for(size_t i=0;i<d.size();i++){std::array<int,6>s{};for(int a=0;a<A;a++){s[a]=outs[i][a];s[3+a]=c[next[i][a]];}nc[i]=m.emplace(s,m.size()).first->second;}c.swap(nc);if(m.size()==old)break;old=m.size();}
 std::vector<int>rep(old),ids(old,-1),queue(1,c[0]);for(size_t i=0;i<d.size();i++)rep[c[i]]=i;ids[c[0]]=0;std::string result;
 for(size_t j=0;j<queue.size();j++){int x=rep[queue[j]];for(int a=0;a<A;a++){int y=c[next[x][a]];if(ids[y]<0){ids[y]=queue.size();queue.push_back(y);}result.push_back(char(outs[x][a]));uint32_t z=ids[y];result.append((char*)&z,4);}}
 return result;
}
int main(int argc,char**argv){if(argc!=4)throw std::runtime_error("N A outputprefix");N=std::stoi(argv[1]);A=std::stoi(argv[2]);std::string prefix=argv[3];if(N>5||A>3||N<=A)throw std::runtime_error("domain");auto start=std::chrono::steady_clock::now();auto elapsed=[&](){return std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();};std::iota(ID.begin(),ID.end(),0);
 std::vector<P>perms;P p=ID;do{perms.push_back(p);}while(std::next_permutation(p.begin(),p.begin()+N));
 std::vector<Key>keys;std::vector<int>r(A);std::vector<P>u(A);
 std::function<void(int)>readers=[&](int a){if(a<A){for(int x=0;x<N;x++)if(std::find(r.begin(),r.begin()+a,x)==r.begin()+a){r[a]=x;readers(a+1);}return;}std::vector<P>legal[3][2];for(auto p:perms)for(int a=0;a<A;a++){bool ok=true;for(int b=0;b<A;b++)ok&=p[r[b]]!=r[a];if(ok)legal[a][parity(p)].push_back(p);}for(int b=0;b<2;b++){std::function<void(int)>actions=[&](int a){if(a==A){keys.push_back(pack(r,u));return;}for(auto p:legal[a][b]){u[a]=p;actions(a+1);}};actions(0);}};readers(0);std::sort(keys.begin(),keys.end());
 std::cerr<<"keys "<<keys.size()<<" seconds "<<elapsed()<<std::endl;
 auto find=[&](Key k){auto it=std::lower_bound(keys.begin(),keys.end(),k);if(it==keys.end()||*it!=k)throw std::runtime_error("closure");return uint32_t(it-keys.begin());};
 std::vector<std::array<uint32_t,3>>delta(keys.size());for(size_t i=0;i<keys.size();i++){unpack(keys[i],r,u);for(int a=0;a<A;a++){P g=u[a];auto nr=r;auto nu=u;for(int&x:nr)x=g[x];for(auto &v:nu)v=conjugate(v,g);delta[i][a]=find(pack(nr,nu));}}
 std::vector<uint32_t>color(keys.size(),0),nc(keys.size()),order(keys.size());std::iota(order.begin(),order.end(),0);uint32_t classes=1;int rounds=0;std::vector<std::array<uint32_t,6>>sigs(keys.size());
 for(;;){for(size_t i=0;i<keys.size();i++){Key z=keys[i];sigs[i].fill(0);for(int a=0;a<A;a++){sigs[i][a]=z&7;z>>=3;sigs[i][3+a]=color[delta[i][a]];}}std::sort(order.begin(),order.end(),[&](auto x,auto y){return sigs[x]<sigs[y];});uint32_t count=1;nc[order[0]]=0;for(size_t j=1;j<order.size();j++){count+=sigs[order[j]]!=sigs[order[j-1]];nc[order[j]]=count-1;}color.swap(nc);rounds++;std::cerr<<"refine "<<rounds<<" "<<count<<" seconds "<<elapsed()<<std::endl;if(count==classes)break;classes=count;}
 std::vector<int>sizes(classes,0);std::vector<uint32_t>reps(classes);for(size_t i=0;i<keys.size();i++){sizes[color[i]]++;reps[color[i]]=i;}
 std::vector<uint32_t>sample;if(keys.size()<2000){sample.resize(keys.size());std::iota(sample.begin(),sample.end(),0);}else{std::mt19937 gen(482000001+N*10+A);for(int j=0;j<128;j++)sample.push_back(gen()%keys.size());int duplicate=0;for(size_t i=0;i<keys.size()&&duplicate<128;i++)if(sizes[color[i]]>1){sample.push_back(i);duplicate++;}std::sort(sample.begin(),sample.end());sample.erase(std::unique(sample.begin(),sample.end()),sample.end());}
 std::map<std::string,uint32_t>oracle;std::map<uint32_t,std::string>reverse;for(auto i:sample){auto s=physical(keys[i]);auto [it,b]=oracle.emplace(s,color[i]);if(!b&&it->second!=color[i])throw std::runtime_error("physical merge mismatch");auto[it2,b2]=reverse.emplace(color[i],s);if(!b2&&it2->second!=s)throw std::runtime_error("physical split mismatch");}
 std::ofstream bin(prefix+".bin",std::ios::binary);uint32_t head[4]={(uint32_t)N,(uint32_t)A,(uint32_t)keys.size(),classes};bin.write((char*)head,16);bin.write((char*)keys.data(),keys.size()*8);bin.write((char*)color.data(),color.size()*4);for(auto row:delta)bin.write((char*)row.data(),A*4);bin.close();
 std::ofstream out(prefix+".json");out<<"{\"family\":\"K0\",\"N\":"<<N<<",\"A\":"<<A<<",\"coordinate_keys\":"<<keys.size()<<",\"K_eff\":"<<classes<<",\"refinement_rounds\":"<<rounds<<",\"physical_sample\":"<<sample.size()<<",\"physical_distinct_maps\":"<<oracle.size()<<",\"automaton_sample_classes\":"<<reverse.size()<<",\"physical_full_census\":"<<(sample.size()==keys.size()?"true":"false")<<",\"control\":true,\"seconds\":"<<elapsed()<<"}\n";
}
