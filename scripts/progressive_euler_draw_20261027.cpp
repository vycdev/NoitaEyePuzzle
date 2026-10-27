#define main frozen_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main
int main(int argc,char**argv){try{
 if(argc!=4)throw runtime_error("packet output seed");
 ifstream f(argv[1]);int n,m;f>>n>>m;mt19937_64 rng(stoull(argv[3]));
 ofstream o(argv[2]);o<<n<<" "<<m<<"\n";
 for(int j=0;j<m;j++){
  int size,k;f>>size>>k;vector<int>x(size);for(int&v:x)f>>v;
  Euler sampler(vector<int>(x.begin()+k-1,x.end()),n);auto z=sampler.draw(rng);copy(z.begin(),z.end(),x.begin()+k-1);
  o<<size<<" "<<k<<"\n";for(int v:x)o<<v<<" ";o<<"\n";
 }
 if(!f)throw runtime_error("packet parse");return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
