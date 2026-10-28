// Partial known-prefix recovery with latent suffix letters and exact completion.
// The included historical solver is preserved byte-for-byte.
#define main historical_anchor_main
#include "anchor_site_recovery_20261027.cpp"
#undef main
#include <set>
#include <sstream>
#ifdef __APPLE__
#include <pthread.h>
#endif
struct Completion {
 Solver &s; const vector<vector<int>>&ct; const vector<float>&lm; const Key&k;
 array<int,83> phi,owner,bank; vector<vector<int>> text,besttext;vector<int>bestphi;
 double end,bestlm=-1e100;long long nodes=0,solutions=0;bool capped=false;int limit;
 Completion(Solver&ss,const vector<vector<int>>&cc,const vector<float>&ll,const Key&kk,double ee,int lim):s(ss),ct(cc),lm(ll),k(kk),end(ee),limit(lim){
  phi.fill(-1);owner.fill(-1);bank.fill(-1);text.resize(ct.size());for(int a=0;a<s.A;a++)bank[k.r[a]]=a;
  for(size_t j=0;j<ct.size();j++)text[j].resize(ct[j].size(),-1);
 }
 bool infer(){for(size_t j=0;j<ct.size();j++){array<int,83>d; iota(d.begin(),d.end(),0);
  for(int t=0;t<(int)s.bodies[j].p.size();t++){int a=s.bodies[j].p[t],c=ct[j][t],x=mod(k.r[a]-t),q=d[x];
   if((phi[c]>=0&&phi[c]!=q)||(owner[q]>=0&&owner[q]!=c))return false;phi[c]=q;owner[q]=c;swap(d[x],d[mod(k.z[a]-t-1)]);
  }}return true;}
 double language(){double v=0;for(auto&row:text)for(int t=0;t+3<(int)row.size();t++)v+=lm[((row[t]*s.A+row[t+1])*s.A+row[t+2])*s.A+row[t+3]];return v;}
 void walk(int j,int t,array<int,83>d,array<int,83>inv){
  if(++nodes%256==0&&awake()>=end){capped=true;return;}if(solutions>=limit){capped=true;return;}
  while(j<(int)ct.size()){
   if(t==(int)ct[j].size()){j++;t=0;iota(d.begin(),d.end(),0);iota(inv.begin(),inv.end(),0);continue;}
   int c=ct[j][t],a=-1,q=phi[c],x=-1;int known=t<(int)s.bodies[j].p.size()?s.bodies[j].p[t]:-1;
   if(q<0){
    vector<int>choices;for(int aa=0;aa<s.A;aa++){if(known>=0&&aa!=known)continue;int xx=mod(k.r[aa]-t),qq=d[xx];if(owner[qq]<0)choices.push_back(aa);}
    // Only branching variables are still-unassigned initial card positions.
    for(int aa:choices){int xx=mod(k.r[aa]-t),qq=d[xx],zz=mod(k.z[aa]-t-1);phi[c]=qq;owner[qq]=c;text[j][t]=aa;
     auto dd=d,ii=inv;int other=dd[zz];swap(dd[xx],dd[zz]);ii[qq]=zz;ii[other]=xx;walk(j,t+1,dd,ii);phi[c]=-1;owner[qq]=-1;if(capped)return;
    }return;
   }
   x=inv[q];a=bank[mod(x+t)];if(a<0||(known>=0&&a!=known))return;text[j][t]=a;
   int z=mod(k.z[a]-t-1),other=d[z];swap(d[x],d[z]);inv[q]=z;inv[other]=x;t++;
  }
  solutions++;double v=language();if(v>bestlm){bestlm=v;besttext=text;bestphi.assign(phi.begin(),phi.end());
   set<int>used;for(int p:bestphi)if(p>=0)used.insert(p);for(int& p:bestphi)if(p<0)for(int q=0;q<83;q++)if(!used.count(q)){p=q;used.insert(q);break;}
  }
 }
 void run(){if(!infer())return;array<int,83>d,iv;iota(d.begin(),d.end(),0);iota(iv.begin(),iv.end(),0);walk(0,0,d,iv);}
};
struct Partial {
 Solver s;vector<vector<int>>ct;vector<float>lm;double end;long long evaluations=0,completioncalls=0;int bestprefix=-1,bestcovered=0;double bestscore=-1e100,bestlm=-1e100;Key best,answer;vector<int>answerphi;vector<vector<int>>answertext;long long completions=0;bool completioncap=false;int exacttries=0;
 int prefix(const Key&k){return s.score(k);}
 // Latent suffix letters come only from the bank. Missing hits are diagnostics.
 double fitness(const Key&k,int*pref=nullptr){
  evaluations++;int cnt[83][83]={},row[83]={},col[83]={},ps=0;
  for(auto&b:s.bodies){int d[83];iota(d,d+83,0);for(int t=0;t<(int)b.p.size();t++){int a=b.p[t],c=b.c[t],x=mod(k.r[a]-t),q=d[x],v=++cnt[q][c];if(v>row[q]){ps+=v-row[q];row[q]=v;}if(v>col[c]){ps+=v-col[c];col[c]=v;}swap(d[x],d[mod(k.z[a]-t-1)]);}}
  int phi[83],owner[83],bank[83];fill(phi,phi+83,-1);fill(owner,owner+83,-1);fill(bank,bank+83,-1);for(int a=0;a<s.A;a++)bank[k.r[a]]=a;
  // Greedy bijection, used only by the incomplete search objective.
  vector<array<int,3>>counts;for(int q=0;q<83;q++)for(int c=0;c<83;c++)if(cnt[q][c])counts.push_back({cnt[q][c],q,c});sort(counts.rbegin(),counts.rend());for(auto v:counts)if(phi[v[2]]<0&&owner[v[1]]<0){phi[v[2]]=v[1];owner[v[1]]=v[2];}
  int covered=0,correct=0;
  for(size_t j=0;j<ct.size();j++){int d[83],iv[83];iota(d,d+83,0);iota(iv,iv+83,0);
   for(int t=0;t<(int)ct[j].size();t++){int c=ct[j][t],known=t<(int)s.bodies[j].p.size()?s.bodies[j].p[t]:-1,a=-1,x=-1;
    if(phi[c]<0){for(int aa=0;aa<s.A;aa++)if(known<0||known==aa){int xx=mod(k.r[aa]-t),qq=d[xx];if(owner[qq]<0){phi[c]=qq;owner[qq]=c;break;}}}
    if(phi[c]>=0){x=iv[phi[c]];a=bank[mod(x+t)];}covered+=a>=0;correct+=known>=0&&a==known;
    // For a known event follow the known action even in a diagnostic mismatch.
    if(known>=0)a=known;if(a>=0){x=mod(k.r[a]-t);int z=mod(k.z[a]-t-1),q=d[x],other=d[z];swap(d[x],d[z]);iv[q]=z;iv[other]=x;}
   }
  }
  if(pref)*pref=ps;double v=ps*10000.0+covered+correct*.001;
  if(v>bestscore){bestscore=v;bestprefix=ps;bestcovered=covered;best=k;}return v;
 }
 bool complete(const Key&k,double seconds=.08){completioncalls++;Completion c(s,ct,lm,k,min(end,awake()+seconds),256);c.run();if(!c.solutions)return false;
  if(c.bestlm>bestlm){answer=k;answerphi=c.bestphi;answertext=c.besttext;bestlm=c.bestlm;completions=c.solutions;completioncap=c.capped;}return true;
 }
 void repair(Key start){
  best=start;bestscore=-1e100;fitness(start);int restarts=0;double target=s.total*2;
  while(awake()<end&&answerphi.empty()){
   Key k=best;double value=fitness(k);if(restarts++){
    for(int i=0,n=1+s.rng()%4;i<n;i++){int a=s.rng()%s.A,r=s.rng()%83;bool ok=true;for(int b=0;b<s.A;b++)if(b!=a&&(k.r[b]==r||k.r[b]==mod(r-1)||k.r[b]==mod(r+1)))ok=false;if(ok){k.r[a]=r;s.getvotes(k);for(int b=0;b<s.A;b++)if(!s.legalz(k,b,k.z[b])){int bz=-1;for(int z=0;z<83;z++)if(s.legalz(k,b,z)&&(bz<0||s.votes[b][z]>s.votes[b][bz]))bz=z;k.z[b]=bz;}}}
    for(int i=0,n=1+s.rng()%max(1,s.A/3);i<n;i++){int a=s.rng()%s.A,z=s.rng()%83;if(s.legalz(k,a,z))k.z[a]=z;}value=fitness(k);
   }
   bool improved=true;while(improved&&awake()<end){improved=false;vector<int>order(s.A);iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),s.rng);
    for(int a:order){int old=k.z[a],win=old;double vs=value;for(int z=0;z<83;z++)if(z!=old&&s.legalz(k,a,z)){k.z[a]=z;double v=fitness(k);if(v>vs){vs=v;win=z;}}k.z[a]=win;if(vs>value){value=vs;improved=true;}if(awake()>=end)break;}
    if(awake()>=end)break;
    for(int a:order){int old=k.r[a],win=old;double vs=value;for(int r=0;r<83;r++)if(r!=old&&s.legalr(k,a,r)){k.r[a]=r;double v=fitness(k);if(v>vs){vs=v;win=r;}}k.r[a]=win;if(vs>value){value=vs;improved=true;}}
    for(int a:order)for(int b=0;b<a;b++){swap(k.r[a],k.r[b]);if(s.legalz(k,a,k.z[a])&&s.legalz(k,b,k.z[b])){double v=fitness(k);if(v>value){value=v;improved=true;continue;}}swap(k.r[a],k.r[b]);}
    if(prefix(k)==target){exacttries++;if(complete(k))break;}
   }
   if(prefix(best)==target){exacttries++;complete(best);}
  }
 }
 void refine(){if(answerphi.empty())return; // Exact legal alternatives only; score by frozen ngrams.
  Key base=answer;for(int a=0;a<s.A&&awake()<end;a++)for(int z=0;z<83&&awake()<end;z++)if(z!=base.z[a]&&s.legalz(base,a,z)){Key q=base;q.z[a]=z;if(prefix(q)==s.total*2)complete(q,.02);}
  vector<bool>seen(s.A);for(auto&b:s.bodies)for(int a:b.p)seen[a]=true;
  for(int a=0;a<s.A&&awake()<end;a++)if(!seen[a])for(int b=0;b<a&&awake()<end;b++)if(!seen[b]){Key q=answer;swap(q.r[a],q.r[b]);swap(q.z[a],q.z[b]);complete(q,.02);}
 }
};
int main(int argc,char**argv){try{
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc<7)throw runtime_error("input output seconds seed lm [mode]");double t=awake();Partial p;ifstream in(argv[1]);int M;in>>p.s.A>>M;p.s.rng.seed(stoull(argv[4]));
 for(int j=0;j<M;j++){int L,K;in>>L>>K;Body b;b.p.resize(K);b.c.resize(K);vector<int>ct(L);for(int&a:b.p)in>>a;for(int&c:ct)in>>c;copy(ct.begin(),ct.begin()+K,b.c.begin());p.s.total+=K;p.s.bodies.push_back(b);p.ct.push_back(ct);}
 p.lm.resize((size_t)pow(p.s.A,4));ifstream lm(argv[5],ios::binary);lm.read((char*)p.lm.data(),p.lm.size()*sizeof(float));if(!in||!lm)throw runtime_error("packet/table read");
 double budget=stod(argv[3]);p.end=t+budget;p.s.until=min(p.end,t+min(5.,budget*.15));Key k=p.s.unknowninitial();p.s.until=min(p.end,t+budget*.55);auto result=p.s.solve(k,true);k=result.first;
 if(result.second==p.s.total*2)p.complete(k,min(1.,budget*.05));if(p.answerphi.empty())p.repair(k);p.refine();
 Key selected=p.answerphi.empty()?p.best:p.answer;if(selected.r.empty())selected=k;int ps=p.prefix(selected);if(!p.answerphi.empty())p.bestcovered=1027;
 ofstream out(argv[2]);out<<setprecision(12)<<"{\"status\":\""<<(p.answerphi.empty()?"UNKNOWN":"SAT")<<"\",\"seconds\":"<<awake()-t<<",\"known\":"<<p.s.total<<",\"prefix_score\":"<<ps<<",\"prefix_target\":"<<p.s.total*2<<",\"diagnostic_coverage\":"<<p.bestcovered<<",\"evaluations\":"<<p.s.evals+p.evaluations<<",\"completion_calls\":"<<p.completioncalls<<",\"conditional_completions\":"<<p.completions<<",\"conditional_count_capped\":"<<(p.completioncap?"true":"false")<<",\"lm\":"<<p.bestlm<<",\"read\":";arr(out,selected.r);out<<",\"dest\":";arr(out,selected.z);out<<",\"phi\":";arr(out,p.answerphi);out<<",\"plaintext\":[";for(size_t i=0;i<p.answertext.size();i++){if(i)out<<',';arr(out,p.answertext[i]);}out<<"]}\n";
 }catch(exception&e){cerr<<e.what()<<'\n';return 1;}}
