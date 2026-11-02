#define main original_main948
#include "jlp948_native.cpp"
#undef main
static void masks(ostream&o,const vector<Mask>&ds){o<<"[";for(size_t i=0;i<ds.size();i++){if(i)o<<",";o<<"[";Mask m=ds[i];bool sep=false;while(m){int p=first(m);m&=m-1;if(sep)o<<",";sep=true;o<<p;}o<<"]";}o<<"]";}
int main(int argc,char**argv){try{if(argc!=5)return 2;Solver s;s.readinput(argv[1]);s.start=chrono::steady_clock::now();ifstream f(argv[2]);
 int B;f>>B;if(B!=s.B)return 4;for(int b=0;b<B;b++){int n;f>>n;s.plain[b].resize(n);for(int&a:s.plain[b])f>>a;}
 auto pre=s.labeldom;vector<Mask> edges(s.A*s.N);for(int a=0;a<s.A;a++)for(int p=0;p<s.N;p++)edges[a*s.N+p]=s.image(a,p);
 if(!s.infer())return 5;auto inferred=s.inferred;bool ok=s.paths();ofstream o(argv[3]);o<<"{\"passed\":"<<(ok?"true":"false")<<",\"before\":";masks(o,pre);o<<",\"after\":";masks(o,s.labeldom);o<<",\"edges\":";masks(o,edges);o<<",\"inferred\":[";
 for(int b=0;b<B;b++){if(b)o<<",";o<<"[";for(size_t t=0;t<inferred[b].size();t++){if(t)o<<",";o<<inferred[b][t];}o<<"]";}
 o<<"],\"path_cuts\":"<<s.labelpathcuts<<",\"hall_cuts\":"<<s.hallcuts<<"}\n";
 // Production finalizer mode: external trusted witness must survive every cut
 // and the domains must retain a perfect matching; a failed audit earns no pass.
 if(string(argv[4])!="-"){ifstream w(argv[4]);vector<int>D(s.N);for(int&c:D)w>>c;vector<int>mt;bool valid=ok&&s.matching(mt);for(int p=0;p<s.N;p++)valid&=D[p]>=0&&D[p]<s.N&&(s.labeldom[D[p]]&bit(p));if(!valid)return 6;}
 return ok?0:6;
 }catch(const exception&e){cerr<<e.what()<<"\n";return 3;}}
