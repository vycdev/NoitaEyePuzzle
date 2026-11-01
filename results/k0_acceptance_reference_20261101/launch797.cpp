#include <sys/types.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <sys/select.h>
#include <unistd.h>
#include <signal.h>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <cerrno>
using namespace std;
static volatile sig_atomic_t interrupted=0;
static void forward(int s){interrupted=s;}
int main(int argc,char**argv){
 cout<<"797_LAUNCH_ENTRY"<<endl;
 if(argc<4)return 2;
 string D="results/k0_acceptance_reference_20261101/",tag=argv[1];
 double cap=stod(argv[2]);
 // Arguments are passed as argv to the isolated interpreter, never interpolated.
 string code="print('797_BOOT_ENTRY',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')";
 signal(SIGINT,forward);signal(SIGTERM,forward);signal(SIGHUP,forward);
 for(int attempt=0;attempt<3;attempt++){
  int out[2];if(pipe(out))return 3;
  pid_t pid=fork();if(pid<0)return 4;
  if(pid==0){
   setpgid(0,0);signal(SIGALRM,SIG_DFL);alarm(0);
   string hb=D+"generated/"+tag+".cpu";
   setenv("HEARTBEAT_PATH",hb.c_str(),1);
   dup2(out[1],1);dup2(out[1],2);close(out[0]);close(out[1]);
   vector<char*> args;
   args.push_back((char*)"/Users/vycdev/eyeloop/venv/bin/python");
   args.push_back((char*)"-I");args.push_back((char*)"-S");args.push_back((char*)"-B");
   args.push_back((char*)"-c");args.push_back((char*)code.c_str());
   args.push_back((char*)"results/key_selected_return_20261031/boot754.py");
   for(int i=3;i<argc;i++)args.push_back(argv[i]);args.push_back(nullptr);
   execv(args[0],args.data());_exit(127);
  }
  setpgid(pid,pid);close(out[1]);
  ofstream log(D+"generated/"+tag+"_"+to_string(attempt)+".log");
  auto start=chrono::steady_clock::now();bool checked=false,stalled=false,capped=false,sent=false;
  int status=0;struct rusage usage{};
  while(true){
   fd_set rf;FD_ZERO(&rf);FD_SET(out[0],&rf);timeval tv{0,250000};
   int rc=select(out[0]+1,&rf,nullptr,nullptr,&tv);
   if(rc>0){char b[8192];auto n=read(out[0],b,sizeof b);if(n>0){log.write(b,n);log.flush();cout.write(b,n);cout.flush();}}
   pid_t done=wait4(pid,&status,WNOHANG,&usage);if(done==pid)break;
   if(done<0)return 5;
   double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
   if(!checked&&wall>=90){checked=true;double cpu=-1;ifstream f(D+"generated/"+tag+".cpu");f>>cpu;
    if(cpu>=0&&cpu<1){stalled=true;ofstream st(D+"STARTUP_STALLS.jsonl",ios::app);st<<"{\"event\":\"STARTUP_STALL\",\"attempt\":"<<attempt<<",\"cpu\":"<<cpu<<"}"<<endl;}}
   if(!sent&&(interrupted||stalled||(cap>0&&wall>=cap))){capped=cap>0&&wall>=cap;kill(-pid,SIGTERM);sent=true;}
   if(sent&&wall>=cap+5&&cap>0)kill(-pid,SIGKILL);
  }
  char b[8192];ssize_t n;while((n=read(out[0],b,sizeof b))>0){log.write(b,n);cout.write(b,n);}close(out[0]);
  // Only this newly created group is queried. Never list or target other jobs.
  bool group_collected=kill(-pid,0)<0&&errno==ESRCH;
  double cpu=usage.ru_utime.tv_sec+usage.ru_utime.tv_usec/1e6+usage.ru_stime.tv_sec+usage.ru_stime.tv_usec/1e6;
  double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
  int ex=WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
  ofstream receipt(D+"generated/"+tag+".watch.json");
  receipt<<"{\"cpu_s\":"<<cpu<<",\"wall_s\":"<<wall<<",\"exit\":"<<ex<<",\"attempt\":"<<attempt<<",\"stalled\":"<<(stalled?"true":"false")<<",\"capped\":"<<(capped?"true":"false")<<",\"collected\":"<<(group_collected?"true":"false")<<"}"<<endl;
  if(!group_collected)return 6;
  if(!stalled||interrupted)return ex;
 }
 return 7;
}
