// READERBR1318 synthetic puzzle search: exact per-letter reader best response.
// A projected path is never a certificate; all moves retain the no-double law.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <initializer_list>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
struct Key { vector<int> q,r; vector<vector<int>> t; };
bool unknownreaders=false;
long long reader_attempts=0,reader_legal=0,reader_accepted=0;
struct Eval { double score=0,lm=0; int valid=0,known=0; vector<vector<int>> text; };
int n,a,m; vector<int> rs,lookup; vector<vector<int>> ct,crib; vector<double> lp;
mt19937_64 rng;
int ri(int k){return int(rng()%k);}
double uniform(){return (rng()+.5)/(double(numeric_limits<uint64_t>::max())+1.);}
bool rowlegal(const vector<int>&p,int j,const vector<int>&bank){
 for(int r:bank)if((p[r]+1)%n==bank[j])return false;
 return true;
}
vector<int> randomrow(int j,const vector<int>&bank){
 vector<int> p(n);
 do{
  iota(p.begin(),p.end(),0);
  if(j){int u=ri(n),v=ri(n-1);if(v>=u)++v;swap(p[u],p[v]);u=ri(n);v=ri(n-1);if(v>=u)++v;swap(p[u],p[v]);}
 }while(!rowlegal(p,j,bank));
 return p;
}
extern bool clampnames;extern vector<int> suppliednames;
Key randomkey(){
 Key k;k.r=rs;k.q.resize(n);iota(k.q.begin(),k.q.end(),0);shuffle(k.q.begin(),k.q.end(),rng);
 for(int j=0;j<a;++j)k.t.push_back(randomrow(j,k.r));if(clampnames)k.q=suppliednames;return k;
}
double letterlp(const vector<int>&s,int x){
 int order=min(4,int(s.size())+1),ix=0,off=0,z=27;
 for(int i=1;i<order;++i){off+=z;z*=27;}
 for(int i=int(s.size())-order+1;i<int(s.size());++i)ix=ix*27+s[i];
 return lp[off+ix*27+x];
}
Eval evaluate(const Key& k,bool retain=false){
 vector<int> banklookup(n,-1);for(int j=0;j<a;++j)banklookup[k.r[j]]=j;
 vector<vector<int>> push(a,vector<int>(n));
 for(int j=0;j<a;++j)for(int r=0;r<n;++r)push[j][(k.t[j][r]+1)%n]=r;
 vector<int> reset(n);for(int i=0;i<n;++i)reset[k.q[i]]=i;
 Eval e;
 for(int b=0;b<m;++b){
  vector<int> pos=reset,text; text.reserve(ct[b].size());
  for(int t=0;t<int(ct[b].size());++t){
   int r=pos[ct[b][t]],x=banklookup[r],forced=crib[b][t];
   if(x>=0)++e.valid;
   else e.score-=12.;
   if(forced>=0){
    if(r==k.r[forced]){e.score+=20.;++e.known;}
    else {int d=abs(r-k.r[forced]);e.score-=.3*min(d,n-d);}
    x=forced;
   }else if(x<0){
    // Only a continuation proposal; independent replay rejects the miss.
    x=0;for(int v=1;v<a;++v)if(letterlp(text,v)>letterlp(text,x))x=v;
   }
   double v=letterlp(text,x);e.lm+=v;e.score+=v;text.push_back(x);
   for(int g=0;g<n;++g)pos[g]=push[x][pos[g]];
  }
  if(retain)e.text.push_back(text);
 }
 return e;
}
// Exact maximum-weight assignment, used only as a proposal. No names supplied.
vector<int> assignment(const vector<vector<double>>&w){
 vector<double> u(n+1),v(n+1);vector<int> p(n+1),way(n+1);
 for(int i=1;i<=n;++i){
  p[0]=i;int j0=0;vector<double> dist(n+1,1e100);vector<char> used(n+1);
  do{
   used[j0]=1;int i0=p[j0],j1=0;double delta=1e100;
   for(int j=1;j<=n;++j)if(!used[j]){double cur=-w[i0-1][j-1]-u[i0]-v[j];if(cur<dist[j]){dist[j]=cur;way[j]=j0;}if(dist[j]<delta){delta=dist[j];j1=j;}}
   for(int j=0;j<=n;++j)if(used[j]){u[p[j]]+=delta;v[j]-=delta;}else dist[j]-=delta;
   j0=j1;
  }while(p[j0]);
  do{int j1=way[j0];p[j0]=p[j1];j0=j1;}while(j0);
 }
 vector<int> out(n);for(int j=1;j<=n;++j)out[p[j]-1]=j-1;return out;
}
Key fitnames(Key k,const vector<vector<int>>&text){
 vector<vector<double>> weights(n,vector<double>(n));
 for(int b=0;b<m;++b){
  vector<int> deck(n),next(n);iota(deck.begin(),deck.end(),0);
  for(int t=0;t<int(ct[b].size());++t){
   int x=text[b][t];weights[deck[k.r[x]]][ct[b][t]]+=crib[b][t]>=0?4.:1.;
   for(int r=0;r<n;++r)next[r]=deck[(k.t[x][r]+1)%n];deck.swap(next);
  }
 }
 k.q=assignment(weights);return k;
}
Key mutate(Key k){
 if(unknownreaders&&ri(100)<30){
  ++reader_attempts;
  Key cand=k;int j=ri(a);
  if(ri(2)){
   vector<int>free;for(int v=0;v<n;++v)if(find(k.r.begin(),k.r.end(),v)==k.r.end())free.push_back(v);
   cand.r[j]=free[ri(int(free.size()))];
  }else{int h=ri(a-1);if(h>=j)++h;swap(cand.r[j],cand.r[h]);}
  for(int x=0;x<a;++x)if(!rowlegal(cand.t[x],x,cand.r))return k;
  ++reader_legal;
  return cand;
 }
 int mode=ri(100);
 if(mode<35&&!clampnames){int x=ri(n),y=ri(n-1);if(y>=x)++y;swap(k.q[x],k.q[y]);}
 else{
  int j=1+ri(a-1);
  if(mode<50)k.t[j]=randomrow(j,k.r);
  else{
   vector<int> p;bool ok=false;
   for(int tr=0;tr<80&&!ok;++tr){
    p=k.t[j];int x=ri(n),y=ri(n-1);if(y>=x)++y;
    // Conjugating by one transposition changes support but preserves cycle type.
    swap(p[x],p[y]);for(int&v:p){if(v==x)v=y;else if(v==y)v=x;}
    ok=rowlegal(p,j,k.r);
   }
   if(ok)k.t[j]=p;
  }
 }
 return k;
}
void save(const string&path,const Key&k,const Eval&e,long long it,long long accepted,int restarts,double seconds,double when){
 string temp=path+".tmp";ofstream f(temp);
 f.precision(17);f<<"TR1313 1\n"<<n<<' '<<a<<' '<<m<<'\n';
 f<<seconds<<' '<<when<<' '<<it<<' '<<accepted<<' '<<restarts<<' '<<e.score<<' '<<e.lm<<' '<<e.valid<<' '<<e.known<<'\n';
 for(int x:k.r)f<<x<<' ';f<<'\n';
 for(int x:k.q)f<<x<<' ';f<<'\n';for(auto&t:k.t){for(int x:t)f<<x<<' ';f<<'\n';}
 for(auto&t:e.text){f<<t.size()<<' ';for(int x:t)f<<x<<' ';f<<'\n';}f.close();rename(temp.c_str(),path.c_str());
}
vector<vector<int>> direct(const vector<vector<int>>&text,const Key&k){
 vector<vector<int>> out;
 for(auto&row:text){vector<int>d=k.q,z,nd(n);for(int x:row){z.push_back(d[k.r[x]]);for(int r=0;r<n;++r)nd[r]=d[(k.t[x][r]+1)%n];d.swap(nd);}out.push_back(z);}return out;
}
// Fixed-text reader best responses: trace once, then score every layout exactly.
bool clampnames=false;vector<int> suppliednames;
long long block_calls=0,block_scored=0,block_roundings=0,block_layout_changes=0;
struct Trace {vector<vector<int>> h;vector<array<int,4>> edges;double lm=0;};
Trace tracewhole(const Key&k){
 Trace z;z.h.assign(a,vector<int>(n));
 vector<vector<int>>push(a,vector<int>(n));for(int j=0;j<a;++j)for(int r=0;r<n;++r)push[j][(k.t[j][r]+1)%n]=r;
 vector<int>reset(n);for(int r=0;r<n;++r)reset[k.q[r]]=r;
 for(int b=0;b<m;++b){vector<int>pos=reset,text;
  for(int t=0;t<int(ct[b].size());++t){int x=crib[b][t];++z.h[x][pos[ct[b][t]]];z.lm+=letterlp(text,x);text.push_back(x);
   if(t+1<int(ct[b].size()))z.edges.push_back({x,crib[b][t+1],(pos[ct[b][t+1]]+n-1)%n,1});
   for(int&v:pos)v=push[x][v];
  }
 }return z;
}
double tracescore(const Trace&z,const Key&k){
 vector<char>bank(n);for(int r:k.r)bank[r]=1;double score=z.lm;
 for(int x=0;x<a;++x)for(int p=0;p<n;++p)if(z.h[x][p]){
  int d=abs(p-k.r[x]);score+=z.h[x][p]*((bank[p]?0.:-12.)+(p==k.r[x]?20.:-.3*min(d,n-d)));
 }return score;
}
// The same exhaustive identity/3-cycle/two-swap endpoint menu as --round.
// Its additive evidence is proposal evidence; full path scores select the key.
vector<int> roundevidence(int j,const vector<int>&bank,const vector<vector<double>>&w){
 vector<int>id(n);iota(id.begin(),id.end(),0);if(!j)return id;
 int forbidden=(bank[j]+n-1)%n;vector<char>inbank(n);for(int r:bank)inbank[r]=1;
 double base=0;for(int r=0;r<n;++r)base+=w[r][r];double best=-1e300;vector<int>row;
 auto consider=[&](initializer_list<int> sites,initializer_list<int> images){
  int pre=forbidden;auto im=images.begin();double value=base;
  for(int u:sites){int v=*im++;if(v==forbidden)pre=u;value+=w[u][v]-w[u][u];}
  if(inbank[pre]||value<=best)return;
  best=value;row=id;im=images.begin();for(int u:sites)row[u]=*im++;
 };
 consider({},{});
 for(int u=0;u<n;++u)for(int v=u+1;v<n;++v)for(int w0=v+1;w0<n;++w0){
  consider({u,v,w0},{v,w0,u});consider({u,v,w0},{w0,u,v});
  for(int z=w0+1;z<n;++z){consider({u,v,w0,z},{v,u,z,w0});consider({u,v,w0,z},{w0,z,u,v});consider({u,v,w0,z},{z,w0,v,u});}
 }return row;
}
bool keyrowslegal(const Key&k,int skip=-1){for(int x=0;x<a;++x)if(x!=skip&&!rowlegal(k.t[x],x,k.r))return false;return true;}
Key readerblock(const Key&k,int j,double temperature,bool rounding,bool whole,bool verify=false){
 ++block_calls;Trace z;if(whole)z=tracewhole(k);
 vector<Key> choices;vector<double>scores;
 for(int p=0;p<n;++p){
  Key cand=k;auto hit=find(k.r.begin(),k.r.end(),p);
  if(hit!=k.r.end())swap(cand.r[j],cand.r[hit-k.r.begin()]);else cand.r[j]=p;
  bool admissible=keyrowslegal(cand);double score=-1e300;
  if(admissible){score=whole?tracescore(z,cand):evaluate(cand).score;++block_scored;
   if(verify&&abs(score-evaluate(cand).score)>1e-7)throw runtime_error("block full-score mismatch");}
  if(rounding&&whole&&keyrowslegal(cand,j)){
   vector<vector<double>>w(n,vector<double>(n));for(auto e:z.edges)if(e[0]==j)w[cand.r[e[1]]][e[2]]+=e[3];
   auto row=roundevidence(j,cand.r,w);++block_roundings;
   if(!row.empty()){
    Key rounded=cand;rounded.t[j]=row;
    if(keyrowslegal(rounded)){
     double exact=evaluate(rounded).score;++block_scored;
     if(exact>score){cand=std::move(rounded);score=exact;admissible=true;}
    }
   }
  }
  if(admissible){choices.push_back(std::move(cand));scores.push_back(score);}
 }
 if(choices.empty())return k;
 double best=*max_element(scores.begin(),scores.end()),sum=0;
 for(double&v:scores){v=exp(max(-700.,(v-best)/max(.001,temperature)));sum+=v;}
 double pick=uniform()*sum;int selected=int(scores.size())-1;
 for(int i=0;i<int(scores.size());++i){pick-=scores[i];if(pick<=0){selected=i;break;}}
 if(choices[selected].r!=k.r)++block_layout_changes;return choices[selected];
}
int blockselftest(){
 n=7;a=4;m=2;rs={0,1,3,5};rng.seed(1318);lp.assign(27+27*27+27*27*27+27*27*27*27,-1.);
 Key k=randomkey();vector<vector<int>>text={{0,1,2,3,1,2,2,0,3,1,0,2},{3,2,1,0,2,3,0,1}};ct=direct(text,k);crib=text;
 long long checked=0;
 for(int trial=0;trial<30;++trial){k=mutate(k);
  auto trace=tracewhole(k);if(abs(tracescore(trace,k)-evaluate(k).score)>1e-7)return 10;
  for(int j=0;j<a;++j){k=readerblock(k,j,2.,trial%10==0,true,true);++checked;}
 }
 // Independently enumerate the whole tiny endpoint menu for additive maxima.
 long long maxima=0;
 for(int j=1;j<a;++j){vector<vector<double>>w(n,vector<double>(n));for(auto&row:w)for(double&v:row)v=ri(17)-8;
  auto chosen=roundevidence(j,k.r,w);double best=-1e300;vector<int>p(n);iota(p.begin(),p.end(),0);
  do{int cycles=0;vector<char>seen(n);for(int u=0;u<n;++u)if(!seen[u]){++cycles;int v=u;while(!seen[v]){seen[v]=1;v=p[v];}}
   if(n-cycles!=0&&n-cycles!=2)continue;if(!rowlegal(p,j,k.r))continue;double value=0;for(int u=0;u<n;++u)value+=w[u][p[u]];best=max(best,value);
  }while(next_permutation(p.begin(),p.end()));double value=0;for(int u=0;u<n;++u)value+=w[u][chosen[u]];if(abs(value-best)>1e-9)return 11;++maxima;
 }
 cout<<"{\"status\":\"PASS\",\"tiny_block_calls\":"<<checked<<",\"candidate_full_rescores\":"<<block_scored<<",\"roundings\":"<<block_roundings<<",\"independent_rounding_maxima\":"<<maxima<<",\"score_mismatches\":0}"<<endl;return 0;
}

