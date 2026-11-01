#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <libproc.h>
#include <mach/mach_time.h>
#include <unistd.h>
#include <signal.h>
#include <cerrno>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
// Only the fork-returned child is signalled/read/waited. No process discovery.
// Workers have no children; the lifecycle fixture cooperatively reaps its tree.
using namespace std;
static volatile sig_atomic_t pending=0;
static void interrupted(int s){pending=s;}
static string quote(string s){string t="'";for(char c:s){if(c=='\\'||c=='\'')t+='\\';t+=c;}return t+"'";}
int main(int argc,char**argv){
 if(argc<5)return 2;
 signal(SIGALRM,SIG_IGN);alarm(0);
 signal(SIGINT,interrupted);signal(SIGTERM,interrupted);signal(SIGHUP,interrupted);
 string D="results/delayed_rung_reissue_20261101/",tag=argv[1],script=argv[4];double wallcap=stod(argv[2]);int relaunch=stoi(argv[3]);if(relaunch<0||relaunch>2)return 3;
 string code="print('795_BOOT_ENTRY',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.path.insert(0,"+quote(D)+");sys.argv=['results/key_selected_return_20261031/boot754.py',"+quote(script);
 for(int i=5;i<argc;i++)code+=","+quote(argv[i]);
 code+="];runpy.run_path(sys.argv[0],run_name='__main__')";
 mach_timebase_info_data_t tb;mach_timebase_info(&tb);
 for(int attempt=0;attempt<=relaunch;attempt++){
 int p[2];if(pipe(p))return 90;pid_t pid=fork();if(pid<0)return 91;
 if(!pid){close(p[0]);dup2(p[1],1);dup2(p[1],2);close(p[1]);alarm(0);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)nullptr);_exit(127);}
 close(p[1]);auto start=chrono::steady_clock::now();ofstream log(D+"generated/"+tag+"_"+to_string(attempt)+".log");
 bool checked=false,stall=false,capped=false,collected=false,cpuerror=false,demo=false,eof=false;int status=0,forwarded=0;rusage usage{};double sampled=-1;
 while(!collected){
  fd_set fs;FD_ZERO(&fs);if(!eof)FD_SET(p[0],&fs);timeval tv{0,100000};int nfd=eof?0:p[0]+1;
  if(select(nfd,&fs,nullptr,nullptr,&tv)>0&&!eof){char b[8192];auto n=read(p[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();}else if(n==0)eof=true;}
  auto w=wait4(pid,&status,WNOHANG,&usage);if(w==pid){collected=true;break;}if(w<0&&errno!=EINTR)return 92;
  double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
  if(tag=="control_interrupt"&&!demo&&wall>=1){demo=true;raise(SIGTERM);}
  if(pending){forwarded=pending;pending=0;kill(pid,forwarded);}
  if(!checked&&wall>=90){checked=true;rusage_info_v0 ri{};int rc=proc_pid_rusage(pid,RUSAGE_INFO_V0,(rusage_info_t*)&ri);if(rc)cpuerror=true;else{sampled=(ri.ri_user_time+ri.ri_system_time)*(double)tb.numer/tb.denom/1e9;stall=sampled<1;}}
  // Hard wall collection applies to child-free workers only. Tree fixture uses
  // cooperative signal handling and its descendants return before the root.
  if(cpuerror||stall||wall>=wallcap){capped=wall>=wallcap;kill(pid,SIGKILL);pid_t z;do{z=wait4(pid,&status,0,&usage);}while(z<0&&errno==EINTR);if(z!=pid)return 93;collected=true;}
 }
 char b[8192];ssize_t n;while((n=read(p[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(p[0]);
 double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();double cpu=usage.ru_utime.tv_sec+usage.ru_utime.tv_usec/1e6+usage.ru_stime.tv_sec+usage.ru_stime.tv_usec/1e6;
 ofstream f(D+"generated/"+tag+"_"+to_string(attempt)+".watch.json");f.precision(12);f<<"{\"collected\":true,\"pid\":"<<pid<<",\"cpu_seconds\":"<<cpu<<",\"wall_seconds\":"<<wall<<",\"sampled_cpu_seconds\":"<<sampled<<",\"mach_numer\":"<<tb.numer<<",\"mach_denom\":"<<tb.denom<<",\"forwarded_signal\":"<<forwarded<<",\"startup_stall\":"<<(stall?"true":"false")<<",\"cpu_error\":"<<(cpuerror?"true":"false")<<",\"wall_capped\":"<<(capped?"true":"false")<<",\"status\":"<<status<<"}\n";
 if(!stall)return cpuerror?94:capped?124:WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
 }return 95;
}
