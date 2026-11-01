#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <libproc.h>
#include <unistd.h>
#include <signal.h>
#include <cerrno>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
using namespace std;
static volatile sig_atomic_t received=0;
static void handler(int s){received=s;}
int main(int argc,char**argv){
 if(argc<4)return 2;
 const string D="results/native_segmentation_anchors_20261101/";
 string tag=argv[1],mode=argv[3];double cap=stod(argv[2]);bool demo=mode=="interrupt_demo";
 signal(SIGALRM,SIG_IGN);alarm(0);signal(SIGTERM,handler);signal(SIGINT,handler);
 string code="print('803_BOOT_ENTRY',flush=True);import faulthandler;faulthandler.enable();import signal;signal.alarm(0);import sys,runpy;sys.argv=['results/key_selected_return_20261031/boot754.py','"+D+"run803.py','"+mode+"'];runpy.run_path(sys.argv[0],run_name='__main__')";
 for(int attempt=0;attempt<3;attempt++){
  int fd[2];if(pipe(fd))return 90;pid_t pid=fork();if(pid<0)return 91;
  if(!pid){setpgid(0,0);signal(SIGTERM,SIG_DFL);signal(SIGINT,SIG_DFL);close(fd[0]);dup2(fd[1],1);dup2(fd[1],2);close(fd[1]);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)nullptr);_exit(127);}
  close(fd[1]);auto start=chrono::steady_clock::now();ofstream log(D+"generated/"+tag+"_"+to_string(attempt)+".log");bool checked=false,stall=false,capped=false,cpuerror=false,forwarded=false,demo_sent=false;int status=0;rusage ru{};
  for(;;){
   fd_set fs;FD_ZERO(&fs);FD_SET(fd[0],&fs);timeval tv{0,200000};int r=select(fd[0]+1,&fs,nullptr,nullptr,&tv);
   if(r>0){char buf[8192];auto n=read(fd[0],buf,sizeof buf);if(n>0){log.write(buf,n);log.flush();cout.write(buf,n);cout.flush();}}
   auto w=wait4(pid,&status,WNOHANG,&ru);if(w==pid)break;if(w<0&&errno!=EINTR)return 92;
   double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
   if(demo&&!demo_sent&&wall>=1){demo_sent=true;raise(SIGTERM);}
   if(received&&!forwarded){kill(-pid,received);forwarded=true;}
   rusage_info_v0 ri{};int rc=proc_pid_rusage(pid,RUSAGE_INFO_V0,(rusage_info_t*)&ri);
   if(rc&&errno!=ESRCH){cpuerror=true;}
   // Worker creates no descendants: this is its complete inclusive CPU.
   double cpu=rc?0:(ri.ri_user_time+ri.ri_system_time)/1e9;
   if(!checked&&wall>=90){checked=true;stall=!rc&&cpu<1;}
   if(cpuerror||stall||cpu>=cap||wall>=cap+90||(forwarded&&wall>=10)){
    capped=cpu>=cap||wall>=cap+90;kill(-pid,SIGKILL);pid_t done;do{done=wait4(pid,&status,0,&ru);}while(done<0&&errno==EINTR);if(done!=pid)return 93;break;
   }
  }
  char buf[8192];ssize_t n;while((n=read(fd[0],buf,sizeof buf))>0){log.write(buf,n);cout.write(buf,n);}close(fd[0]);
  double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();double cpu=ru.ru_utime.tv_sec+ru.ru_utime.tv_usec/1e6+ru.ru_stime.tv_sec+ru.ru_stime.tv_usec/1e6;
  ofstream receipt(D+"generated/"+tag+"_"+to_string(attempt)+".watch.json");receipt<<"{\"collected\":true,\"cpu_seconds\":"<<cpu<<",\"wall_seconds\":"<<wall<<",\"startup_stall\":"<<(stall?"true":"false")<<",\"capped\":"<<(capped?"true":"false")<<",\"cpu_error\":"<<(cpuerror?"true":"false")<<",\"forwarded\":"<<(forwarded?"true":"false")<<",\"signal\":"<<received<<",\"status\":"<<status<<",\"descendants_created_by_child\":0}\n";
  if(!stall)return cpuerror?94:capped?124:WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
 }
 return 95;
}