int readerselftest(){
 n=43;a=27;m=1;rs.resize(a);for(int j=0;j<a;++j)rs[j]=n*j/a;
 rng.seed(1313);unknownreaders=true;Key k=randomkey();int changed=0,checks=0;
 for(int i=0;i<20000;++i){
  Key z=mutate(k);changed+=z.r!=k.r;k=z;
  vector<int>bank=k.r;sort(bank.begin(),bank.end());if(unique(bank.begin(),bank.end())!=bank.end())return 7;
  for(int j=0;j<a;++j)if(!rowlegal(k.t[j],j,k.r))return 8;
  if(i%200==0){
   vector<int>text;for(int j=0;j<100;++j)text.push_back(ri(a));auto out=direct({text},k);
   vector<int>pos(n),look(n,-1);for(int r=0;r<n;++r)pos[k.q[r]]=r;for(int j=0;j<a;++j)look[k.r[j]]=j;
   for(int t=0;t<int(text.size());++t){
    int x=look[pos[out[0][t]]];if(x!=text[t])return 9;
    vector<int>push(n);for(int r=0;r<n;++r)push[(k.t[x][r]+1)%n]=r;for(int&v:pos)v=push[v];++checks;
   }
  }
 }
 cout<<"{\"status\":\"PASS\",\"mutations\":20000,\"reader_attempts\":"<<reader_attempts<<",\"reader_legal\":"<<reader_legal<<",\"layout_changes\":"<<changed<<",\"physical_characters\":"<<checks<<"}"<<endl;return 0;
}
int selftest(){
 n=7;a=4;m=1;rs={0,1,3,5};lookup.assign(n,-1);for(int j=0;j<a;++j)lookup[rs[j]]=j;
 // All legal endpoints for the only variable action; all reset names and texts.
 vector<vector<int>> actions;vector<int> p(n);iota(p.begin(),p.end(),0);
 do{int seen=0;vector<char>used(n);for(int j=0;j<n;++j)if(!used[j]){++seen;int k=j;while(!used[k]){used[k]=1;k=p[k];}}
  if((n-seen==0||n-seen==2)&&rowlegal(p,1,rs))actions.push_back(p);
 }while(next_permutation(p.begin(),p.end()));
 Key k;k.r=rs;k.q=p;k.t.assign(a,vector<int>(n));for(auto&t:k.t)iota(t.begin(),t.end(),0);k.t[1]=actions[0];
 iota(k.q.begin(),k.q.end(),0);auto target=direct({{1,2,1}},k);
 long long trials=0,match=0;array<long long,3> via_decode{},via_enum{};
 vector<int> q(n);iota(q.begin(),q.end(),0);
 do{for(auto&action:actions){k.q=q;k.t[1]=action;ct=target;
   vector<int> pos(n);for(int j=0;j<n;++j)pos[q[j]]=j;
   vector<vector<int>>push(a,vector<int>(n));for(int j=0;j<a;++j)for(int r=0;r<n;++r)push[j][(k.t[j][r]+1)%n]=r;
   vector<int>decoded;bool good=true;for(int y:ct[0]){int x=lookup[pos[y]];if(x<0){good=false;break;}decoded.push_back(x);for(int&v:pos)v=push[x][v];}
   for(int mask=0;mask<3;++mask)if(good&&(mask==0||decoded[0]==1)&&(mask<2||decoded[1]==2))++via_decode[mask];
   for(int x=0;x<a;++x)for(int y=0;y<a;++y)for(int z=0;z<a;++z){++trials;
    vector<int>text={x,y,z};auto out=direct({text},k);
    if(out==target){++match;for(int mask=0;mask<3;++mask)if((mask==0||x==1)&&(mask<2||y==2))++via_enum[mask];}
    // For every enumerated key/text, physically push the glyph locations back.
    vector<int>pp(n);for(int j=0;j<n;++j)pp[q[j]]=j;
    for(int t=0;t<3;++t){int xx=lookup[pp[out[0][t]]];if(xx!=text[t])return 2;for(int&v:pp)v=push[xx][v];}
   }
  }}while(next_permutation(q.begin(),q.end()));
 if(via_enum!=via_decode)return 3;
 cout<<"{\"status\":\"PASS\",\"letters\":4,\"p\":7,\"legal_variable_actions\":"<<actions.size()<<",\"enumerated_key_text_pairs\":"<<trials<<",\"matching_key_text_pairs\":"<<match<<",\"matching_by_crib\":["<<via_enum[0]<<','<<via_enum[1]<<','<<via_enum[2]<<"],\"decoder_enumeration_mismatches\":0}"<<endl;return 0;
}
int roundsoft(const string&input,const string&output){
 ifstream f(input);f>>n>>a;rs.resize(a);lookup.assign(n,-1);for(int j=0;j<a;++j){f>>rs[j];lookup[rs[j]]=j;}
 vector<vector<double>> w(n,vector<double>(n));double v;
 for(int g=0;g<n;++g)for(int r=0;r<n;++r){f>>v;w[r][g]=log(max(v,1e-250));}
 Key k;k.r=rs;k.q=assignment(w);k.t.assign(a,vector<int>(n));
 for(int j=0;j<a;++j){
  vector<vector<double>> probs(n,vector<double>(n));
  for(auto&row:probs)for(double&x:row){f>>x;x=log(max(x,1e-250));}
  iota(k.t[j].begin(),k.t[j].end(),0);if(!j)continue;
  double base=0;for(int r=0;r<n;++r)base+=probs[r][r];
  double best=-1e300;vector<int> id=k.t[j],row=id;
  auto consider=[&](const vector<int>&sites,const vector<int>&images){
   int forbidden=(rs[j]-1+n)%n,pre=forbidden;
   for(int z=0;z<int(sites.size());++z)if(images[z]==forbidden)pre=sites[z];
   if(lookup[pre]>=0)return;
   double score=base;for(int z=0;z<int(sites.size());++z)score+=probs[sites[z]][images[z]]-probs[sites[z]][sites[z]];
   if(score>best){best=score;row=id;for(int z=0;z<int(sites.size());++z)row[sites[z]]=images[z];k.t[j]=row;}
  };
  consider({},{});
  for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
   consider({x,y,z},{y,z,x});consider({x,y,z},{z,x,y});
   for(int t=z+1;t<n;++t){consider({x,y,z,t},{y,x,t,z});consider({x,y,z,t},{z,t,x,y});consider({x,y,z,t},{t,z,y,x});}
  }
  if(best<-1e200)return 6;
 }
 ofstream o(output);for(int x:k.q)o<<x<<' ';o<<'\n';for(auto&row:k.t){for(int x:row)o<<x<<' ';o<<'\n';}return 0;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc==2&&string(argv[1])=="--block-selftest")return blockselftest();
 if(argc==2&&string(argv[1])=="--selftest")return selftest();
 if(argc==2&&string(argv[1])=="--reader-selftest")return readerselftest();
 if(argc==4&&string(argv[1])=="--round")return roundsoft(argv[2],argv[3]);
 if(argc!=8&&argc!=9)return 1;
 unknownreaders=stoi(argv[7]);
 auto start=Clock::now();ifstream f(argv[1]);double cap=stod(argv[4]);rng.seed(stoull(argv[5]));
 f>>n>>a>>m;rs.resize(a);lookup.assign(n,-1);for(int j=0;j<a;++j){f>>rs[j];lookup[rs[j]]=j;}
 ct.resize(m);crib.resize(m);int total=0,known=0;
 for(int b=0;b<m;++b){int nn;f>>nn;total+=nn;ct[b].resize(nn);crib[b].resize(nn);for(int&x:ct[b])f>>x;for(int&x:crib[b]){f>>x;known+=x>=0;}}
 lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!lm)return 4;
 if(argc==9){clampnames=true;suppliednames.resize(n);ifstream names(argv[8]);for(int&x:suppliednames)names>>x;if(!names)return 12;}
 Key current=randomkey();ifstream warm(argv[6]);if(warm){for(int&x:current.q)warm>>x;for(auto&t:current.t)for(int&x:t)warm>>x;}
 if(clampnames)current.q=suppliednames;
 Eval ce=evaluate(current),best=ce;Key bk=current,certkey;Eval certbest;bool havecert=false;long long iterations=0,accepted=0;int restarts=0;double bestwhen=0,lastlog=0,certwhen=0;
 auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 while(elapsed()<cap){
  // Reheat every 100k proposals, restart from the retained best three times in
  // four; the fourth restart explores a fresh legal practice key.
  double phase=(iterations%100000)/100000.;double temperature=8.*pow(.025,phase);
  Key cand;
  if(iterations&&iterations%100000==0){++restarts;current=(restarts%4)?bk:randomkey();ce=evaluate(current);}
  if(!clampnames&&iterations%2048==2047)cand=fitnames(current,evaluate(current,true).text);
  else if(unknownreaders&&iterations%16==15)cand=readerblock(current,ri(a),temperature,block_calls%64==0,known==total);
  else cand=mutate(current);
  Eval ne=evaluate(cand);double delta=ne.score-ce.score;
  if(delta>=0||uniform()<exp(max(-700.,delta/temperature))){if(cand.r!=current.r)++reader_accepted;current=std::move(cand);ce=ne;++accepted;}
  if(ce.score>best.score){best=ce;bk=current;bestwhen=elapsed();}
  if(ce.valid==total&&ce.known==known&&(!havecert||ce.lm>certbest.lm)){
   certkey=current;certbest=ce;certwhen=elapsed();havecert=true;
  }
  ++iterations;
  // With every letter supplied, every complete legal candidate has the same
  // text and LM score. Its physical certificate finishes this practice task.
  if(known==total&&havecert)break;
  double now=elapsed();
  if(now-lastlog>=30.){
   Eval full=evaluate(bk,true);save(argv[3],bk,full,iterations,accepted,restarts,now,bestwhen);
   cerr<<"PROGRESS "<<now<<" iterations "<<iterations<<" score "<<best.score<<" reader_hits "<<best.valid<<'/'<<total<<" crib_hits "<<best.known<<'/'<<known<<endl;lastlog=now;
  }
 }
 if(havecert){bk=certkey;bestwhen=certwhen;}
 Eval full=evaluate(bk,true);save(argv[3],bk,full,iterations,accepted,restarts,elapsed(),bestwhen);
 cerr<<"BLOCK_DIAGNOSTICS calls "<<block_calls<<" scored "<<block_scored<<" roundings "<<block_roundings<<" layout_changes "<<block_layout_changes<<endl;
 cerr<<"READER_DIAGNOSTICS attempts "<<reader_attempts<<" legal "<<reader_legal<<" accepted "<<reader_accepted<<endl;return 0;
}
