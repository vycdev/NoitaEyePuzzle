// Input-only suffix evidence on the L1249 practice deck. No puzzle answers.
#define main frozen_1298_main
#include "tt1298_search.cpp"
#undef main
#include <iomanip>
struct Trace { vector<vector<int>> text, origin; vector<vector<double>> surprise; };
// Exactly the frozen projected decoder, but selection score is 20*prefix hits
// plus suffix LM only. Projected missing-reader letters never certify a decode.
double suffixscore(const Key& k,Trace* trace=nullptr){
 vector<vector<int>> push(a,vector<int>(n));
 for(int x=0;x<a;++x)for(int r=0;r<n;++r)push[x][(k.t[x][r]+1)%n]=r;
 vector<int> reset(n),iq(n);for(int r=0;r<n;++r)reset[k.q[r]]=iq[k.q[r]]=r;
 double score=0;
 if(trace){trace->text.clear();trace->origin.clear();trace->surprise.clear();}
 for(int b=0;b<m;++b){vector<int> pos=reset,text,orig;vector<double> surp;text.reserve(ct[b].size());
  for(int t=0;t<int(ct[b].size());++t){int y=ct[b][t],r=pos[y],x=lookup[r],forced=crib[b][t];
   if(forced>=0){score+=20*(r==rs[forced]);x=forced;}
   else if(x<0){x=0;for(int v=1;v<a;++v)if(letterlp(text,v)>letterlp(text,x))x=v;}
   double v=letterlp(text,x);if(forced<0)score+=v;
   text.push_back(x);orig.push_back(iq[y]);surp.push_back(-v);
   for(int g=0;g<n;++g)pos[g]=push[x][pos[g]];
  }
  if(trace){trace->text.push_back(text);trace->origin.push_back(orig);trace->surprise.push_back(surp);}
 }
 return score;
}
template<class T> void arr(ostream&o,const vector<T>&v){o<<'[';for(size_t i=0;i<v.size();++i){if(i)o<<',';o<<v[i];}o<<']';}
int main(int argc,char**argv){
 if(argc!=6)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 auto start=Clock::now();double cap=stod(argv[4]);bool cf=stoi(argv[5]);ifstream f(argv[1]);
 f>>n>>a>>m;rs.resize(a);lookup.assign(n,-1);for(int x=0;x<a;++x){f>>rs[x];lookup[rs[x]]=x;}
 Key key;key.q.resize(n);key.t.assign(a,vector<int>(n));for(auto&v:key.q)f>>v;for(auto&r:key.t)for(auto&v:r)f>>v;
 ct.resize(m);crib.resize(m);for(int b=0;b<m;++b){int z;f>>z;ct[b].resize(z);crib[b].resize(z);for(auto&v:ct[b])f>>v;for(auto&v:crib[b])f>>v;}
 lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!f||!lm)return 3;
 Trace trace;double baseline=suffixscore(key,&trace);auto e=evaluate(key,true);if(trace.text!=e.text)return 4;
 ofstream o(argv[3]);o<<setprecision(17)<<"{\"baseline\":"<<baseline<<",\"projection_objective\":"<<e.score<<",\"trace\":[";
 for(int b=0;b<m;++b){if(b)o<<',';o<<"{\"text\":";arr(o,trace.text[b]);o<<",\"origin\":";arr(o,trace.origin[b]);o<<",\"surprise\":";arr(o,trace.surprise[b]);o<<'}';}
 o<<"],\"rows\":[";bool capped=false;auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 if(cf)for(int x=1;x<a;++x){double best=-1e100;uint64_t count=0;bool complete=!capped;vector<int> id(n),saved=key.t[x],bestrow;iota(id.begin(),id.end(),0);
  auto candidate=[&](const vector<int>&r){if(capped)return;if(!rowlegal(r,x)||r==saved)return;
   if((count%128)==0&&elapsed()>cap){capped=true;complete=false;return;}
   key.t[x]=r;double score=suffixscore(key);++count;if(score>best){best=score;bestrow=r;}
  };
  candidate(id);
  for(int u=0;u<n&&!capped;++u)for(int v=u+1;v<n&&!capped;++v)for(int w=v+1;w<n&&!capped;++w){
   auto r=id;r[u]=v;r[v]=w;r[w]=u;candidate(r);r=id;r[u]=w;r[w]=v;r[v]=u;candidate(r);
   for(int z=w+1;z<n&&!capped;++z){r=id;swap(r[u],r[v]);swap(r[w],r[z]);candidate(r);r=id;swap(r[u],r[w]);swap(r[v],r[z]);candidate(r);r=id;swap(r[u],r[z]);swap(r[v],r[w]);candidate(r);}
  }
  key.t[x]=saved;if(x>1)o<<',';o<<"{\"letter\":"<<x<<",\"evaluated\":"<<count<<",\"complete\":"<<(complete?"true":"false")<<",\"delta\":"<<(count?best-baseline:-1e99)<<",\"best_row\":";arr(o,bestrow);o<<'}';o.flush();
 }
 o<<"],\"name_pairs\":[";bool first=true;
 if(cf)for(int r=0;r<n;++r)for(int s=r+1;s<n;++s){swap(key.q[r],key.q[s]);double score=suffixscore(key);swap(key.q[r],key.q[s]);if(!first)o<<',';first=false;o<<"["<<r<<','<<s<<','<<score-baseline<<']';}
 o<<"],\"status\":\""<<(capped?"CAPPED":"ALL")<<"\",\"seconds\":"<<elapsed()<<"}\n";
}
