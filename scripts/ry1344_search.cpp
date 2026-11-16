// ROWSETS1344: synthetic reset-card puzzle, lazy move domains.
// A text/name node holds a union of Cartesian row sets. This retains correlations
// between ambiguous letters without charging tied move choices to the text beam.
#define main inherited_mf1322_main
#include "mf1322_beam.cpp"
#undef main
#include <functional>
#include <set>
#include <sstream>
vector<Row> allrows;
vector<vector<int>> legalids;
vector<vector<int>> rankct;
array<int,32> atreader;
Clock::time_point begun;
double seconds(){return chrono::duration<double>(Clock::now()-begun).count();}
struct Node {
 State s;array<int,27> ids{};array<int,9> ticks{},waiting{};
 int step=0,pending=-1,eventbody=0;
};
struct Stop {bool live;Node node;};
long long trials=0,emissions=0,dead=0,namebranches=0,pruned=0;
void rawcatalogue(){
 Row id{};iota(id.begin(),id.end(),0);allrows={id};
 auto add=[&](vector<int>s,vector<int>v){Row r=id;for(int i=0;i<int(s.size());++i)r[s[i]]=v[i];allrows.push_back(r);};
 for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
  add({x,y,z},{y,z,x});add({x,y,z},{z,x,y});
  for(int t=z+1;t<n;++t){add({x,y,z,t},{y,x,t,z});add({x,y,z,t},{z,t,x,y});add({x,y,z,t},{t,z,y,x});}
 }
 legalids.assign(a,{});for(int x=0;x<a;++x)for(int i=0;i<int(allrows.size());++i)
  if((x||i==0)&&rowlegal(allrows[i],x))legalids[x].push_back(i);
 atreader.fill(-1);for(int x=0;x<a;++x)atreader[rs[x]]=x;
}

void packet(const string&path){
 ifstream f(path);f>>n>>a>>m;assert(n<=32&&a<=27&&m<=9);rs.resize(a);for(int&x:rs)f>>x;
 ct.resize(m);crib.resize(m);lens.resize(m);offsets.resize(m);total=0;clocks.clear();
 for(int b=0;b<m;++b){f>>lens[b];offsets[b]=total;total+=lens[b];ct[b].resize(lens[b]);crib[b].resize(lens[b]);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}
 assert(f&&total<=1100);for(int t=0;t<*max_element(lens.begin(),lens.end());++t)for(int b=0;b<m;++b)if(t<lens[b])clocks.emplace_back(b,t);rawcatalogue();
}
array<int,27> readfixed(const string&path){array<int,27> out;out.fill(-1);ifstream f(path);for(int x=0;x<a;++x)f>>out[x];assert(f&&out[0]==0);return out;}
void lmread(const string&path){lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream f(path,ios::binary);f.read((char*)lp.data(),lp.size()*sizeof(double));assert(f);}
void vec(ostream&f,const vector<int>&v){f<<'[';for(int i=0;i<int(v.size());++i){if(i)f<<',';f<<v[i];}f<<']';}
vector<int> names(const Node&v){vector<int> q(n),free;for(int y=0;y<n;++y)if(v.s.inverse[y]<0)free.push_back(y);int z=0;for(int c=0;c<n;++c)q[c]=v.s.names[c]<0?free[z++]:v.s.names[c];return q;}
void output(const string&path,const Node&v,string status,int generations,int maxwidth){
 ofstream f(path);f.precision(17);f<<"{\"status\":\""<<status<<"\",\"seconds\":"<<seconds()<<",\"depth\":"<<v.step<<",\"complete\":"<<(v.step==total&&v.pending<0?"true":"false")<<",\"score\":"<<v.s.score<<",\"lm\":"<<v.s.lm<<",\"trials\":"<<trials<<",\"emissions\":"<<emissions<<",\"deaths\":"<<dead<<",\"name_branches\":"<<namebranches<<",\"generations\":"<<generations<<",\"width\":"<<maxwidth<<",\"key\":{\"q\":";
 vec(f,names(v));f<<",\"T\":[";for(int x=0;x<a;++x){if(x)f<<',';int id=v.ids[x]<0?legalids[x][0]:v.ids[x];vector<int> r;for(int s=0;s<n;++s)r.push_back(allrows[id][s]);vec(f,r);}f<<"]},\"plaintext\":[";
 for(int b=0;b<m;++b){if(b)f<<',';vector<int> text;for(int t=0;t<lens[b];++t)text.push_back(v.s.text[offsets[b]+t]==255?-1:v.s.text[offsets[b]+t]);vec(f,text);}f<<"]}\n";
}

