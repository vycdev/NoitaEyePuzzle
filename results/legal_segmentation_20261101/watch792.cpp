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
// Task-local adaptation of watch790.cpp: forward interruptions, always wait4.
using namespace std;
static volatile sig_atomic_t pending=0;
static void interrupted(int s){pending=s;}
int main(int argc,char**argv){
 if(argc<4)return 2;
 signal(SIGALRM,SIG_IGN);alarm(0);signal(SIGINT,interrupted);signal(SIGTERM,interrupted);signal(SIGHUP,interrupted);
 string D="results/legal_segmentation_20261101/",tag=argv[1],script=argv[3];double cap=stod(argv[2]);
 string code="print('792_BOOT_ENTRY',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.path.insert(0,'results/legal_segmentation_20261101');sys.argv=['results/key_selected_return_20261031/boot754.py','"+script+"'";
 for(int i=4;i<argc;i++)code+=",'"+string(argv[i])+"'";
 code+="];runpy.run_path(sys.argv[0],run_name='__main__')";
 for(int attempt=0;attempt<3;attempt++){
 int p[2];if(pipe(p))return 90;pid_t pid=fork();if(pid<0)return 91;
 if(!pid){setpgid(0,0);close(p[0]);dup2(p[1],1);dup2(p[1],2);close(p[1]);alarm(0);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)nullptr);_exit(127);}
 close(p[1]);auto start=chrono::steady_clock::now();ofstream log(D+"generated/"+tag+"_"+to_string(attempt)+".log");bool checked=false,stall=false,capped=false,collected=false,cpuerror=false,demo=false;int status=0,forwarded=0;rusage usage{};
 while(!collected){fd_set fs;FD_ZERO(&fs);FD_SET(p[0],&fs);timeval tv{0,100000};if(select(p[0]+1,&fs,nullptr,nullptr,&tv)>0){char b[8192];auto n=read(p[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();}}
 auto w=wait4(pid,&status,WNOHANG,&usage);if(w==pid){collected=true;break;}if(w<0&&errno!=EINTR)return 92;
 double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 if(tag=="interrupt_demo"&&!demo&&wall>=1){demo=true;raise(SIGTERM);}
 if(pending){forwarded=pending;pending=0;kill(-pid,forwarded);}
 if(!checked&&wall>=90){checked=true;rusage_info_v0 ri{};int rc=proc_pid_rusage(pid,RUSAGE_INFO_V0,(rusage_info_t*)&ri);if(rc){cpuerror=true;}else{double cpu=(ri.ri_user_time+ri.ri_system_time)/1e9;stall=cpu<1;}}
 if(cpuerror||stall||wall>=cap){capped=wall>=cap;kill(-pid,SIGKILL);pid_t w;do{w=wait4(pid,&status,0,&usage);}while(w<0&&errno==EINTR);if(w!=pid)return 93;collected=true;}}
 char b[8192];ssize_t n;while((n=read(p[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(p[0]);
 double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();double cpu=usage.ru_utime.tv_sec+usage.ru_utime.tv_usec/1e6+usage.ru_stime.tv_sec+usage.ru_stime.tv_usec/1e6;
 ofstream f(D+"generated/"+tag+"_"+to_string(attempt)+".watch.json");f<<"{\"collected\":true,\"cpu_seconds\":"<<cpu<<",\"wall_seconds\":"<<wall<<",\"forwarded_signal\":"<<forwarded<<",\"startup_stall\":"<<(stall?"true":"false")<<",\"cpu_error\":"<<(cpuerror?"true":"false")<<",\"capped\":"<<(capped?"true":"false")<<",\"status\":"<<status<<"}\n";
 if(!stall)return cpuerror?94:capped?124:WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
 }return 95;
}
