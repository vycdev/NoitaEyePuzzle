// BINDSETS1345: lossless supplied-text card-name bindings for synthetic puzzles.
// Every prefix interpretation is retained as (partial bijection, correlated row
// boxes). Only contradictions delete members. No interchangeability assumption.
// Controller generates this read-only adapter by renaming only ROWSETS main.
#include "rowsets_library.hpp"
#include <sys/resource.h>
// Small nonnegative decimal integer; counts may exceed native integer ranges.
struct Big {vector<int>d;Big(int v=0){do{d.push_back(v%10);v/=10;}while(v);}void mul(int v){int carry=0;for(int&i:d){int z=i*v+carry;i=z%10;carry=z/10;}while(carry){d.push_back(carry%10);carry/=10;}}void add(const Big&v){d.resize(max(d.size(),v.d.size()),0);int carry=0;for(size_t k=0;k<d.size();++k){int z=d[k]+(k<v.d.size()?v.d[k]:0)+carry;d[k]=z%10;carry=z/10;}if(carry)d.push_back(carry);}string str()const{string s;for(auto i=d.rbegin();i!=d.rend();++i)s+=char('0'+*i);return s;}};
KeySet oraclekeys;bool collectkeys=false;
struct Binding {array<int8_t,32> names;vector<World> worlds;};
long long peakbindings=1,peakboxes=1;int prefixcells=0,prefixdone=0;
double memorylimit=768.;
long long rss(){rusage r{};getrusage(RUSAGE_SELF,&r);
#ifdef __APPLE__
 return r.ru_maxrss;
#else
 return r.ru_maxrss*1024LL;
#endif
}
struct MemoryCap {};
void resourcecheck(){if(seconds()>=limitseconds)throw Timeout();if(rss()>memorylimit*1024*1024)throw MemoryCap();}
Lazy materialize(const Binding&b,const State&common,int step){Lazy v;v.s=common;v.s.names=b.names;v.s.inverse.fill(-1);for(int c=0;c<n;++c)if(b.names[c]>=0)v.s.inverse[b.names[c]]=c;v.worlds=b.worlds;v.step=step;return v;}
void prefixorder(){vector<pair<int,int>> order;for(auto c:clocks)if(crib[c.first][c.second]>=0)order.push_back(c);prefixcells=order.size();for(auto c:clocks)if(crib[c.first][c.second]<0)order.push_back(c);clocks.swap(order);}
Big volume(const Lazy&v){Big out;for(const auto&w:v.worlds){Big z(1);for(int x=0;x<a;++x)z.mul(domains[w[x]].ids.size());out.add(z);}int free=0;for(int c=0;c<n;++c)free+=v.s.names[c]<0;for(int k=2;k<=free;++k)out.mul(k);return out;}
bool disjoint(const Lazy&v){for(size_t i=0;i<v.worlds.size();++i)for(size_t j=0;j<i;++j){bool apart=false;for(int x=0;x<a&&!apart;++x){auto&u=domains[v.worlds[i][x]].ids;auto&w=domains[v.worlds[j][x]].ids;size_t l=0,r=0;bool hit=false;while(l<u.size()&&r<w.size()){if(u[l]==w[r]){hit=true;break;}if(u[l]<w[r])++l;else ++r;}apart=!hit;}if(!apart)return false;}return true;}
void diagnostics(const string&path,const Lazy&best,const string&status,const vector<int>&counts,long long dropped,const string&fullkeys,const string&bindings,bool exact,bool truthretained,int lost,int suffixdepth){
 save_lazy(path,best,status,counts,int(peakbindings),dropped);ifstream in(path);string s((istreambuf_iterator<char>(in)),{});s.erase(s.find_last_of('}'));ofstream f(path);f<<s<<",\"prefix_cells\":"<<prefixcells<<",\"prefix_processed\":"<<prefixdone<<",\"peak_carried_bindings\":"<<peakbindings<<",\"peak_carried_boxes\":"<<peakboxes<<",\"peak_rss_bytes\":"<<rss()<<",\"memory_limit_mib\":"<<memorylimit<<",\"prefix_count_exact\":"<<(exact?"true":"false")<<",\"prefix_full_keys\":\""<<fullkeys<<"\",\"prefix_bindings\":\""<<bindings<<"\",\"truth_retained\":"<<(truthretained?"true":"false")<<",\"first_truth_loss\":"<<lost<<",\"suffix_emissions\":"<<suffixdepth<<"}\n";
}
void bindsearch(const array<int,27>&fixed,const string&out,int beamwidth,bool witness){
 prefixorder();Lazy root=startlazy(fixed),best=root;State common=root.s;
 vector<Binding> carrier{{root.s.names,root.worlds}};vector<int> counts{1};
 string status="CAPPED",keycount="UNKNOWN",bindingcount="UNKNOWN";bool exact=false,truthlive=true;int lost=0,suffixdepth=0;long long dropped=0;ofstream trace(out+".events.jsonl");
 try{
  for(int step=0;step<prefixcells;++step){vector<Binding> next;State nextcommon;bool have=false;long long boxes=0;
   for(auto&b:carrier){resourcecheck();Lazy v=materialize(b,common,step);auto kids=successors(v);for(auto&z:kids){if(!have){nextcommon=z.s;have=true;}if(z.s.score>best.s.score)best=z;boxes+=z.worlds.size();next.push_back({z.s.names,std::move(z.worlds)});peakbindings=max(peakbindings,(long long)next.size());peakboxes=max(peakboxes,boxes);}resourcecheck();}
   if(next.empty()){status="EXHAUSTED_EXACT";carrier.clear();break;}carrier.swap(next);common=nextcommon;prefixdone=step+1;counts.push_back(carrier.size());
   bool truth=false;for(auto&b:carrier){auto v=materialize(b,common,prefixdone);if(trueinterpretation(v)&&contains(v))truth=true;}
   if(!truthq.empty()){truthlive=truth;if(!truth&&!lost)lost=prefixdone;assert(truth||!witness);}
   if(witness){vector<Binding> spine;for(auto&b:carrier){auto v=materialize(b,common,prefixdone);if(trueinterpretation(v)&&contains(v))spine.push_back(std::move(b));}carrier.swap(spine);assert(carrier.size()==1);}
   trace<<"{\"event\":"<<prefixdone<<",\"phase\":\"prefix\",\"bindings\":"<<carrier.size()<<",\"boxes\":"<<boxes<<",\"rss_bytes\":"<<rss()<<",\"seconds\":"<<seconds()<<",\"truth_retained\":"<<(truth?"true":"false")<<"}\n";trace.flush();
   if(prefixdone%10==0){diagnostics(out,best,"RUNNING",counts,dropped,keycount,bindingcount,false,truthlive,lost,0);cerr<<"PREFIX "<<prefixdone<<" bindings "<<carrier.size()<<" boxes "<<boxes<<" rss "<<rss()<<" seconds "<<seconds()<<endl;}
  }
  if(prefixdone==prefixcells){Big keys;for(auto&b:carrier){auto v=materialize(b,common,prefixcells);assert(disjoint(v));keys.add(volume(v));}keycount=keys.str();bindingcount=to_string(carrier.size());exact=!witness;
   if(witness){assert(truthlive);status="PREFIX_WITNESS_PASS";auto v=materialize(carrier[0],common,prefixcells);ofstream f(out+".prefix_boxes.json");f<<"{\"names\":[";for(int c=0;c<n;++c){if(c)f<<',';f<<int(v.s.names[c]);}f<<"],\"boxes\":[";set<int>used;for(size_t k=0;k<v.worlds.size();++k){if(k)f<<',';f<<'[';for(int x=0;x<a;++x){if(x)f<<',';f<<v.worlds[k][x];used.insert(v.worlds[k][x]);}f<<']';}f<<"],\"domains\":{";bool comma=false;for(int d:used){if(comma)f<<',';comma=true;f<<'\"'<<d<<"\":";vec(f,domains[d].ids);}f<<"}}\n";}
   else {
    vector<Lazy> beam;for(auto&b:carrier)beam.push_back(materialize(b,common,prefixcells));carrier.clear();
    // Prefix completion itself is never width-pruned. Every prefix member is
    // expanded once at the first unknown letter, then the inherited score ranks.
    for(int step=prefixcells;step<total;++step){vector<Lazy> next;for(auto&v:beam){resourcecheck();auto kids=successors(v);for(auto&z:kids){if(z.s.score>best.s.score)best=z;next.push_back(std::move(z));}resourcecheck();}
     if(next.empty()){status=dropped?"CAPPED_BEAM":"EXHAUSTED_EXACT";break;}
     stable_sort(next.begin(),next.end(),[](const Lazy&u,const Lazy&v){return u.s.score>v.s.score;});int before=next.size();bool tb=false,ta=false;for(auto&z:next)if(trueinterpretation(z)&&contains(z))tb=true;
     if(beamwidth>0&&int(next.size())>beamwidth){dropped+=next.size()-beamwidth;next.resize(beamwidth);}for(auto&z:next)if(trueinterpretation(z)&&contains(z))ta=true;
     if(!truthq.empty()){truthlive=ta;if(!ta&&!lost)lost=step+1;}beam.swap(next);++suffixdepth;counts.push_back(beam.size());peakbindings=max(peakbindings,(long long)beam.size());long long boxes=0;for(auto&z:beam)boxes+=z.worlds.size();peakboxes=max(peakboxes,boxes);
     trace<<"{\"event\":"<<step+1<<",\"phase\":\"suffix\",\"before_prune\":"<<before<<",\"bindings\":"<<beam.size()<<",\"boxes\":"<<boxes<<",\"truth_before_prune\":"<<(tb?"true":"false")<<",\"truth_retained\":"<<(ta?"true":"false")<<",\"seconds\":"<<seconds()<<"}\n";trace.flush();if(step+1==total){best=beam[0];status="COMPLETE";}
    }
    if(collectkeys){array<int,27> ids{};for(auto&v:beam)if(v.step==total)for(auto&w:v.worlds)expandworld(v,w,0,ids,oraclekeys);}
   }
  }
 }catch(Timeout&){status="CAPPED_TIME";}catch(MemoryCap&){status="CAPPED_MEMORY";}
 diagnostics(out,best,status,counts,dropped,keycount,bindingcount,exact,truthlive,lost,suffixdepth);
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 begun=Clock::now();assert(argc>=8);string mode=argv[1];packet(argv[2]);auto fixed=readfixed(argv[3]);invrows.resize(allrows.size());for(int id=0;id<int(allrows.size());++id)for(int s=0;s<n;++s)invrows[id][allrows[id][s]]=s;limitseconds=stod(argv[6]);
 if(mode=="oracle"){lp.assign(27+27*27+27*27*27+27*27*27*27,-1.);collectkeys=true;bindsearch(fixed,argv[4],0,false);KeySet brute;array<int,27>ids=fixed;long long tested=0;function<void(int)>recur=[&](int x){if(x<a){if(fixed[x]>=0){ids[x]=fixed[x];recur(x+1);}else for(int id:legalids[x]){ids[x]=id;recur(x+1);}return;}vector<int>q(n);iota(q.begin(),q.end(),0);do{++tested;if(physical(q,ids))brute.insert(tuplekey(q,ids));}while(next_permutation(q.begin(),q.end()));};recur(0);bool pass=oraclekeys==brute&&!brute.empty();ofstream f(argv[4]);f<<"{\"status\":\""<<(pass?"PASS":"FAIL")<<"\",\"tree_keys\":"<<oraclekeys.size()<<",\"brute_keys\":"<<brute.size()<<",\"brute_trials\":"<<tested<<",\"seconds\":"<<seconds()<<"}\n";f.close();assert(pass);return 0;}
 lmread(argv[5]);if(argc>8){ifstream f(argv[8]);truthq.resize(n);for(int&x:truthq)f>>x;for(int x=0;x<a;++x){Row r{};iota(r.begin(),r.end(),0);for(int j=0;j<n;++j){int z;f>>z;r[j]=z;}truthids[x]=rowid(r);assert(truthids[x]>=0);}truthtext.resize(m);for(int b=0;b<m;++b){truthtext[b].resize(lens[b]);for(int&x:truthtext[b])f>>x;}assert(f);}
 if(argc>9)memorylimit=stod(argv[9]);bindsearch(fixed,argv[4],stoi(argv[7]),mode=="prefix_witness");return 0;
}
