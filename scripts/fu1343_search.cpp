// FIRSTUSE1343: synthetic reset-card puzzle. Exact transitions, bounded event beam.
// Reuse the unchanged 1322 emission score and fixed-move decoder as a reference.
#define main inherited_mf1322_main
#include "mf1322_beam.cpp"
#undef main
#include <functional>
#include <queue>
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
Node initial(const array<int,27>&ids){
 Node v;v.ids=ids;v.waiting.fill(-1);v.s.names.fill(-1);v.s.inverse.fill(-1);v.s.text.fill(255);
 for(int b=0;b<m;++b)iota(v.s.deck[b].begin(),v.s.deck[b].end(),0);return v;
}
vector<int> choices(const Node&v){
 int b=v.eventbody,t=v.ticks[b];int y=ct[b][t],known=crib[b][t];vector<int> out;
 if(v.s.inverse[y]>=0){
  int card=v.s.inverse[y],pos=0;while(pos<n&&v.s.deck[b][pos]!=card)++pos;
  if(pos<n&&atreader[pos]>=0&&(known<0||known==atreader[pos]))out.push_back(atreader[pos]);
 }else{
  for(int x=0;x<a;++x)if((known<0||known==x)&&v.s.names[v.s.deck[b][rs[x]]]<0)out.push_back(x);
 }return out;
}
void applybody(Node&v,int b,int id){
 Row old=v.s.deck[b];const Row&r=allrows[id];
 for(int s=0;s<n;++s)v.s.deck[b][s]=old[(r[s]+1)%n];v.waiting[b]=-1;
}
void applymove(Node&v,int id){
 int x=v.pending;assert(x>=0);v.ids[x]=id;
 for(int b=0;b<m;++b)if(v.waiting[b]==x)applybody(v,b,id);v.pending=-1;
}
void emit(Node&v,int x){
 int b=v.eventbody,t=v.ticks[b];int y=ct[b][t],card=v.s.deck[b][rs[x]];
 assert((v.s.names[card]<0||v.s.names[card]==y)&&(v.s.inverse[y]<0||v.s.inverse[y]==card));
 v.s.names[card]=y;v.s.inverse[y]=card;double lm=letterlp(v.s,b,t,x);
 v.s.lm+=lm;v.s.score+=64.+(crib[b][t]>=0?20.:0.)+lm;v.s.known+=crib[b][t]>=0;
 v.s.text[offsets[b]+t]=x;v.s.context[b]=(v.s.context[b]*27+x)%(27*27*27);++v.step;++v.ticks[b];++emissions;
 if(v.ids[x]<0)v.waiting[b]=x;else applybody(v,b,v.ids[x]);v.pending=-1;
}
Stop advance(Node v){
 // Each reset message advances independently until blocked by its next unknown
 // move. Name bindings remain shared and injective across all nine messages.
 while(true){
  int b=-1;for(int j=0;j<m;++j)if(v.waiting[j]<0&&v.ticks[j]<lens[j]&&(b<0||v.ticks[j]<v.ticks[b]))b=j;
  if(b<0){
   int first=-1;for(int j=0;j<m;++j)if(v.waiting[j]>=0&&(first<0||v.ticks[j]<v.ticks[first]))first=j;
   v.pending=first<0?-1:v.waiting[first];return {true,v};
  }
  v.eventbody=b;
  auto xs=choices(v);if(xs.empty()){++dead;return {false,v};}
  if(xs.size()>1){v.pending=-2;return {true,v};}emit(v,xs[0]);
 }
}
bool better(const Node&x,const Node&y){return x.s.score>y.s.score;}
void prune(vector<Node>&v,int w){
 if(w>0&&int(v.size())>w){pruned+=v.size()-w;stable_sort(v.begin(),v.end(),better);v.resize(w);}
}
// Resolve only name bindings; return at the next first-use move, death, or end.
vector<Node> look(Node v,int w,Node&best){
 vector<Node> work{v},ends;
 while(!work.empty()){
  vector<Node> next;
  for(auto&u:work){
   u.pending=u.pending==-2?-1:u.pending;Stop st=advance(u);
   if(st.node.s.score>best.s.score)best=st.node;
   if(!st.live)continue;
   if(st.node.pending!=-2){ends.push_back(std::move(st.node));continue;}
   auto xs=choices(st.node);namebranches+=xs.size();
   for(int x:xs){Node z=st.node;z.pending=-1;emit(z,x);next.push_back(std::move(z));}
  }
  prune(next,w);prune(ends,w);work.swap(next);
 }return ends;
}
int rowid(const Row&r){for(int i=0;i<int(allrows.size());++i)if(allrows[i]==r)return i;return -1;}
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
void search(const array<int,27>&fixed,const string&out,double cap,int w){
 Node best=initial(fixed);auto beamnodes=look(best,w,best);int gen=0;string status="EXHAUSTED";
 while(!beamnodes.empty()){
 vector<Node> next;bool capped=false;
  for(auto&v:beamnodes){
   if(v.step==total&&v.pending<0){best=v;status="COMPLETE";output(out,best,status,gen,w);return;}
   assert(v.pending>=0);int x=v.pending;
   for(int id:legalids[x]){
    if((++trials&127)==0&&seconds()>=cap){capped=true;break;}
    Node z=v;z.ids[x]=id;applymove(z,id);auto ends=look(z,w,best);
    for(auto&end:ends)next.push_back(std::move(end));
    if(next.size()>size_t(4*w))prune(next,w);
   }if(capped)break;
  }
  prune(next,w);stable_sort(next.begin(),next.end(),better);++gen;
  cerr<<"EVENT "<<gen<<" seconds "<<seconds()<<" retained "<<next.size()<<" best_depth "<<best.step<<" trials "<<trials<<endl;
  if(capped){status="CAPPED";break;}beamnodes.swap(next);
 }if(status=="EXHAUSTED")status=pruned?"CAPPED_BEAM":"EXHAUSTED_EXACT";output(out,best,status,gen,w);
}
// Independent tiny oracle uses glyph positions and inverse (push) transitions.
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
void exactdfs(Node v,KeySet&keys){
 auto st=advance(v);if(!st.live)return;v=std::move(st.node);
 if(v.pending>=0){int x=v.pending;for(int id:legalids[x]){Node z=v;z.ids[x]=id;applymove(z,id);exactdfs(z,keys);}return;}
 if(v.step==total){completekey(v,keys);return;}
 assert(v.pending==-2);for(int x:choices(v)){Node z=v;z.pending=-1;emit(z,x);exactdfs(z,keys);}
}
void oracle(const array<int,27>&fixed,const string&out){
 KeySet tree,brute;exactdfs(initial(fixed),tree);array<int,27> ids=fixed;long long tested=0;
 function<void(int)> recur=[&](int x){
  if(x<a){if(ids[x]>=0){recur(x+1);return;}for(int id:legalids[x]){ids[x]=id;recur(x+1);}ids[x]=-1;return;}
  vector<int>q(n);iota(q.begin(),q.end(),0);do{++tested;if(physical(q,ids))brute.insert(tuplekey(q,ids));}while(next_permutation(q.begin(),q.end()));
 };recur(0);assert(tree==brute&&!tree.empty());
 ofstream f(out);f<<"{\"status\":\"PASS\",\"cards\":"<<n<<",\"letters\":"<<a<<",\"tree_keys\":"<<tree.size()<<",\"brute_keys\":"<<brute.size()<<",\"brute_trials\":"<<tested<<",\"seconds\":"<<seconds()<<"}\n";
}
void trace(const array<int,27>&fixed,const string&truth,const string&out,bool ranks,int w){
 ifstream f(truth);vector<int>q(n);for(int&x:q)f>>x;array<int,27> trueids;trueids.fill(-1);
 for(int x=0;x<a;++x){Row r{};iota(r.begin(),r.end(),0);for(int s=0;s<n;++s){int z;f>>z;r[s]=z;}trueids[x]=rowid(r);assert(trueids[x]>=0&&rowlegal(r,x));}
 vector<vector<int>>text(m);for(int b=0;b<m;++b){text[b].resize(lens[b]);for(int&x:text[b])f>>x;}assert(f);
 Node v=initial(fixed);ofstream report(out);report.precision(17);report<<"{\"status\":\"PASS\",\"rows\":[";bool comma=false;int nodes=0;
 while(true){
  // Follow the true interpretation through the same per-message frontier. This
  // oracle supplies truth only to the diagnostic trace, never to beam search.
  while(true){
   int b=-1;for(int j=0;j<m;++j)if(v.waiting[j]<0&&v.ticks[j]<lens[j]&&(b<0||v.ticks[j]<v.ticks[b]))b=j;
   if(b<0){int first=-1;for(int j=0;j<m;++j)if(v.waiting[j]>=0&&(first<0||v.ticks[j]<v.ticks[first]))first=j;v.pending=first<0?-1:v.waiting[first];break;}
   v.eventbody=b;int x=text[b][v.ticks[b]];auto xs=choices(v);assert(find(xs.begin(),xs.end(),x)!=xs.end());emit(v,x);
   for(int c=0;c<n;++c)assert(v.s.names[c]<0||v.s.names[c]==q[c]);assert(isfinite(v.s.score));
  }
  if(v.pending<0){assert(v.step==total);break;}
  if(v.pending>=0){
   int x=v.pending;++nodes;
   if(ranks){
    if(!rankct.empty())ct.swap(rankct);
    vector<double>scores(allrows.size(),-1e100);vector<int> live(allrows.size()),depth(allrows.size());
    for(int id:legalids[x]){Node z=v;z.ids[x]=id;applymove(z,id);Node best=z;auto ends=look(z,w,best);if(!ends.empty())scores[id]=max_element(ends.begin(),ends.end(),[](const Node&a,const Node&b){return a.s.score<b.s.score;})->s.score;depth[id]=best.step;live[id]=!ends.empty();++trials;}
    if(!rankct.empty())ct.swap(rankct);
    double s=scores[trueids[x]];int greater=0,equal=0,survive=0;for(int i=0;i<int(scores.size());++i){greater+=scores[i]>s+1e-8;equal+=abs(scores[i]-s)<1e-8;survive+=live[i];}
    if(rankct.empty())assert(live[trueids[x]]);
    if(comma)report<<',';comma=true;
    report<<"{\"letter\":"<<x<<",\"clock_event\":"<<v.step<<",\"true_id\":"<<trueids[x]<<",\"legal_rows\":"<<legalids[x].size()<<",\"rank_low\":"<<greater+1<<",\"rank_high\":"<<greater+equal<<",\"rank_mid\":"<<greater+(equal+1)/2.<<",\"tie_count\":"<<equal<<",\"lookahead_end\":"<<depth[trueids[x]]<<",\"live_rows\":"<<survive<<",\"true_live\":"<<(live[trueids[x]]?"true":"false")<<",\"score\":"<<s<<'}';report.flush();
   }
   v.ids[x]=trueids[x];applymove(v,trueids[x]);continue;
  }
 }
 assert(v.step==total);report<<"],\"characters\":"<<v.step<<",\"first_use_nodes\":"<<nodes<<",\"lm\":"<<v.s.lm<<",\"seconds\":"<<seconds()<<",\"trials\":"<<trials<<"}\n";
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 begun=Clock::now();assert(argc>=6);string mode=argv[1];packet(argv[2]);auto fixed=readfixed(argv[3]);
 if(mode=="oracle"){lp.assign(27+27*27+27*27*27+27*27*27*27,-1.);oracle(fixed,argv[4]);return 0;}
 lmread(argv[5]);int w=argc>7?stoi(argv[7]):64;
 if(mode=="search"){search(fixed,argv[4],stod(argv[6]),w);return 0;}
 if(mode=="trace"||mode=="rank"){
  if(argc>8){ifstream f(argv[8]);rankct=ct;for(auto&r:rankct)for(int&x:r)f>>x;assert(f);}
  trace(fixed,argv[6],argv[4],mode=="rank",w);return 0;
 }
 return 2;
}
