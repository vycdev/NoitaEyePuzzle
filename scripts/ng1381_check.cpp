// Replay each learned forbidden combination against the exact original root.
#define main ng1381_original_main
#include "ng1381_refill.cpp"
#undef main
#include <sstream>
int main(int argc,char**argv){if(argc!=5)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];uint64_t checked=0;s.cap=stod(argv[4]);
 try{s.read(argv[1]);s.cap=stod(argv[4]);ifstream f(string(argv[1])+".audit");if(!f)throw runtime_error("missing audit spec");string path,domain;getline(f,path);getline(f,domain);if(!domain.empty()&&domain!="-"){ifstream dom(domain,ios::binary);vector<Mask>ds(s.d.size());dom.read((char*)ds.data(),ds.size()*sizeof(Mask));if(!dom)throw runtime_error("bad audit domains");for(size_t v=0;v<ds.size();++v)if(!s.reduce(v,ds[v]))throw runtime_error("bad audit domain root");}if(!s.propagate())throw runtime_error("bad audit root");auto root=s.d;s.clearq();s.trail.clear();
 ifstream ng(path);if(!ng)throw runtime_error("missing nogoods");string line;
 while(getline(ng,line)){if(s.elapsed()>=s.cap)throw Stop();for(char&c:line)if(c<'0'||c>'9')c=' ';istringstream ss(line);int v;uint32_t mask;s.d=root;s.clearq();s.trail.clear();bool ok=true;while(ss>>v>>mask){if(ok)ok=s.reduce(v,mask);}if(ok)ok=s.propagate();if(ok)throw runtime_error("UNSOUND_NOGOOD");++checked;s.clearq();s.trail.clear();}
 struct rusage ru{};getrusage(RUSAGE_SELF,&ru);ofstream o(argv[2]);o<<"{\"status\":\"PASS\",\"elapsed_seconds\":"<<s.elapsed()<<",\"nogoods_replayed\":"<<checked<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<"}\n";
 }catch(Stop&){ofstream o(argv[2]);o<<"{\"status\":\"CAPPED\",\"elapsed_seconds\":"<<s.elapsed()<<",\"nogoods_replayed\":"<<checked<<"}\n";}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