using KeySet=set<vector<int>>;
vector<int> tuplekey(const vector<int>&q,const array<int,27>&ids){vector<int>z=q;for(int x=0;x<a;++x)z.push_back(ids[x]);return z;}
bool physical(const vector<int>&q,const array<int,27>&ids){
 array<Row,27> push{};for(int x=0;x<a;++x)for(int s=0;s<n;++s)push[x][(allrows[ids[x]][s]+1)%n]=s;
 for(int b=0;b<m;++b){vector<int>pos(n);for(int c=0;c<n;++c)pos[q[c]]=c;
  for(int t=0;t<lens[b];++t){int x=atreader[pos[ct[b][t]]];if(x<0||(crib[b][t]>=0&&crib[b][t]!=x))return false;for(int&v:pos)v=push[x][v];}
 }return true;
}
void completekey(Node v,KeySet&keys){
 for(int x=0;x<a;++x)if(v.ids[x]<0){for(int id:legalids[x]){v.ids[x]=id;completekey(v,keys);}return;}
 vector<int>freec,freeg,q(n);for(int c=0;c<n;++c)if(v.s.names[c]<0)freec.push_back(c);else q[c]=v.s.names[c];
 for(int y=0;y<n;++y)if(v.s.inverse[y]<0)freeg.push_back(y);
 do{for(int i=0;i<int(freec.size());++i)q[freec[i]]=freeg[i];keys.insert(tuplekey(q,v.ids));}while(next_permutation(freeg.begin(),freeg.end()));
}

