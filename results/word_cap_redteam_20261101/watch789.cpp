#include <libproc.h>
#include <mach/mach_time.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <unistd.h>
#include <signal.h>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <cerrno>
using namespace std;
int main(int argc,char**argv){
 if(argc!=3)return 2;
 string mode=argv[1],base="results/word_cap_redteam_20261101/";
 double cap=stod(argv[2]);
 string code="print('789_BOOT',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=['results/key_selected_return_20261031/boot754.py','"+base+"independent789.py','"+mode+"'];runpy.run_path(sys.argv[0],run_name='__main__')";
 ofstream receipts(base+"WATCH.jsonl",ios::app);
 for(int attempt=0;attempt<3;attempt++){
  int out[2];if(pipe(out))return 4;pid_t pid=fork();
  if(pid==0){alarm(0);setpgid(0,0);dup2(out[1],1);dup2(out[1],2);close(out[0]);close(out[1]);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)nullptr);_exit(127);}
  if(pid<0)return 5;close(out[1]);
  ofstream log(base+"generated/"+mode+"_"+to_string(attempt)+".log");
  auto start=chrono::steady_clock::now();bool checked=false,stalled=false,capped=false,collected=false;int status=0;rusage usage{};
  while(true){
   fd_set f;FD_ZERO(&f);FD_SET(out[0],&f);timeval tv{1,0};
   if(select(out[0]+1,&f,nullptr,nullptr,&tv)>0){char b[8192];ssize_t n=read(out[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();}}
   pid_t got=wait4(pid,&status,WNOHANG,&usage);if(got==pid){collected=true;break;}if(got<0&&errno!=EINTR)break;
   double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
   if(!checked&&wall>=90){checked=true;rusage_info_v0 ri{};mach_timebase_info_data_t tb;mach_timebase_info(&tb);int rc=proc_pid_rusage(pid,RUSAGE_INFO_V0,(rusage_info_t*)&ri);double cpu=double(ri.ri_user_time+ri.ri_system_time)*tb.numer/tb.denom/1e9;if(!rc&&cpu<1)stalled=true;}
   if(wall>=cap)capped=true;
   if(stalled||capped){kill(pid,SIGKILL);pid_t got;do{got=wait4(pid,&status,0,&usage);}while(got<0&&errno==EINTR);collected=got==pid;break;}
  }
  char b[8192];ssize_t n;while((n=read(out[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(out[0]);
  double cpu=usage.ru_utime.tv_sec+usage.ru_utime.tv_usec/1e6+usage.ru_stime.tv_sec+usage.ru_stime.tv_usec/1e6;
  double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();int ec=collected?(WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status)):126;
  receipts<<"{\"mode\":\""<<mode<<"\",\"attempt\":"<<attempt<<",\"wall\":"<<wall<<",\"cpu\":"<<cpu<<",\"collected\":"<<(collected?"true":"false")<<",\"startup_stall\":"<<(stalled?"true":"false")<<",\"capped\":"<<(capped?"true":"false")<<",\"exit\":"<<ec<<"}"<<endl;
  if(!collected)return 126;if(stalled)continue;return ec;
 }return 3;
}
