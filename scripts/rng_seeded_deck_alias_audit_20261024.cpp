// Compare seeded initial decks with the exact eighteen historical literal decks.
// Includes the frozen RNG/shuffle definitions; no ciphertext input is read.
#define main rng_search_main
#include "rng_seeded_decks_20261024.cpp"
#undef main
struct AuditOptions{int kind=0,variant=0,x=0,y=0,seconds=300;u32 hi=16777216;std::string decks,extras,out;};
template<int K>int audit(const AuditOptions&o){
 std::ifstream f(o.decks,std::ios::binary);int n;f.read((char*)&n,4);std::array<std::vector<std::pair<int,P>>,N>buckets;
 for(int i=0;i<n;++i){P p;f.read((char*)p.data(),N);buckets[p[0]].push_back({i,p});}if(!f)throw std::runtime_error("literal decks");
 std::vector<u32>extra;std::ifstream e(o.extras);u64 s;while(e>>s)extra.push_back(u32(s));
 u64 total=u64(o.hi)+extra.size();std::atomic<u64>next{0},done{0},hits{0};std::atomic<bool>expired{false};std::mutex mu;std::ofstream out(o.out+".hits.jsonl");
 auto start=std::chrono::steady_clock::now(),end=start+std::chrono::seconds(o.seconds);
 auto worker=[&](){for(;;){u64 a=next.fetch_add(1024);if(a>=total)return;if(std::chrono::steady_clock::now()>end){expired=true;return;}u64 b=std::min(a+1024,total);for(u64 j=a;j<b;++j){u32 seed=j<o.hi?u32(j):extra[j-o.hi];RNG<K>r(seed,o.x,o.y);P p=ident();shuffle(p.data(),N,r,o.variant);for(const auto&candidate:buckets[p[0]])if(p==candidate.second){++hits;std::lock_guard<std::mutex>lock(mu);out<<"{\"seed\":"<<seed<<",\"literal_deck\":"<<candidate.first<<"}"<<std::endl;}}done+=b-a;}};
 std::vector<std::thread>ts;for(int i=0;i<16;++i)ts.emplace_back(worker);for(auto&t:ts)t.join();double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 std::ofstream result(o.out+".json");result<<"{\"kind\":"<<K<<",\"variant\":"<<o.variant<<",\"x\":"<<o.x<<",\"y\":"<<o.y<<",\"requested_seeds\":"<<total<<",\"completed_seeds\":"<<done<<",\"literal_deck_matches\":"<<hits<<",\"seconds\":"<<elapsed<<",\"timeout_seconds\":"<<o.seconds<<",\"expired\":"<<(expired?"true":"false")<<"}\n";
 std::cout<<"deck alias audit K"<<K<<" v"<<o.variant<<" xy"<<o.x<<','<<o.y<<" seeds="<<done<<" matches="<<hits<<" seconds="<<elapsed<<std::endl;return 0;
}
int main(int argc,char**argv){try{AuditOptions o;for(int i=1;i<argc;i+=2){std::string a=argv[i],v=argv[i+1];if(a=="--kind")o.kind=std::stoi(v);else if(a=="--variant")o.variant=std::stoi(v);else if(a=="--x")o.x=std::stoi(v);else if(a=="--y")o.y=std::stoi(v);else if(a=="--hi")o.hi=std::stoul(v);else if(a=="--seconds")o.seconds=std::stoi(v);else if(a=="--decks")o.decks=v;else if(a=="--extras")o.extras=v;else if(a=="--out")o.out=v;else throw std::runtime_error("audit argument");}
#define AUDIT(K) case K:return audit<K>(o)
 switch(o.kind){AUDIT(0);AUDIT(1);AUDIT(2);AUDIT(3);AUDIT(4);AUDIT(5);AUDIT(6);}return 2;
#undef AUDIT
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 3;}}
