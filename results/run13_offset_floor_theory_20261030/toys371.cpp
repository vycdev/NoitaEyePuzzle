// Exhaustive finite common-word probabilities and complete conjugacy classes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <vector>
using namespace std;using Perm=array<int,8>;
struct Key{int n,a;bool lf;Perm read;array<Perm,3>u,inv;int spare;};
struct Phys{Perm d;array<int,3>h;int last;};
struct Rel{Perm d;array<int,3>hl,hr;int vl,vr;};
mt19937 gen(371000001);uint64_t physical_nodes=0,relative_nodes=0,word_mass=0,ticks=0,conjugacy_checks=0;
Perm identity(){Perm p; iota(p.begin(),p.end(),0);return p;}
int site(const Key&k,array<int,3>h,int a){return k.read[k.lf?((h[0]+h[1]+h[2]-a)%k.a+k.a)%k.a:a];}
pair<Phys,int> step(const Key&k,Phys x,int a){int s=site(k,x.h,a);if(x.d[s]==x.last)s=k.spare;int c=x.d[s];Phys z=x;for(int i=0;i<k.n;i++)z.d[i]=x.d[k.u[a][i]];z.last=c;z.h={x.h[1],x.h[2],a};return {z,c};}
pair<Rel,bool> advance(const Key&k,Rel x,int a){int sl=site(k,x.hl,a),sr=site(k,x.hr,a);int l=sl==x.vl?k.spare:sl;int j=x.d[sr]==x.vr?x.d[k.spare]:x.d[sr];Rel z=x;for(int i=0;i<k.n;i++)z.d[i]=k.inv[a][x.d[k.u[a][i]]];z.vl=k.inv[a][l];z.vr=k.inv[a][j];z.hl={x.hl[1],x.hl[2],a};z.hr={x.hr[1],x.hr[2],a};return {z,l==j};}
uint64_t brute(const Key&k,Phys l,Phys r,int rem){physical_nodes++;if(!rem)return 1;uint64_t c=0;for(int a=0;a<k.a;a++){auto x=step(k,l,a),y=step(k,r,a);if(x.second==y.second)c+=brute(k,x.first,y.first,rem-1);}return c;}
uint64_t formula(const Key&k,Rel x,int rem){relative_nodes++;if(!rem)return 1;uint64_t c=0;for(int a=0;a<k.a;a++){auto z=advance(k,x,a);if(z.second)c+=formula(k,z.first,rem-1);}return c;}
uint64_t power(int a,int b){uint64_t z=1;while(b--)z*=a;return z;}
vector<int> cyclic(Perm p,int n){vector<int>z;array<bool,8>s{};for(int i=0;i<n;i++)if(!s[i]){int j=i,c=0;do{s[j]=true;c++;j=p[j];}while(j!=i);z.push_back(c);}sort(z.begin(),z.end());return z;}
uint64_t fall(int a,int m){uint64_t x=1;if(m>a)return 0;for(int i=0;i<m;i++)x*=a-i;return x;}
int main(){int cases=0,positive=0;cout<<"{\"cases\":[";bool first=true;
 for(int n=5;n<=8;n++)for(int a=2;a<=3;a++)for(int lf=0;lf<2;lf++)for(int seed=0;seed<16;seed++){
  Key k{n,a,bool(lf),identity(),{}, {},a};shuffle(k.read.begin(),k.read.begin()+n,gen);k.spare=0;while(find(k.read.begin(),k.read.begin()+a,k.spare)!=k.read.begin()+a)k.spare++;
  for(int b=0;b<a;b++){k.u[b]=identity();shuffle(k.u[b].begin(),k.u[b].begin()+n,gen);for(int i=0;i<n;i++)k.inv[b][k.u[b][i]]=i;}
  Phys l{identity(),{int(gen()%a),int(gen()%a),int(gen()%a)},int(gen()%(n+1))-1};shuffle(l.d.begin(),l.d.begin()+n,gen);Phys r=l;shuffle(r.d.begin(),r.d.begin()+n,gen);if(seed%3==0){r.d=l.d;swap(r.d[0],r.d[1]);}if(seed%4==0)r.h={int(gen()%a),int(gen()%a),int(gen()%a)};if(seed%5==0)r.last=int(gen()%(n+1))-1;
  Perm inv=identity();for(int i=0;i<n;i++)inv[l.d[i]]=i;Rel x{identity(),l.h,r.h,l.last<0?-1:inv[l.last],r.last<0?-1:inv[r.last]};for(int i=0;i<n;i++)x.d[i]=inv[r.d[i]];
  auto b=brute(k,l,r,13),f=formula(k,x,13);if(b!=f){cerr<<"THEORY_MISMATCH transfer N="<<n<<" A="<<a<<" lf="<<lf<<" seed="<<seed<<" physical="<<b<<" formula="<<f<<endl;return 2;}positive+=b>0;cases++;word_mass+=power(a,13);
  // Exact random-conjugacy formula: every permutation at N<=8; group by
  // full cycle type, rather than pretending independent observations.
  vector<int>w(16),outs;for(auto &v:w)v=gen()%a;Phys ll=l;for(auto v:w){auto t=step(k,ll,v);ll=t.first;outs.push_back(t.second);}vector<int>uniq=outs;uniq.resize(13);sort(uniq.begin(),uniq.end());uniq.erase(unique(uniq.begin(),uniq.end()),uniq.end());int m=uniq.size();
  struct Cell{uint64_t den=0,all13=0,any13=0,pred=0;int fixed=0;};map<vector<int>,Cell> cells;Perm sigma=identity();
  do{Phys rr=l;for(int i=0;i<n;i++)rr.d[i]=sigma[l.d[i]];rr.last=l.last<0?-1:sigma[l.last];Phys left=l;int run=0;bool all=true,any=false,pred=false;for(int t=0;t<16;t++){auto q=step(k,left,w[t]),z=step(k,rr,w[t]);left=q.first;rr=z.first;if(z.second!=sigma[q.second]){cerr<<"THEORY_MISMATCH covariance"<<endl;return 3;}bool eq=q.second==z.second;all&=t>=13||eq;run=eq?run+1:0;any|=run>=13;ticks++;}for(int s=0;s<=3;s++){bool ok=true;for(int t=s;t<s+13;t++)ok&=sigma[outs[t]]==outs[t];pred|=ok;}auto &c=cells[cyclic(sigma,n)];c.den++;c.all13+=all;c.any13+=any;c.pred+=pred;c.fixed=0;for(int i=0;i<n;i++)c.fixed+=sigma[i]==i;conjugacy_checks++;
  }while(next_permutation(sigma.begin(),sigma.begin()+n));
  for(auto &[cy,c]:cells)if(c.any13!=c.pred||c.all13*fall(n,m)!=c.den*fall(c.fixed,m)){cerr<<"THEORY_MISMATCH falling/union"<<endl;return 4;}
  if(!first)cout<<",";first=false;cout<<"{\"N\":"<<n<<",\"A\":"<<a<<",\"reader\":\""<<(lf?"LF4":"K0")<<"\",\"boundary\":"<<seed<<",\"numerator\":"<<f<<",\"denominator\":"<<power(a,13)<<",\"conjugacy_classes\":"<<cells.size()<<",\"distinct_first13\":"<<m<<"}";
 }
 cout<<"],\"mismatches\":0,\"transfer_cases\":"<<cases<<",\"positive_transfer_cases\":"<<positive<<",\"word_probability_mass_covered\":"<<word_mass<<",\"physical_prefix_nodes\":"<<physical_nodes<<",\"relative_prefix_nodes\":"<<relative_nodes<<",\"conjugacy_permutations\":"<<conjugacy_checks<<",\"covariance_ticks\":"<<ticks<<"}\n";
}
