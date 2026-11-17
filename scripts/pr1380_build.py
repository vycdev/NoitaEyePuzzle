from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/lb1370_refill.cpp').read_text()
s=s.replace('#define main frozen_1298_main\n#include "tt1298_search.cpp"\n#undef main','#include <stdexcept>\n#include "pr1380_support.h"')
s=s.replace(' uint64_t nodes=0,',' uint64_t expansion_hash=1469598103934665603ull, stop_nodes=0; bool logpath=false; ofstream pathlog;\n void hashword(uint64_t v){for(int i=0;i<8;++i){expansion_hash^=(v&255);expansion_hash*=1099511628211ull;v>>=8;}}\n void observe(int depth,uint64_t serial){hashword(depth);hashword(serial);for(Mask z:d)hashword(z);if(logpath){uint32_t dd=depth;pathlog.write((char*)&dd,4);for(int p=0;p<a+1;++p)for(int r=0;r<n;++r){Mask z=d[ix(p,r)];pathlog.write((char*)&z,4);}}}\n uint64_t nodes=0,')
s=s.replace('   int bv=prefix_choice();','   observe(depth,st->serial);if(stop_nodes&&nodes>=stop_nodes){status="NODE_SLICE";return;}\n   int bv=prefix_choice();')
s=s.replace('  o<<"{\\"frontier_cap\\":', '  o<<"{\\"expansion_hash\\":"<<expansion_hash<<",\\"frontier_cap\\":')
s=s.replace('if((propops&255)==0&&elapsed()>=cap)throw Stop();','if((propops&255)==0){struct rusage rr{};getrusage(RUSAGE_SELF,&rr);if(rr.ru_maxrss>3ull*1024*1024*1024)throw runtime_error("RSS_CAP_3_GIB");if(elapsed()>=cap)throw Stop();}')
# Both copies have only observational additions to the unchanged search.
base=s
start=base.index('int main(int argc,char**argv)')
main=r'''int main(int argc,char**argv){if(argc<3)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];s.branch_all=false;
 for(int i=3;i<argc;++i){string arg=argv[i];if(arg=="--nodes")s.stop_nodes=stoull(argv[++i]);if(arg=="--logpath"){s.logpath=true;s.pathlog.open(s.out+".path.bin",ios::binary);}}
 try{s.read(argv[1]);s.run();}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
'''
(R/'scripts/pr1380_baseline.cpp').write_text(base[:start]+main)
insert=r'''
 bool probe_mode=false;int probe_parity=0;string domainpath="-";uint64_t tested_rows=0,tested_cells=0,rejected_rows=0,rejected_cells=0;int empty_letter=-1;
 bool compatible(int x,const vector<int>&row){for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((row[r]+1)%n))))return false;return true;}
 bool compact_rows(){for(int x=0;x<a;++x){auto&bank=catalogue[x];bank.erase(remove_if(bank.begin(),bank.end(),[&](const auto&r){return !compatible(x,r);}),bank.end());if(bank.empty()){empty_letter=x;return false;}}return true;}
 void probe_output(){
  compact_rows();ofstream bank(out+".bank");bank<<n<<' '<<a<<'\n';for(auto&rows:catalogue){bank<<rows.size()<<'\n';for(auto&row:rows){for(int v:row)bank<<v<<' ';bank<<'\n';}}
  ofstream dom(out+".domains",ios::binary);dom.write((char*)d.data(),d.size()*sizeof(Mask));
  ofstream o(out);o.precision(17);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<"{\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<fixed()<<",\"empty_letter\":"<<empty_letter<<",\"tested_rows\":"<<tested_rows<<",\"tested_cells\":"<<tested_cells<<",\"rejected_rows\":"<<rejected_rows<<",\"rejected_cells\":"<<rejected_cells<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<"}\n";
 }
 void probe_run(){
  // Each worker uses a frozen snapshot. Every removal follows a completed
  // contradiction with the original propagator. Incomplete trials are undone.
  try{
   rootok=propagate();if(!rootok){status="UNSAT";probe_output();return;}
   if(domainpath!="-"){ifstream dom(domainpath,ios::binary);vector<Mask>old(d.size());dom.read((char*)old.data(),old.size()*sizeof(Mask));if(!dom)throw runtime_error("bad domains");for(size_t v=0;v<d.size();++v)if(!reduce(v,old[v])){rootok=false;break;}if(rootok)rootok=propagate();}
   if(!rootok||!compact_rows()){status="UNSAT";probe_output();return;}
   trail.clear();
   for(int x=1;x<a;++x)if(x%2==probe_parity){
    for(size_t j=0;j<catalogue[x].size();){
     if(elapsed()>=cap)throw Stop();auto row=catalogue[x][j];size_t mark=trail.size();bool ok=true;
     try{for(int r=0;r<n;++r)if(!assign(x,r,(row[r]+1)%n)){ok=false;break;}if(ok)ok=propagate();}catch(Stop&){undo(mark);throw;}
     undo(mark);++tested_rows;
     if(!ok){catalogue[x].erase(catalogue[x].begin()+j);++rejected_rows;schedule(x);if(!propagate()){rootok=false;status="UNSAT";probe_output();return;}trail.clear();}else ++j;
    }
   }
   // Q's hidden name cells, including the two nonreader card labels. Forward
   // assignments also impose their inverse assignment through reduce().
   for(int r=0;r<n;++r)if(r%2==probe_parity){int v=ix(a,r);Mask opts=d[v];if(pc(opts)<2)continue;
    while(opts){int y=bit(opts);opts&=opts-1;if(!(d[v]&(Mask(1)<<y)))continue;if(elapsed()>=cap)throw Stop();size_t mark=trail.size();bool ok;
     try{ok=reduce(v,Mask(1)<<y)&&propagate();}catch(Stop&){undo(mark);throw;}undo(mark);++tested_cells;
     if(!ok){++rejected_cells;if(!reduce(v,full&~(Mask(1)<<y))||!propagate()){rootok=false;status="UNSAT";probe_output();return;}trail.clear();}
    }
   }
   status="ROUND_DONE";
  }catch(Stop&){status="CAPPED";}probe_output();
 }
'''
pos=s.index(' void run(){');s=s[:pos]+insert+s[pos:]
start=s.index('int main(int argc,char**argv)')
pmain=main.replace('if(arg=="--nodes")','if(arg=="--probe"){s.probe_mode=true;s.probe_parity=stoi(argv[++i]);s.domainpath=argv[++i];}if(arg=="--domains")s.domainpath=argv[++i];if(arg=="--nodes")').replace('s.read(argv[1]);s.run();','s.read(argv[1]);if(s.probe_mode)s.probe_run();else{if(s.domainpath!="-"){ifstream f(s.domainpath,ios::binary);vector<Mask>ds(s.d.size());f.read((char*)ds.data(),ds.size()*sizeof(Mask));if(!f)throw runtime_error("bad domains");for(size_t v=0;v<ds.size();++v)if(!s.reduce(v,ds[v])){s.rootok=false;s.status="UNSAT";s.output();return 0;}}s.run();}')
(R/'scripts/pr1380_refill.cpp').write_text(s[:start]+pmain)
