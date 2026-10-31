#include <libproc.h>
#include <mach/mach_time.h>

#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <unistd.h>
#include <signal.h>
#include <chrono>
#include <string>
#include <fstream>
#include <iostream>
using namespace std;
int main(int argc,char**argv){
 cout<<"774_NATIVE_WATCH_ENTRY"<<endl;if(argc<4)return 2;
 string D="results/fair_packet_redteam_20261031/",tag=argv[1],script=argv[3];double cap=stod(argv[2]);
 string code="print('774_BOOT',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=['results/key_selected_return_20261031/boot754.py','"+script+"'";
 for(int i=4;i<argc;i++)code+=",'"+string(argv[i])+"'";code+="];runpy.run_path(sys.argv[0],run_name='__main__')";
 for(int attempt=0;attempt<3;attempt++){
 int out[2],in[2];pipe(out);pipe(in);pid_t pid=fork();
 if(pid==0){setpgid(0,0);dup2(in[0],0);dup2(out[1],1);dup2(out[1],2);close(in[1]);close(out[0]);close(in[0]);close(out[1]);execl("/Users/vycdev/eyeloop/venv/bin/python","python","-I","-S","-B","-c",code.c_str(),(char*)nullptr);_exit(127);}
 close(in[0]);close(in[1]);close(out[1]);ofstream log(D+"generated/"+tag+"_launch"+to_string(attempt)+".log");auto start=chrono::steady_clock::now();bool checked=false,stalled=false,capped=false,ready=false;int status=0;struct rusage usage{};
 while(true){fd_set rf;FD_ZERO(&rf);FD_SET(out[0],&rf);timeval tv{1,0};int rc=select(out[0]+1,&rf,nullptr,nullptr,&tv);if(rc>0){char b[8192];ssize_t n=read(out[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();if(string(b,n).find("774_CONTROLLER_READY")!=string::npos)ready=true;}}
 if(wait4(pid,&status,WNOHANG,&usage)==pid)break;double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 if(!checked&&!ready&&wall>=90){checked=true;rusage_info_v0 ri{};int result=proc_pid_rusage(pid,RUSAGE_INFO_V0,(rusage_info_t*)&ri);mach_timebase_info_data_t tb;mach_timebase_info(&tb);double cpu=double(ri.ri_user_time+ri.ri_system_time)*tb.numer/tb.denom/1e9;if(!result&&cpu<1){kill(-pid,SIGKILL);wait4(pid,&status,0,&usage);stalled=true;ofstream w(D+"STARTUP_STALLS.jsonl",ios::app);w<<"{\"event\":\"STARTUP_STALL\",\"tag\":\""<<tag<<"\",\"attempt\":"<<attempt<<",\"cpu\":"<<cpu<<",\"wall\":"<<wall<<"}"<<endl;break;}}
 if(cap>0&&wall>=cap){kill(-pid,SIGKILL);wait4(pid,&status,0,&usage);capped=true;break;}}
 char b[8192];ssize_t n;while((n=read(out[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(out[0]);double cpu=usage.ru_utime.tv_sec+usage.ru_utime.tv_usec/1e6+usage.ru_stime.tv_sec+usage.ru_stime.tv_usec/1e6;double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();ofstream receipt(D+"generated/"+tag+".watch.json");receipt<<"{\"cpu\":"<<cpu<<",\"wall\":"<<wall<<",\"capped\":"<<(capped?"true":"false")<<",\"stalled\":"<<(stalled?"true":"false")<<",\"attempt\":"<<attempt<<",\"exit\":"<<(WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status))<<"}"<<endl;
 if(!stalled)return capped?124:WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
 }return 3;}
