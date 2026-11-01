#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <mach/mach_time.h>
#include <libproc.h>
#include <unistd.h>
#include <signal.h>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <cerrno>
using namespace std;
volatile sig_atomic_t pending=0;void receive(int s){pending=s;}
int main(int argc,char**argv){if(argc<4)return 2;alarm(0);signal(SIGALRM,SIG_IGN);for(int s:{SIGINT,SIGTERM,SIGHUP})signal(s,receive);string D="results/delayed_encoding_redteam_20261101/",tag=argv[1];double cap=stod(argv[2]);
string code="print('799_BOOT_ENTRY',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.path.insert(0,'"+D+"');sys.argv=['results/key_selected_return_20261031/boot754.py'";for(int i=3;i<argc;i++)code+=",'"+string(argv[i])+"'";code+="];runpy.run_path(sys.argv[0],run_name='__main__')";
int pipes[2];if(pipe(pipes))return 90;pid_t child=fork();if(child==0){close(pipes[0]);dup2(pipes[1],1);dup2(pipes[1],2);close(pipes[1]);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)0);_exit(127);}close(pipes[1]);auto start=chrono::steady_clock::now();int status=0,forwarded=0;bool stalled=false,checked=false;double startup=-1; rusage usage{};ofstream log(D+"generated/"+tag+".log");
while(true){fd_set set;FD_ZERO(&set);FD_SET(pipes[0],&set);timeval tv{0,100000};if(select(pipes[0]+1,&set,nullptr,nullptr,&tv)>0){char b[16384];ssize_t n=read(pipes[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();}}pid_t w=wait4(child,&status,WNOHANG,&usage);if(w==child)break;if(w<0&&errno!=EINTR)return 91;double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();if(tag=="interrupt"&&wall>=1&&!forwarded)pending=SIGTERM;if(pending){forwarded=pending;pending=0;kill(child,forwarded);}if(!checked&&wall>=90){checked=true;rusage_info_v0 ri{};if(proc_pid_rusage(child,RUSAGE_INFO_V0,(rusage_info_t*)&ri))return 92;mach_timebase_info_data_t tb;mach_timebase_info(&tb);startup=(ri.ri_user_time+ri.ri_system_time)*double(tb.numer)/tb.denom/1e9;stalled=startup<1;if(stalled)kill(child,SIGTERM);}if(wall>=cap)kill(child,SIGTERM);}
char b[16384];ssize_t n;while((n=read(pipes[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(pipes[0]);double cpu=usage.ru_utime.tv_sec+usage.ru_utime.tv_usec/1e6+usage.ru_stime.tv_sec+usage.ru_stime.tv_usec/1e6;ofstream receipt(D+"generated/"+tag+".launch.json");receipt<<"{\"collected\":true,\"cpu_seconds\":"<<cpu<<",\"status\":"<<status<<",\"forwarded\":"<<forwarded<<",\"startup_cpu_seconds\":"<<startup<<",\"startup_stall\":"<<(stalled?"true":"false")<<"}\n";return WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);}
