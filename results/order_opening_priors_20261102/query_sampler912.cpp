#define main sampler912_original_main
#include "sampler912.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=9){std::cerr<<"law alpha order seed n query-file output-json sample-mode\n";return 2;}
 int law=std::stoi(argv[1]),alpha=std::stoi(argv[2]),oc=std::stoi(argv[3]);uint64_t seed=std::stoull(argv[4]),n=std::stoull(argv[5]);
 std::ifstream q(argv[6]);std::unordered_map<Key,int,Hash>lookup;std::vector<Key>keys;Key k;while(q>>k[0]){for(int j=1;j<8;j++)q>>k[j];lookup[k]=keys.size();keys.push_back(k);}if(keys.size()!=50)return 3;
 auto start=std::chrono::steady_clock::now();std::mt19937_64 rng(seed);std::vector<uint64_t>counts(51);
 for(uint64_t i=0;i<n;i++){auto key=draw(law,alpha,oc,rng);auto it=lookup.find(key);counts[it==lookup.end()?50:it->second]++;}
 std::ofstream f(argv[7]);f<<std::setprecision(17)<<"{\"n\":"<<n<<",\"seed\":"<<seed<<",\"counts\":[";for(int i=0;i<51;i++){if(i)f<<',';f<<counts[i];}f<<"],\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
}
