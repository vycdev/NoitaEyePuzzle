"""Make the task-owned best-first copy; historical sources are read only."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=(root/'scripts/bf1369_refill.cpp').read_text().replace('// BANKFILL1369: optional per-letter row banks for synthetic practice puzzles.','// LMBEST1370: global bounded best-first refill for synthetic card puzzles.')
s=s.replace('#include <set>','#include <set>\n#include <memory>\n#include <tuple>')
s=s.replace('set<vector<vector<int>>> seen_text;','set<string> seen_text;\n string packed(const vector<vector<int>>& text){string z;for(const auto&row:text)for(int x:row)z.push_back(char(x));return z;}')
s=s.replace('seen_text.insert(e.text)','seen_text.insert(packed(e.text))').replace('seen_text.count(text)','seen_text.count(packed(text))')
insert=r'''
 // Global beam ranking is a heuristic, not an admissible score bound. Every
 // retained state is exact; only the fixed frontier cap can discard branches.
 // Uncapped mode (beam_width=0) is used solely for exhaustive tiny checks.
 double fullS(const vector<vector<int>>& text){
  double sum=0;int count=0;
  for(size_t b=0;b<text.size();++b){vector<int> body;
   for(size_t t=0;t<text[b].size();++t){int x=text[b][t];if(knowntext[b][t]<0){sum+=Sletter(body,x);++count;}body.push_back(x);}
  }return sum/max(1,count);
 }
 vector<double> slp;
 size_t beam_width=20000,frontier_cap=0,frontier_peak=0;
 uint64_t beam_pruned=0,enqueued=0,expanded=0;
 double partial_progress_bonus=.35;
 double Sletter(const vector<int>& body,int x){
  int order=min(5,int(body.size())+1),off=0,z=27,code=0;
  for(int k=1;k<order;++k){off+=z;z*=27;}
  for(int k=int(body.size())-order+1;k<int(body.size());++k)code=code*27+body[k];
  return slp[off+code*27+x];
 }
 struct Partial{int need=-1,decided=0;double sum=0;bool bad=false;vector<vector<int>> text;};
 Partial partial(){
  Partial outp;
  for(size_t b=0;b<fullcipher.size();++b){
   vector<int> pos(n,-1),upto(n,0),body;
   bool blocked_here=false;
   for(size_t t=0;t<fullcipher[b].size();++t){
    int g=fullcipher[b][t],need=-1;
    if(pos[g]<0){int v=ix(a,g,true);++trace_queries;if(pc(d[v])>1)need=v;else pos[g]=bit(d[v]);}
    if(need<0)while(upto[g]<int(t)){
     int x=body[upto[g]],v=ix(x,pos[g],true);++trace_queries;
     if(pc(d[v])>1){need=v;break;}pos[g]=bit(d[v]);++upto[g];
    }
    if(need>=0){if(outp.need<0)outp.need=need;blocked_here=true;break;}
    int x=::lookup[pos[g]];
    if(x<0||(knowntext[b][t]>=0&&knowntext[b][t]!=x)){outp.bad=true;return outp;}
    if(knowntext[b][t]<0){outp.sum+=Sletter(body,x);++outp.decided;}
    body.push_back(x);
   }
   outp.text.push_back(move(body));(void)blocked_here;
  }return outp;
 }
 int prefix_choice(){
  int bv=-1,sz=100;double score=-1;
  // The same prefix MRV and needed-cell branching as the DFS control.
  for(int p=1;p<a+1;++p){if(p<a&&!freq[p])continue;
   for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    double weight=(p<a?freq[p]+activity[p]:1.0);
    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;}
   }
  }return bv;
 }
 struct BeamState{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;};
 struct BeamLess{bool operator()(const shared_ptr<BeamState>& x,const shared_ptr<BeamState>& y)const{
  return make_tuple(x->priority,x->decided,x->depth,UINT64_MAX-x->serial)<make_tuple(y->priority,y->decided,y->depth,UINT64_MAX-y->serial);
 }};
 void best_first(){
  multiset<shared_ptr<BeamState>,BeamLess> frontier;
  int unknown=0;for(const auto&row:knowntext)for(int x:row)unknown+=x<0;
  size_t estimated_state_bytes=d.size()*sizeof(Mask)+sizeof(BeamState)+128;
  frontier_cap=beam_width?min(beam_width,max(size_t(1),size_t(256ull<<20)/estimated_state_bytes)):0;
  auto enqueue=[&](int depth){
   Partial p=partial();if(p.bad){++invalid_suffixes;return;}
   auto st=make_shared<BeamState>();st->domains=d;st->decided=p.decided;st->depth=depth;st->serial=enqueued++;
   st->priority=(p.decided?p.sum/p.decided:-3.5)+partial_progress_bonus*double(p.decided)/max(1,unknown);
   frontier.insert(move(st));
   if(frontier_cap&&frontier.size()>frontier_cap){frontier.erase(frontier.begin());++beam_pruned;}
   frontier_peak=max(frontier_peak,frontier.size());
  };
  enqueue(0);
  while(!frontier.empty()){
   if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();
   auto it=prev(frontier.end());auto st=*it;frontier.erase(it);d=move(st->domains);int depth=st->depth;
   clearq();trail.clear();++nodes;++expanded;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
   int bv=prefix_choice();
   if(bv<0){
    Partial p=partial();if(p.bad){++invalid_suffixes;continue;}bv=p.need;
    if(bv<0){
     if(seen_text.count(packed(p.text))){++partial_text_revisits;continue;}
     leaf(canonical());if(!seen_text.count(packed(p.text)))throw runtime_error("beam trace/certificate disagreement");
     if(enumlim>0&&survivors>=uint64_t(enumlim)){status="SAT";return;}continue;
    }
   }
   int bp=bv/(2*n),br=bv%n;bool inverse=(bv%(2*n))>=n;Mask opts=d[bv];
   int y=bit(opts),baseline=inverse?(br+n-1)%n:(br+1)%n;
   if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
   size_t mark=trail.size();
   for(int arm=0;arm<2;++arm){
    bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
    if(ok&&propagate())enqueue(depth+1);else{++fails;if(bp<a)activity[bp]+=1.0;}
    undo(mark);
   }
  }
  exhaustive=beam_pruned==0;status=exhaustive?(survivors?"ALL":"UNSAT"):"BEAM_EXHAUSTED";
 }
'''
s=s.replace(' void run(){',insert+'\n void run(){')
a=s.index('   trail.clear();uint64_t allowance=512;');b=s.index('  }catch(Stop&)',a)
s=s[:a]+'   trail.clear();best_first();\n'+s[b:]
s=s.replace('string bankpath;if(in>>bankpath)allowlist(bankpath);','string bankpath;if(in>>bankpath)allowlist(bankpath);\n  string spath;in>>spath>>beam_width;if(!in)throw runtime_error("missing S/beam");\n  size_t sz=0,power=1;for(int k=1;k<=5;++k){power*=27;sz+=power;}slp.resize(sz);\n  ifstream sf(spath,ios::binary);sf.read((char*)slp.data(),slp.size()*sizeof(double));if(!sf)throw runtime_error("bad S model");')
# Add explicit frontier metrics to the existing compact native result.
s=s.replace('  o<<"{\\\"distinct_texts', '  o<<"{\\\"frontier_cap\\\":"<<frontier_cap<<",\\\"frontier_peak\\\":"<<frontier_peak<<",\\\"beam_pruned\\\":"<<beam_pruned<<",\\\"enqueued\\\":"<<enqueued<<",\\\"expanded\\\":"<<expanded<<",\\\"distinct_texts')
s=s.replace('o<<"{\\\"q\\\":[";', 'o<<"{\\\"S_unknown_mean\\\":"<<fullS(e.text)<<",\\\"q\\\":[";')
s=s.replace('push_back(move(body))','push_back(std::move(body))').replace('insert(move(st))','insert(std::move(st))').replace('d=move(st->domains)','d=std::move(st->domains)')
(root/'scripts/lb1370_refill.cpp').write_text(s)
