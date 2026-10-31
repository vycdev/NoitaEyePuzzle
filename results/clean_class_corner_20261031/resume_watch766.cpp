#include <libproc.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <chrono>
#include <string>
#include <fstream>
#include <iostream>
using namespace std;
int main(int argc,char**argv){
 cout<<"766_NATIVE_WATCH_ENTRY"<<endl;if(argc!=2)return 2;
 string stage=argv[1],D="results/clean_class_corner_20261031/",G=D+"generated/";
 string code="print('766_BOOT',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=['results/key_selected_return_20261031/boot754.py','results/clean_class_corner_20261031/resume766.py','"+stage+"'];runpy.run_path(sys.argv[0],run_name='__main__')";
 for(int attempt=0;attempt<3;attempt++){
  int out[2],in[2];pipe(out);pipe(in);pid_t pid=fork();
  if(pid==0){dup2(in[0],0);dup2(out[1],1);dup2(out[1],2);close(in[1]);close(out[0]);close(in[0]);close(out[1]);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)nullptr);_exit(127);}
  close(in[0]);close(in[1]);close(out[1]);ofstream(G+stage+"_worker.pid")<<pid<<endl;
  ofstream log(G+stage+"_native_launch"+to_string(attempt)+".log",ios::app);auto start=chrono::steady_clock::now();bool checked=false,stalled=false;int status=0;
  while(true){
   fd_set rf;FD_ZERO(&rf);FD_SET(out[0],&rf);timeval tv{2,0};int rc=select(out[0]+1,&rf,nullptr,nullptr,&tv);
   if(rc>0){char b[8192];ssize_t n=read(out[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();}}
   if(waitpid(pid,&status,WNOHANG)==pid)break;
   double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
   if(!checked&&wall>=90){checked=true;rusage_info_v0 ri{};int code=proc_pid_rusage(pid,RUSAGE_INFO_V0,(rusage_info_t*)&ri);double cpu=double(ri.ri_user_time+ri.ri_system_time)/1e9;
    if(!code&&cpu<1){kill(pid,SIGTERM);waitpid(pid,&status,0);stalled=true;ofstream w(D+"WATCHDOG.jsonl",ios::app);w<<"{\"event\":\"STARTUP_STALL\",\"tag\":\""<<stage<<"\",\"attempt\":"<<attempt<<",\"cpu\":"<<cpu<<",\"wall\":"<<wall<<",\"native_watch\":true}"<<endl;break;}
    if(code){ofstream w(D+"WATCHDOG.jsonl",ios::app);w<<"{\"event\":\"CPU_QUERY_DENIED\",\"tag\":\""<<stage<<"\",\"attempt\":"<<attempt<<"}"<<endl;}
   }
  }
  char b[8192];ssize_t n;while((n=read(out[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(out[0]);
  if(!stalled)return WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
 }
 return 3;
}
