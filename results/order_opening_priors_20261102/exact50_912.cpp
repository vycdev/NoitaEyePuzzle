// Complete finite top-fifty ranking; the parent/depth envelope proves pruning.
#define main sampler912_original_main
#include "sampler912.cpp"
#undef main
#include <functional>
#include <map>
#include <queue>
struct Record{std::array<uint16_t,8> key{};double score[4]={};int shape=0;};
struct Shape{int n=1;std::vector<int>kids;double weight=1,ratio=1;std::array<double,136>suffix{};};
static std::vector<Shape>shapes(1);
static std::map<std::vector<int>,int>shapeids;
static std::vector<Record>table[512];
static const int alphas[4]={0,1,2,4};
static double betaW[4][512][9],qq[136],pp[9];
static uint64_t roots=0,evaluated[4][3]={},pruned[4][3]={};
static double maxpruned[4][3]={},norms[4]={},normc[4]={};
struct Entry{double p;Key key;};
struct EntryGreater{bool operator()(const Entry&a,const Entry&b)const{return a.p==b.p?a.key>b.key:a.p>b.p;}};
static std::priority_queue<Entry,std::vector<Entry>,EntryGreater>heaps[4][3];
static int getshape(std::vector<int>kids){
 std::sort(kids.begin(),kids.end());auto it=shapeids.find(kids);if(it!=shapeids.end())return it->second;
 Shape s;s.kids=kids;s.n=0;double prod=1;for(int id:kids){s.n+=shapes[id].n;prod*=shapes[id].weight;}
 int e=kids.size()-1;s.weight=prod*pp[e]*qq[s.n-1]/(1-qq[s.n-1]);
 for(int d=134;d>=0;d--){double w=(d<96?pp[e]:1)*std::pow(qq[d],e);for(int id:kids)if(id)w*=shapes[id].suffix[d+1];s.suffix[d]=s.suffix[d+1]+w;}
 s.ratio=s.suffix[0]/(s.weight/qq[s.n-1]);int id=shapes.size();shapes.push_back(s);shapeids[kids]=id;return id;
}
static void emit(int mask,const std::vector<int>&blocks,const std::vector<const Record*>&combo,const double*nodecoef){
 Record out;int pos=0;std::vector<int>sk;for(int b=0;b<4;b++)out.score[b]=nodecoef[b];
 for(auto r:combo){sk.push_back(r->shape);for(auto k:r->key)if(k)out.key[pos++]=k;for(int b=0;b<4;b++)out.score[b]*=r->score[b];}
 out.key[pos++]=mask;std::sort(out.key.begin(),out.key.end());out.shape=getshape(sk);
 for(int b=0;b<4;b++)out.score[b]*=pp[blocks.size()-1]*qq[__builtin_popcount((unsigned)mask)-1]/(1-qq[__builtin_popcount((unsigned)mask)-1]);
 if(mask!=511){table[mask].push_back(out);return;}
 roots++;
 for(int ai=0;ai<4;ai++){
  double p=out.score[ai]/qq[8],y=p-normc[ai],t=norms[ai]+y;normc[ai]=(t-norms[ai])-y;norms[ai]=t;
  double upper=p*shapes[out.shape].ratio*1.00001;
  for(int oc=0;oc<3;oc++){
   auto &heap=heaps[ai][oc];if(heap.size()==50&&upper<heap.top().p/1.00001){pruned[ai][oc]++;maxpruned[ai][oc]=std::max(maxpruned[ai][oc],upper);continue;}
   Key key{};for(int j=0;j<8;j++)for(int b=0;b<9;b++)if(out.key[j]&(1<<b))key[j]|=1<<orders[oc][b];std::sort(key.begin(),key.end());
   double actual=copy_probability912(key.data(),orders[oc],alphas[ai]);evaluated[ai][oc]++;
   if(heap.size()<50)heap.push({actual,key});else if(actual>heap.top().p||(actual==heap.top().p&&key>heap.top().key)){heap.pop();heap.push({actual,key});}
  }
 }
}
static void partition_done(int mask,const std::vector<int>&blocks){
 if(blocks.size()<2)return;double coef[4]={1,1,1,1};int first=__builtin_ctz((unsigned)mask);
 for(int b:blocks){int j=__builtin_ctz((unsigned)b);if(j==first)continue;for(int ai=0;ai<4;ai++)coef[ai]*=betaW[ai][mask][j];}
 std::vector<const Record*>combo;
 std::function<void(int)>rec=[&](int i){if(i==(int)blocks.size()){emit(mask,blocks,combo,coef);return;}for(auto &r:table[blocks[i]]){combo.push_back(&r);rec(i+1);combo.pop_back();}};rec(0);
}
static void partitions(int mask){
 std::vector<int>bits;for(int b=0;b<9;b++)if(mask&(1<<b))bits.push_back(1<<b);std::vector<int>groups;
 std::function<void(int)>rec=[&](int i){if(i==(int)bits.size()){partition_done(mask,groups);return;}int bit=bits[i],n=groups.size();for(int j=0;j<n;j++){groups[j]|=bit;rec(i+1);groups[j]^=bit;}groups.push_back(bit);rec(i+1);groups.pop_back();};rec(0);
}
int main(int argc,char**argv){
 if(argc!=2){std::cerr<<"output-json\n";return 2;}auto start=std::chrono::steady_clock::now();qq[0]=pp[0]=1;for(int i=1;i<136;i++)qq[i]=qq[i-1]*12./13.;for(int i=1;i<9;i++)pp[i]=pp[i-1]/13.;
 for(int ai=0;ai<4;ai++)for(int mask=1;mask<512;mask++)for(int b=1;b<9;b++){double den=0,num=0;for(int a=0;a<b;a++){double w=std::pow(double(b-a),-alphas[ai]);den+=w;if(mask&(1<<a))num+=w;}betaW[ai][mask][b]=num/den;}
 uint64_t proper=0;
 for(int mask=1;mask<512;mask++){
  if(__builtin_popcount((unsigned)mask)==1){Record r;for(double &x:r.score)x=1;table[mask].push_back(r);}
  else partitions(mask);
  if(mask!=511)proper+=table[mask].size();
  if(mask%64==0)std::cerr<<"mask="<<mask<<" proper_records="<<proper<<" seconds="<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
 }
 if(roots!=12818912){std::cerr<<"enumeration count failed "<<roots<<'\n';return 3;}
 for(double n:norms)if(std::abs(n-1)>1e-9){std::cerr<<"uncapped normalization failed "<<std::setprecision(17)<<n<<'\n';return 4;}
 std::ofstream f(argv[1]);f<<std::setprecision(17)<<"{\"status\":\"PASS\",\"enumerated_root_topologies\":"<<roots<<",\"proper_records\":"<<proper<<",\"unlabelled_shapes\":"<<shapes.size()<<",\"rounding_cushion\":1.00001,\"uncapped_normalizations\":[";
 for(int ai=0;ai<4;ai++){if(ai)f<<',';f<<norms[ai];}f<<"],\"settings\":[";bool comma=false;
 for(int ai=0;ai<4;ai++)for(int oc=0;oc<3;oc++){
  if(comma)f<<',';comma=true;auto heap=heaps[ai][oc];double threshold=heap.top().p;std::vector<Entry>top;while(!heap.empty()){top.push_back(heap.top());heap.pop();}std::reverse(top.begin(),top.end());
  f<<"{\"alpha\":"<<alphas[ai]<<",\"order\":"<<oc<<",\"evaluated\":"<<evaluated[ai][oc]<<",\"pruned\":"<<pruned[ai][oc]<<",\"maximum_pruned_upper_bound\":"<<maxpruned[ai][oc]<<",\"minimum_top50_probability\":"<<threshold<<",\"top\":[";
  for(int j=0;j<50;j++){if(j)f<<',';f<<"{\"key\":";list(f,top[j].key);f<<",\"probability\":"<<top[j].p<<'}';}f<<"]}";
 }
 f<<"],\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
}
