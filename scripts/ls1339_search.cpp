// Ciphertext-only practice-puzzle search. A projected path is never a certificate.
#include <algorithm>
#include <cassert>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
struct Key { vector<int> q; vector<vector<int>> t; };
struct Eval { double score=0,lm=0; int valid=0,known=0; vector<vector<int>> text; };
int n,a,m; vector<int> rs,lookup; vector<vector<int>> ct,crib; vector<double> lp;
mt19937_64 rng; int classes; vector<vector<int>> tieid; vector<int> classcrib;
int ri(int k){return int(rng()%k);}
double uniform(){return (rng()+.5)/(double(numeric_limits<uint64_t>::max())+1.);}
bool rowlegal(const vector<int>&p,int j){
 for(int r:rs)if((p[r]+1)%n==rs[j])return false;
 return true;
}
vector<int> randomrow(int j){
 vector<int> p(n);
 do{
  iota(p.begin(),p.end(),0);
  if(j){int u=ri(n),v=ri(n-1);if(v>=u)++v;swap(p[u],p[v]);u=ri(n);v=ri(n-1);if(v>=u)++v;swap(p[u],p[v]);}
 }while(!rowlegal(p,j));
 return p;
}
Key randomkey(){
 Key k;k.q.resize(n);iota(k.q.begin(),k.q.end(),0);shuffle(k.q.begin(),k.q.end(),rng);
 for(int j=0;j<a;++j)k.t.push_back(randomrow(j));return k;
}
double letterlp(const vector<int>&s,int x){
 int order=min(4,int(s.size())+1),ix=0,off=0,z=27;
 for(int i=1;i<order;++i){off+=z;z*=27;}
 for(int i=int(s.size())-order+1;i<int(s.size());++i)ix=ix*27+s[i];
 return lp[off+ix*27+x];
}
Eval evaluate(const Key& k,bool retain=false){
 vector<vector<int>> push(a,vector<int>(n));
 for(int j=0;j<a;++j)for(int r=0;r<n;++r)push[j][(k.t[j][r]+1)%n]=r;
 vector<int> reset(n);for(int i=0;i<n;++i)reset[k.q[i]]=i;
 // A proposal has one letter per equality class. Assign it once, then every
 // member uses that same value, including members in later message bodies.
 vector<int> value=classcrib; vector<vector<int>> alltext; Eval e;
 for(int b=0;b<m;++b){
  vector<int> pos=reset,text;text.reserve(ct[b].size());
  for(int t=0;t<int(ct[b].size());++t){
   int r=pos[ct[b][t]],observed=lookup[r],id=tieid[b][t],forced=value[id];
   if(forced<0){
    forced=observed;
    if(forced<0){forced=0;for(int v=1;v<a;++v)if(letterlp(text,v)>letterlp(text,forced))forced=v;}
    value[id]=forced;
   }
   int x=value[id];assert(x>=0&&x<a);
   if(observed==x)++e.valid;else e.score-=12.;
   if(classcrib[id]>=0 || t>0 || b>0){
    // The original supplied-letter/physical-position objective applies to
    // members already fixed by the class. Unfixed representatives get only LM.
    if(classcrib[id]>=0 || observed!=x){
     if(r==rs[x])e.score+=20.;else{int d=abs(r-rs[x]);e.score-=.3*min(d,n-d);}
    }
   }
   if(crib[b][t]>=0&&r==rs[crib[b][t]])++e.known;
   double v=letterlp(text,x);e.lm+=v;e.score+=v;text.push_back(x);
   for(int g=0;g<n;++g)pos[g]=push[x][pos[g]];
  }
  alltext.push_back(text);
 }
 // Enabled in every evaluation, including rejected proposals and final saves.
 for(int b=0;b<m;++b)for(int t=0;t<int(ct[b].size());++t){
  assert(alltext[b][t]==value[tieid[b][t]]);
  assert(crib[b][t]<0||alltext[b][t]==crib[b][t]);
 }
 if(retain)e.text=std::move(alltext);return e;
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
   int x=text[b][t];weights[deck[rs[x]]][ct[b][t]]+=crib[b][t]>=0?4.:1.;
   for(int r=0;r<n;++r)next[r]=deck[(k.t[x][r]+1)%n];deck.swap(next);
  }
 }
 k.q=assignment(weights);return k;
}
Key mutate(Key k){
 int mode=ri(100);
 if(mode<35){int x=ri(n),y=ri(n-1);if(y>=x)++y;swap(k.q[x],k.q[y]);}
 else{
  int j=1+ri(a-1);
  if(mode<50)k.t[j]=randomrow(j);
  else{
   vector<int> p;bool ok=false;
   for(int tr=0;tr<80&&!ok;++tr){
    p=k.t[j];int x=ri(n),y=ri(n-1);if(y>=x)++y;
    // Conjugating by one transposition changes support but preserves cycle type.
    swap(p[x],p[y]);for(int&v:p){if(v==x)v=y;else if(v==y)v=x;}
    ok=rowlegal(p,j);
   }
   if(ok)k.t[j]=p;
  }
 }
 return k;
}
void save(const string&path,const Key&k,const Eval&e,long long it,long long accepted,int restarts,double seconds,double when){
 string temp=path+".tmp";ofstream f(temp);
 f.precision(17);f<<"TQ1283 1\n"<<n<<' '<<a<<' '<<m<<'\n';
 f<<seconds<<' '<<when<<' '<<it<<' '<<accepted<<' '<<restarts<<' '<<e.score<<' '<<e.lm<<' '<<e.valid<<' '<<e.known<<'\n';
 for(int x:k.q)f<<x<<' ';f<<'\n';for(auto&t:k.t){for(int x:t)f<<x<<' ';f<<'\n';}
 for(auto&t:e.text){f<<t.size()<<' ';for(int x:t)f<<x<<' ';f<<'\n';}f.close();rename(temp.c_str(),path.c_str());
}
vector<vector<int>> direct(const vector<vector<int>>&text,const Key&k){
 vector<vector<int>> out;
 for(auto&row:text){vector<int>d=k.q,z,nd(n);for(int x:row){z.push_back(d[rs[x]]);for(int r=0;r<n;++r)nd[r]=d[(k.t[x][r]+1)%n];d.swap(nd);}out.push_back(z);}return out;
}
int selftest(){
 n=7;a=4;m=1;rs={0,1,3,5};lookup.assign(n,-1);for(int j=0;j<a;++j)lookup[rs[j]]=j;
 // All legal endpoints for the only variable action; all reset names and texts.
 vector<vector<int>> actions;vector<int> p(n);iota(p.begin(),p.end(),0);
 do{int seen=0;vector<char>used(n);for(int j=0;j<n;++j)if(!used[j]){++seen;int k=j;while(!used[k]){used[k]=1;k=p[k];}}
  if((n-seen==0||n-seen==2)&&rowlegal(p,1))actions.push_back(p);
 }while(next_permutation(p.begin(),p.end()));
 Key k;k.q=p;k.t.assign(a,vector<int>(n));for(auto&t:k.t)iota(t.begin(),t.end(),0);k.t[1]=actions[0];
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
 Key k;k.q=assignment(w);k.t.assign(a,vector<int>(n));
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
 if(argc==2&&string(argv[1])=="--selftest")return selftest();
 if(argc==4&&string(argv[1])=="--round")return roundsoft(argv[2],argv[3]);
 if(argc!=7)return 1;
 auto start=Clock::now();ifstream f(argv[1]);double cap=stod(argv[4]);bool fixed=cap<=0;long long work=fixed?llround(-cap):0;long long every=max(1LL,work/8);rng.seed(stoull(argv[5]));
 f>>n>>a>>m;rs.resize(a);lookup.assign(n,-1);for(int j=0;j<a;++j){f>>rs[j];lookup[rs[j]]=j;}
 ct.resize(m);crib.resize(m);int total=0,known=0;
 for(int b=0;b<m;++b){int nn;f>>nn;total+=nn;ct[b].resize(nn);crib[b].resize(nn);for(int&x:ct[b])f>>x;for(int&x:crib[b]){f>>x;known+=x>=0;}}
 f>>classes;assert(classes>0);tieid.resize(m);classcrib.assign(classes,-1);
 for(int b=0;b<m;++b){tieid[b].resize(ct[b].size());for(int t=0;t<int(ct[b].size());++t){int id;f>>id;assert(id>=0&&id<classes);tieid[b][t]=id;if(crib[b][t]>=0){assert(classcrib[id]<0||classcrib[id]==crib[b][t]);classcrib[id]=crib[b][t];}}}
 lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!lm)return 4;
 Key current=randomkey();ifstream warm(argv[6]);if(warm){for(int&x:current.q)warm>>x;for(auto&t:current.t)for(int&x:t)warm>>x;}
 Eval ce=evaluate(current),best=ce;Key bk=current,certkey;Eval certbest;bool havecert=false;long long iterations=0,accepted=0;int restarts=0;double bestwhen=0,lastlog=0,certwhen=0;
 auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 while(fixed?iterations<work:elapsed()<cap){
  // Reheat every 100k proposals, restart from the retained best three times in
  // four; the fourth restart explores a fresh legal practice key.
  double phase=(iterations%100000)/100000.;double temperature=8.*pow(.025,phase);
  Key cand;
  if(iterations&&iterations%100000==0){++restarts;current=(restarts%4)?bk:randomkey();ce=evaluate(current);}
  if(iterations%2048==2047)cand=fitnames(current,evaluate(current,true).text);
  else cand=mutate(current);
  Eval ne=evaluate(cand);double delta=ne.score-ce.score;
  if(delta>=0||uniform()<exp(max(-700.,delta/temperature))){current=std::move(cand);ce=ne;++accepted;}
  if(ce.score>best.score){best=ce;bk=current;bestwhen=fixed?iterations:elapsed();}
  if(ce.valid==total&&ce.known==known&&(!havecert||ce.lm>certbest.lm)){
   certkey=current;certbest=ce;certwhen=fixed?iterations:elapsed();havecert=true;
  }
  ++iterations;
  double now=elapsed();
  if(fixed?(iterations%every==0||iterations==work):now-lastlog>=30.){
   Eval full=evaluate(bk,true);save(argv[3],bk,full,iterations,accepted,restarts,fixed?iterations:now,bestwhen);
   if(fixed)save(string(argv[3])+".cp"+to_string(iterations),bk,full,iterations,accepted,restarts,iterations,bestwhen);
   cerr<<"PROGRESS "<<now<<" iterations "<<iterations<<" score "<<best.score<<" reader_hits "<<best.valid<<'/'<<total<<" crib_hits "<<best.known<<'/'<<known<<endl;lastlog=now;
  }
 }
 if(havecert){bk=certkey;bestwhen=certwhen;}
 Eval full=evaluate(bk,true);save(argv[3],bk,full,iterations,accepted,restarts,fixed?iterations:elapsed(),bestwhen);return 0;
}
