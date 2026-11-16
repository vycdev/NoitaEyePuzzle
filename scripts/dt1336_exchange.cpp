// Replica exchange for locally generated practice card puzzles only.
#define main inherited_main
#include "../generated/dt1336/base.cpp"
#undef main
#include <map>
#include <sstream>
int fullT=1000000;
Eval truncated(const Key& k,int limit,bool retain=false){
 vector<vector<int>> push(a,vector<int>(n));
 for(int j=0;j<a;++j)for(int r=0;r<n;++r)push[j][(k.t[j][r]+1)%n]=r;
 vector<int> reset(n);for(int i=0;i<n;++i)reset[k.q[i]]=i;
 vector<int> value=classcrib;Eval e;
 for(int b=0;b<m;++b){
  vector<int> pos=reset,text;
  for(int t=0;t<min(limit,int(ct[b].size()));++t){
   int r=pos[ct[b][t]],observed=lookup[r],id=tieid[b][t],forced=value[id];
   if(forced<0){forced=observed;if(forced<0){forced=0;for(int v=1;v<a;++v)if(letterlp(text,v)>letterlp(text,forced))forced=v;}value[id]=forced;}
   int x=value[id];if(observed==x)++e.valid;else e.score-=12.;
   if(classcrib[id]>=0||t>0||b>0)if(classcrib[id]>=0||observed!=x){if(r==rs[x])e.score+=20.;else{int d=abs(r-rs[x]);e.score-=.3*min(d,n-d);}}
   if(crib[b][t]>=0&&r==rs[crib[b][t]])++e.known;
   double v=letterlp(text,x);e.lm+=v;e.score+=v;text.push_back(x);
   for(int g=0;g<n;++g)pos[g]=push[x][pos[g]];
  }
  if(retain)e.text.push_back(text);
 }
 return e;
}
void load(const string& path,const string& lmfile){
 ifstream f(path);f>>n>>a>>m;rs.resize(a);lookup.assign(n,-1);
 for(int j=0;j<a;++j){f>>rs[j];lookup[rs[j]]=j;}
 ct.resize(m);crib.resize(m);fullT=0;
 for(int b=0;b<m;++b){int nn;f>>nn;fullT=max(fullT,nn);ct[b].resize(nn);crib[b].resize(nn);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}
 f>>classes;tieid.resize(m);classcrib.assign(classes,-1);
 for(int b=0;b<m;++b){tieid[b].resize(ct[b].size());for(int t=0;t<int(ct[b].size());++t){int id;f>>id;tieid[b][t]=id;if(crib[b][t]>=0)classcrib[id]=crib[b][t];}}
 lp.resize(27+729+19683+531441);ifstream lm(lmfile,ios::binary);lm.read((char*)lp.data(),lp.size()*8);assert(lm);
}
Key keyread(const string&path){Key k;k.q.resize(n);k.t.assign(a,vector<int>(n));ifstream f(path);for(int&x:k.q)f>>x;for(auto&row:k.t)for(int&x:row)f>>x;assert(f);return k;}
// Two random transpositions give identity multiplicity n(n-1)/2,
// a 3-cycle multiplicity 3, and two disjoint swaps multiplicity 2.
double rowweight(const vector<int>&p){int changed=0;for(int i=0;i<n;++i)changed+=p[i]!=i;return changed==0?n*(n-1)/2.:changed==3?3.:2.;}
pair<Key,double> proposal(Key k){
 int mode=ri(100);double correction=0;
 if(mode<35){int x=ri(n),y=ri(n-1);if(y>=x)++y;swap(k.q[x],k.q[y]);}
 else{int j=1+ri(a-1);if(mode<50){auto p=randomrow(j);correction=log(rowweight(k.t[j])/rowweight(p));k.t[j]=p;}
 else{auto p=k.t[j];int x=ri(n),y=ri(n-1);if(y>=x)++y;swap(p[x],p[y]);for(int&v:p){if(v==x)v=y;else if(v==y)v=x;}if(rowlegal(p,j))k.t[j]=p;}}
 return {k,correction};
}
struct Level {int T;double temp;Key key;Eval e;long long accepts=0,tries=0,swaps=0,swaptries=0;};
bool local(Level& l){auto p=proposal(l.key);Eval ne=truncated(p.first,l.T);double ratio=(ne.score-l.e.score)/l.temp+p.second;++l.tries;if(log(uniform())<min(0.,ratio)){l.key=std::move(p.first);l.e=ne;++l.accepts;return true;}return false;}
bool exchange(Level&x,Level&y){Eval xy=truncated(y.key,x.T),yx=truncated(x.key,y.T);double ratio=(xy.score-x.e.score)/x.temp+(yx.score-y.e.score)/y.temp;++x.swaptries;if(log(uniform())<min(0.,ratio)){swap(x.key,y.key);x.e=xy;y.e=yx;++x.swaps;return true;}return false;}
string keyid(const Key&k){ostringstream o;for(int x:k.q)o<<x<<',';for(auto&row:k.t)for(int x:row)o<<x<<',';return o.str();}
int tiny(){
 n=4;a=2;m=1;rs={0,2};lookup={0,-1,1,-1};fullT=4;ct={{1,2,0,3}};crib={{1,-1,-1,-1}};classes=4;tieid={{0,1,2,3}};classcrib={1,-1,-1,-1};lp.assign(27+729+19683+531441,-.7);
 for(int x=0;x<27;++x)lp[x]=-.2-.07*x;
 vector<Key> keys;vector<int> p(n),q(n);iota(p.begin(),p.end(),0);
 do{int cycles=0;vector<char>seen(n);for(int i=0;i<n;++i)if(!seen[i]){++cycles;int j=i;while(!seen[j]){seen[j]=1;j=p[j];}}if(n-cycles!=0&&n-cycles!=2)continue;if(!rowlegal(p,1))continue;iota(q.begin(),q.end(),0);do{Key k;k.q=q;k.t={vector<int>{0,1,2,3},p};keys.push_back(k);}while(next_permutation(q.begin(),q.end()));}while(next_permutation(p.begin(),p.end()));
 map<string,int> ids;for(int i=0;i<int(keys.size());++i)ids[keyid(keys[i])]=i;
 vector<Level> levels;for(auto spec:vector<pair<int,double>>{{1,4},{2,6},{4,8},{4,3}}){Level l;l.T=spec.first;l.temp=spec.second;l.key=keys[ri(keys.size())];l.e=truncated(l.key,l.T);levels.push_back(l);}
 vector<vector<long long>> count(levels.size(),vector<long long>(keys.size()));long long samples=0;
 for(int it=0;it<3200000;++it){for(auto&l:levels)local(l);if(it%8==0)for(int j=(it/8)%2;j+1<int(levels.size());j+=2)exchange(levels[j],levels[j+1]);if(it>=200000&&it%10==0){++samples;for(int j=0;j<int(levels.size());++j)++count[j][ids.at(keyid(levels[j].key))];}}
 cout.precision(17);cout<<"{\"keys\":"<<keys.size()<<",\"samples_per_level\":"<<samples<<",\"tolerance_tv\":0.06,\"levels\":[";bool pass=true;
 for(int j=0;j<int(levels.size());++j){auto&l=levels[j];vector<double> w;double z=0;for(auto&k:keys){double v=exp(truncated(k,l.T).score/l.temp);w.push_back(v);z+=v;}double tv=0,maxerr=0;for(int i=0;i<int(keys.size());++i){double d=abs(count[j][i]/double(samples)-w[i]/z);tv+=d/2;maxerr=max(maxerr,d);}pass&=tv<.06;if(j)cout<<',';cout<<"{\"T\":"<<l.T<<",\"temperature\":"<<l.temp<<",\"tv\":"<<tv<<",\"max_probability_error\":"<<maxerr<<"}";}
 cout<<"],\"pass\":"<<(pass?"true":"false")<<"}"<<endl;return pass?0:9;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 rng.seed(1336001);if(argc==2&&string(argv[1])=="--tiny")return tiny();
 if(argc<6)return 1;load(argv[2],argv[3]);Key warm=keyread(argv[4]);string mode=argv[1];
 if(mode=="--check"){
  int checks=0;double maxdiff=0;for(int j=0;j<21;++j){Key k=j?randomkey():warm;auto x=evaluate(k,true),y=truncated(k,fullT,true);assert(x.score==y.score&&x.lm==y.lm&&x.text==y.text);++checks;}
  // At a known true prefix, no unused letter move is consulted.
  auto prefix=truncated(warm,6,true);vector<bool> used(a);for(auto&r:prefix.text)for(int x:r)used[x]=true;int unused=0;
  for(int j=1;j<a;++j)if(!used[j]){Key k=warm;k.t[j]=randomrow(j);assert(truncated(k,6).score==prefix.score);++unused;}
  ofstream f(argv[5]);f<<"{\"full_equal_keys\":"<<checks<<",\"unused_rows_unchanged\":"<<unused<<",\"full_score\":"<<evaluate(warm).score<<"}\n";return 0;
 }
 if(mode=="--eval"){auto e=evaluate(warm,true);save(argv[5],warm,e,0,0,0,0,0);return 0;}
 assert(mode=="--run"&&argc==9);long long work=stoll(argv[6]);rng.seed(stoull(argv[7]));ifstream ladder(argv[8]);vector<Level> levels;int T;double temp;
 while(ladder>>T>>temp){Level l;l.T=T;l.temp=temp;l.key=warm;l.e=truncated(warm,T);levels.push_back(l);}assert(!levels.empty());
 Key bestkey=warm,certkey;Eval best=evaluate(warm),certbest;long long firstcert=-1;int total=0,known=0;for(auto&r:ct)total+=r.size();for(auto&r:crib)for(int x:r)known+=x>=0;
 vector<long long> bestfrom(levels.size());
 auto consider=[&](const Key&k,long long at,int origin){Eval e=evaluate(k);if(e.score>best.score){best=e;bestkey=k;if(origin>=0)++bestfrom[origin];}if(e.valid==total&&e.known==known){if(firstcert<0){firstcert=at;certkey=k;certbest=e;}else if(e.lm>certbest.lm){certkey=k;certbest=e;}}};consider(warm,0,-1);
 ofstream trace(string(argv[5])+".trace");trace.precision(17);long long it=0,next=max(1LL,work/8),round=0;auto start=Clock::now();
 while(it<work){
  for(int j=0;j<int(levels.size())&&it<work;++j){auto&l=levels[j];for(int z=0;z<64&&it<work;++z){bool changed=local(l);++it;if(changed&&l.T>=fullT)consider(l.key,it,j);}}
  for(int j=round%2;j+1<int(levels.size());j+=2)if(exchange(levels[j],levels[j+1])){if(levels[j].T>=fullT)consider(levels[j].key,it,j);if(levels[j+1].T>=fullT)consider(levels[j+1].key,it,j+1);}++round;
  if(it>=next||it==work){trace<<it<<' '<<best.score;for(auto&l:levels)trace<<' '<<l.e.score;trace<<'\n';trace.flush();save(string(argv[5])+".cp"+to_string(it),bestkey,evaluate(bestkey,true),it,0,0,it,firstcert);for(int j=0;j<int(levels.size());++j)save(string(argv[5])+".level"+to_string(j),levels[j].key,evaluate(levels[j].key,true),it,0,0,it,firstcert);next+=max(1LL,work/8);}
 }
 if(firstcert>=0)bestkey=certkey;save(argv[5],bestkey,evaluate(bestkey,true),it,0,0,it,firstcert);
 ofstream stats(string(argv[5])+".stats");stats.precision(17);stats<<"{\"proposals\":"<<it<<",\"first_certificate_proposal\":"<<firstcert<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"levels\":[";
 for(int j=0;j<int(levels.size());++j){if(j)stats<<',';auto&l=levels[j];stats<<"{\"T\":"<<l.T<<",\"temp\":"<<l.temp<<",\"local_accepts\":"<<l.accepts<<",\"local_tries\":"<<l.tries<<",\"best_improvements\":"<<bestfrom[j]<<",\"swap_accepts\":"<<l.swaps<<",\"swap_tries\":"<<l.swaptries<<"}";}stats<<"]}\n";return 0;
}