#include <deque>
#include <unordered_map>
#include <map>
struct VHash {size_t operator()(const vector<int>&v)const{size_t h=0;for(int x:v)h=(h^size_t(x+1))*1099511628211ULL;return h;}};
struct Domain {vector<int> ids;array<vector<pair<int,int>>,64> groups;};
deque<Domain> domains;
unordered_map<vector<int>,int,VHash> domainids;
vector<Row> invrows;
vector<int> variables;
int rowid(const Row&r){for(int i=0;i<int(allrows.size());++i)if(allrows[i]==r)return i;return -1;}
double limitseconds=1e9;
long long operations=0,partitions=0,worldpeak=0,largest_true_split=0;
map<pair<int,int>,int> tiedevents;
array<int,27> queryties{};
int peakset=0;
struct Timeout {};
void tick(){if((++operations&4095)==0&&seconds()>=limitseconds)throw Timeout();}
int intern(vector<int> ids){
 auto it=domainids.find(ids);if(it!=domainids.end())return it->second;
 int id=domains.size();peakset=max(peakset,int(ids.size()));
 domainids.emplace(ids,id);Domain d;d.ids=std::move(ids);domains.push_back(std::move(d));return id;
}
const vector<pair<int,int>>& groups(int id,int pos,bool push){
 int slot=pos+32*push;auto &cached=domains[id].groups[slot];if(!cached.empty())return cached;
 array<vector<int>,32> parts;
 for(int row:domains[id].ids){tick();int value=push?invrows[row][(pos+n-1)%n]:(allrows[row][pos]+1)%n;parts[value].push_back(row);}
 vector<pair<int,int>> made;for(int z=0;z<n;++z)if(!parts[z].empty())made.emplace_back(z,parts[z].size()==domains[id].ids.size()?id:intern(std::move(parts[z])));
 cached=std::move(made);if(cached.size()>1)++partitions;return cached;
}
using World=array<int,27>;
struct Lazy {State s;vector<World> worlds;int step=0;};
array<int,27> truthids;vector<int> truthq;vector<vector<int>> truthtext;
bool contains(const World&w){for(int x=0;x<a;++x)if(!binary_search(domains[w[x]].ids.begin(),domains[w[x]].ids.end(),truthids[x]))return false;return true;}
bool contains(const Lazy&v){for(auto&w:v.worlds)if(contains(w))return true;return false;}
bool trueinterpretation(const Lazy&v){
 if(truthq.empty())return false;
 for(int c=0;c<n;++c)if(v.s.names[c]>=0&&v.s.names[c]!=truthq[c])return false;
 for(int k=0;k<v.step;++k){auto[b,t]=clocks[k];if(v.s.text[offsets[b]+t]!=truthtext[b][t])return false;}
 return true;
}
void compress(vector<World>&ws){
 if(ws.size()<2)return;
 sort(ws.begin(),ws.end());ws.erase(unique(ws.begin(),ws.end()),ws.end());
 // Union boxes that differ in one factor. Repeating after each successful pass
 // makes read paths that return the same card one lazily narrowed set again.
 bool changed=true;int passes=0;
 while(changed&&passes++<3){changed=false;
  for(int x:variables){
   tick();sort(ws.begin(),ws.end(),[&](const World&u,const World&v){for(int j=0;j<a;++j)if(j!=x&&u[j]!=v[j])return u[j]<v[j];return u[x]<v[x];});
   vector<World> out;out.reserve(ws.size());
   for(size_t i=0;i<ws.size();){size_t e=i+1;while(e<ws.size()){bool same=true;for(int j=0;j<a;++j)if(j!=x&&ws[i][j]!=ws[e][j]){same=false;break;}if(!same)break;++e;}
    World w=ws[i];if(e>i+1){vector<int> ids;for(size_t k=i;k<e;++k){auto&z=domains[ws[k][x]].ids;ids.insert(ids.end(),z.begin(),z.end());}sort(ids.begin(),ids.end());ids.erase(unique(ids.begin(),ids.end()),ids.end());w[x]=intern(std::move(ids));changed=true;}
    out.push_back(w);i=e;
   }ws.swap(out);
  }
 }
 worldpeak=max(worldpeak,(long long)ws.size());
}
Lazy startlazy(const array<int,27>&fixed){
 Lazy v;v.s.names.fill(-1);v.s.inverse.fill(-1);v.s.text.fill(255);World w{};
 variables.clear();for(int x=0;x<a;++x){w[x]=intern(fixed[x]<0?legalids[x]:vector<int>{fixed[x]});if(fixed[x]<0)variables.push_back(x);}v.worlds.push_back(w);return v;
}
// Follow just the card being read. A row set is partitioned only on a queried
// transition. The final card buckets reunite equal-content alternatives.
void follow(const Lazy&v,int b,int t,int pos,bool push,World w,const function<void(int,World&&)>&done){
 tick();int end=push?t>=int(v.step?lens[b]:0):t<0;
 // In push mode the caller supplies the current body clock separately below.
 (void)end;
 if(t<0){done(pos,std::move(w));return;}
 int x=v.s.text[offsets[b]+t];assert(x>=0&&x<a);
 auto parts=groups(w[x],pos,push);bool hastruth=trueinterpretation(v)&&contains(w);
 if(parts.size()>1&&hastruth)queryties[x]=max(queryties[x],int(domains[w[x]].ids.size()));
 for(auto [z,d]:parts){World q=w;q[x]=d;follow(v,b,t-1,z,push,std::move(q),done);}
}
void forward(const Lazy&v,int b,int t,int stop,int pos,World w,const function<void(int,World&&)>&done){
 tick();if(t==stop){done(pos,std::move(w));return;}int x=v.s.text[offsets[b]+t];assert(x<a);
 auto parts=groups(w[x],pos,true);bool hastruth=trueinterpretation(v)&&contains(w);
 if(parts.size()>1&&hastruth)queryties[x]=max(queryties[x],int(domains[w[x]].ids.size()));
 for(auto[z,d]:parts){World q=w;q[x]=d;forward(v,b,t+1,stop,z,std::move(q),done);}
}
vector<Lazy> successors(const Lazy&v){
 auto[b,t]=clocks[v.step];int y=ct[b][t],known=crib[b][t];map<pair<int,int>,vector<World>> buckets;
 auto accept=[&](int x,int card,World&&w){if(x<0||(known>=0&&x!=known))return;if(v.s.names[card]>=0&&v.s.names[card]!=y)return;if(v.s.inverse[y]>=0&&v.s.inverse[y]!=card)return;buckets[{x,card}].push_back(std::move(w));};
 auto finishquery=[&](bool track,const set<int>&values){if(track&&values.size()>1)for(int x=0;x<a;++x)if(queryties[x]){largest_true_split=max(largest_true_split,(long long)queryties[x]);auto key=make_pair(v.step+1,x);tiedevents[key]=max(tiedevents[key],queryties[x]);}};
 if(v.s.inverse[y]>=0){int card=v.s.inverse[y];for(auto&w:v.worlds){bool track=trueinterpretation(v)&&contains(w);queryties.fill(0);set<int>values;forward(v,b,0,t,card,w,[&](int pos,World&&q){if(track)values.insert(pos);accept(atreader[pos],card,std::move(q));});finishquery(track,values);}}
 else for(int x=0;x<a;++x)if(known<0||known==x)for(auto&w:v.worlds){bool track=trueinterpretation(v)&&contains(w);queryties.fill(0);set<int>values;follow(v,b,t-1,rs[x],false,w,[&](int card,World&&q){if(track)values.insert(card);accept(x,card,std::move(q));});finishquery(track,values);}
 vector<Lazy> out;out.reserve(buckets.size());
 for(auto&kv:buckets){auto[x,card]=kv.first;compress(kv.second);Lazy z;z.s=v.s;z.step=v.step+1;z.worlds=std::move(kv.second);
  z.s.names[card]=y;z.s.inverse[y]=card;double lm=letterlp(z.s,b,t,x);z.s.lm+=lm;z.s.score+=64.+(known>=0?20.:0.)+lm;z.s.known+=known>=0;z.s.text[offsets[b]+t]=x;z.s.context[b]=(z.s.context[b]*27+x)%(27*27*27);out.push_back(std::move(z));}
 return out;
}
Node concrete(const Lazy&v){Node z;z.s=v.s;z.step=v.step;z.pending=-1;z.ids.fill(-1);auto&w=v.worlds[0];for(int x=0;x<a;++x)z.ids[x]=domains[w[x]].ids[0];return z;}
void save_lazy(const string&path,const Lazy&v,const string&status,const vector<int>&counts,int maxnodes,long long dropped){
 string temp=path+".partial";output(temp,concrete(v),status,v.step,maxnodes);ifstream in(temp);string s((istreambuf_iterator<char>(in)),{});s.erase(s.find_last_of('}'));
 vector<int> sorted=counts;sort(sorted.begin(),sorted.end());double median=sorted.empty()?0:sorted[sorted.size()/2];
 ofstream f(path);f<<s<<",\"peak_nodes\":"<<maxnodes<<",\"median_nodes\":"<<median<<",\"peak_set_size\":"<<peakset<<",\"peak_boxes_per_node\":"<<worldpeak<<",\"selected_boxes\":"<<v.worlds.size()<<",\"domain_objects\":"<<domains.size()<<",\"partitions\":"<<partitions<<",\"operations\":"<<operations<<",\"pruned_text_nodes\":"<<dropped<<",\"largest_true_split_set\":"<<largest_true_split<<",\"node_counts\":";vec(f,counts);f<<"}\n";remove(temp.c_str());
}
void lazysearch(const array<int,27>&fixed,const string&out,int w,bool witness){
 Lazy best=startlazy(fixed);vector<Lazy> beam{best};vector<int>counts{1};int peak=1;long long dropped=0;string status="CAPPED";ofstream trace(out+".events.jsonl");
 try{for(int step=0;step<total;++step){
  vector<Lazy> next;for(auto&v:beam){auto kids=successors(v);for(auto&z:kids){if(z.s.score>best.s.score)best=z;next.push_back(std::move(z));}}
  if(next.empty()){status=dropped?"CAPPED_BEAM":"EXHAUSTED_EXACT";break;}
  stable_sort(next.begin(),next.end(),[](const Lazy&u,const Lazy&v){return u.s.score>v.s.score;});
  int before=next.size();bool truebefore=false,trueafter=false;
  for(auto&z:next)if(trueinterpretation(z)&&contains(z))truebefore=true;
  if(witness){vector<Lazy> selected;for(auto&z:next)if(trueinterpretation(z)&&contains(z))selected.push_back(std::move(z));assert(!selected.empty());next.swap(selected);}
  if(w>0&&int(next.size())>w){dropped+=next.size()-w;next.resize(w);}
  for(auto&z:next)if(trueinterpretation(z)&&contains(z))trueafter=true;
  if(witness)assert(trueafter);
  beam.swap(next);counts.push_back(beam.size());peak=max(peak,int(beam.size()));
  long long boxes=0;for(auto&z:beam){boxes+=z.worlds.size();worldpeak=max(worldpeak,(long long)z.worlds.size());}
  trace<<"{\"event\":"<<step+1<<",\"seconds\":"<<seconds()<<",\"before_prune\":"<<before<<",\"nodes\":"<<beam.size()<<",\"boxes\":"<<boxes<<",\"truth_checked\":"<<(!truthq.empty()?"true":"false")<<",\"truth_before_prune\":"<<(truebefore?"true":"false")<<",\"truth_retained\":"<<(trueafter?"true":"false")<<"}\n";trace.flush();
  if((step+1)%20==0){cerr<<"READ "<<step+1<<" seconds "<<seconds()<<" nodes "<<beam.size()<<" boxes "<<boxes<<" domains "<<domains.size()<<endl;save_lazy(out,best,"RUNNING",counts,peak,dropped);}
  if(step+1==total){best=beam[0];status=witness?"WITNESS_PASS":"COMPLETE";}
  if(seconds()>=limitseconds)throw Timeout();
 }}catch(Timeout&){status="CAPPED";}
 save_lazy(out,best,status,counts,peak,dropped);
 ofstream ties(out+".ties.jsonl");for(auto&kv:tiedevents){auto[event,x]=kv.first;int count=kv.second;ties<<"{\"event\":"<<event<<",\"letter\":"<<x<<",\"raw_rows\":"<<allrows.size()<<",\"reader_legal_rows\":"<<legalids[x].size()<<",\"tied_set_size\":"<<count<<",\"raw_rank_low\":1,\"raw_rank_high\":"<<count<<",\"reader_legal_rank_low\":1,\"reader_legal_rank_high\":"<<count<<"}\n";}
}
void expandworld(const Lazy&v,const World&w,int x,array<int,27>&ids,KeySet&keys){
 if(x<a){for(int id:domains[w[x]].ids){ids[x]=id;expandworld(v,w,x+1,ids,keys);}return;}
 Node z=concrete(v);z.ids=ids;completekey(z,keys);
}
void lazyoracle(const array<int,27>&fixed,const string&out){
 vector<Lazy>beam{startlazy(fixed)};for(int step=0;step<total;++step){vector<Lazy>next;for(auto&v:beam){auto kids=successors(v);for(auto&z:kids)next.push_back(std::move(z));}beam.swap(next);}
 KeySet tree,brute;array<int,27>ids=fixed;for(auto&v:beam)for(auto&w:v.worlds)expandworld(v,w,0,ids,tree);
 long long tested=0;function<void(int)> recur=[&](int x){if(x<a){if(fixed[x]>=0){ids[x]=fixed[x];recur(x+1);}else for(int id:legalids[x]){ids[x]=id;recur(x+1);}return;}vector<int>q(n);iota(q.begin(),q.end(),0);do{++tested;if(physical(q,ids))brute.insert(tuplekey(q,ids));}while(next_permutation(q.begin(),q.end()));};recur(0);
 bool pass=tree==brute&&!tree.empty();ofstream f(out);f<<"{\"status\":\""<<(pass?"PASS":"FAIL")<<"\",\"tree_keys\":"<<tree.size()<<",\"brute_keys\":"<<brute.size()<<",\"brute_trials\":"<<tested<<",\"text_nodes\":"<<beam.size()<<",\"seconds\":"<<seconds()<<"}\n";f.close();assert(pass);
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 begun=Clock::now();assert(argc>=6);string mode=argv[1];packet(argv[2]);auto fixed=readfixed(argv[3]);
 invrows.resize(allrows.size());for(int id=0;id<int(allrows.size());++id)for(int s=0;s<n;++s)invrows[id][allrows[id][s]]=s;
 limitseconds=argc>6?stod(argv[6]):180;
 if(mode=="oracle"){lp.assign(27+27*27+27*27*27+27*27*27*27,-1.);lazyoracle(fixed,argv[4]);return 0;}
 lmread(argv[5]);bool witness=mode=="witness";
 if(witness)assert(argc>8);
 if(argc>8){ifstream f(argv[8]);truthq.resize(n);for(int&x:truthq)f>>x;for(int x=0;x<a;++x){Row r{};iota(r.begin(),r.end(),0);for(int j=0;j<n;++j){int z;f>>z;r[j]=z;}truthids[x]=rowid(r);assert(truthids[x]>=0);}truthtext.resize(m);for(int b=0;b<m;++b){truthtext[b].resize(lens[b]);for(int&x:truthtext[b])f>>x;}assert(f);}
 lazysearch(fixed,argv[4],stoi(argv[7]),witness);return 0;
}
