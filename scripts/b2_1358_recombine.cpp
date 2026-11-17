// Blind whole-row recombination for synthetic L1249 practice decks.
// Candidates, names and selection use no answer data.
#define RP1348_LIBRARY
#include "rp1348_names.cpp"
#include <set>
using Rows=vector<vector<int>>;
struct CandidateKey{Key key;Eval eval;};
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc!=8&&argc!=9)return 1;
 auto start=Clock::now();double cap=stod(argv[5]);
 load_rowpool_packet(argv[1],argv[2]);rng.seed(stoull(argv[6]));
 auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 int total=0,known=0;for(auto&r:ct)total+=r.size();for(auto&r:crib)for(int x:r)known+=x>=0;
 ifstream poolfile(argv[3]);int count;poolfile>>count;
 vector<Rows> pool(count,Rows(a,vector<int>(n)));
 for(auto&moves:pool)for(auto&row:moves)for(int&v:row)poolfile>>v;
 if(!poolfile||count<1)return 2;
 vector<vector<vector<int>>> options(a);
 vector<vector<vector<int>>> original(a);
 for(int j=0;j<a;++j){
  set<vector<int>>base,all;
  for(auto&moves:pool){base.insert(moves[j]);all.insert(moves[j]);}
  original[j].assign(base.begin(),base.end());
  if(j)for(auto row:base)for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){
   auto p=row;swap(p[x],p[y]);
   for(int&v:p){if(v==x)v=y;else if(v==y)v=x;}
   if(rowlegal(p,j))all.insert(p);
  }
  options[j].assign(all.begin(),all.end());
 }
 // Optional precomputed bank; all downstream puzzle search is unchanged.
 if(argc==9){
  ifstream bank(argv[8]);int nn,aa;bank>>nn>>aa;if(nn!=n||aa!=a)return 4;
  for(int j=0;j<a;++j){int count;bank>>count;if(count<1)return 5;
   options[j].assign(count,vector<int>(n));
   for(auto&row:options[j])for(int&v:row)bank>>v;
   if(!bank||!is_sorted(options[j].begin(),options[j].end()))return 6;
  }
 }
 vector<int>freq(a),order(a-1);iota(order.begin(),order.end(),1);
 for(auto&r:crib)for(int x:r)if(x>=0)++freq[x];
 stable_sort(order.begin(),order.end(),[&](int x,int y){return freq[x]>freq[y];});
 vector<CandidateKey>top;long long calls=0;int restarts=0,passes=0;bool certificate_seen=false;
 auto retain=[&](Key key,Eval e){
  ++calls;
  bool cert=e.valid==total&&e.known==known;certificate_seen|=cert;
  for(auto&v:top)if(v.key.q==key.q&&v.key.t==key.t)return;
  top.push_back({std::move(key),std::move(e)});
  stable_sort(top.begin(),top.end(),[&](const CandidateKey&x,const CandidateKey&y){
   bool xc=x.eval.valid==total&&x.eval.known==known,yc=y.eval.valid==total&&y.eval.known==known;
   if(xc!=yc)return xc>yc;return x.eval.score>y.eval.score;
  });
  if(top.size()>2)top.resize(2);
 };
 // Fixed starts: each pool row table once; later starts are independent
 // per-letter pooled-row draws. Every candidate re-solves its names.
 while(elapsed()<cap){
  double deadline=min(cap,elapsed()+15.);Rows moves;
  if(restarts<count)moves=pool[restarts];
  else{
   moves=pool[0];for(int j=1;j<a;++j)moves[j]=original[j][ri(original[j].size())];
  }
  auto initial=rowpool_names(moves);Key cur=initial.first;Eval ce=initial.second;
  retain(cur,ce);++restarts;
  bool changed=true;
  while(changed&&elapsed()<deadline){
   changed=false;++passes;
   for(int j:order){
    Key best=cur;Eval be=ce;
    for(auto&row:options[j]){
     if(elapsed()>=deadline)break;
     if(row==cur.t[j])continue;
     Rows proposed=cur.t;proposed[j]=row;
     auto v=rowpool_names(proposed);retain(v.first,v.second);
     if(v.second.score>be.score){best=std::move(v.first);be=std::move(v.second);}
    }
    if(be.score>ce.score){cur=std::move(best);ce=std::move(be);changed=true;}
    if(elapsed()>=deadline)break;
   }
  }
 }
 if(top.empty())return 3;
 for(int i=0;i<int(top.size());++i){
  string stem=string(argv[4])+"_top"+to_string(i);
  Eval e=evaluate(top[i].key,true);
  save(stem+".native",top[i].key,e,calls,0,restarts,elapsed(),0);
  ofstream warm(stem+".warm");for(int v:top[i].key.q)warm<<v<<' ';
  for(auto&row:top[i].key.t)for(int v:row)warm<<v<<' ';warm<<'\n';
 }
 ofstream receipt(argv[7]);
 receipt<<"{\"seconds\":"<<elapsed()<<",\"names_calls\":"<<calls<<",\"restarts\":"<<restarts<<",\"passes\":"<<passes<<",\"certificate_seen\":"<<(certificate_seen?"true":"false")<<",\"candidate_counts\":[";
 for(int j=0;j<a;++j){if(j)receipt<<',';receipt<<options[j].size();}
 receipt<<"],\"top_count\":"<<top.size()<<"}\n";return 0;
}
