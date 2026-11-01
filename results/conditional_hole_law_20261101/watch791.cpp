#include <libproc.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <signal.h>
#include <unistd.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>

// Task-owned, one child at a time. proc_pid_rusage times are nanoseconds,
// NOT Mach absolute ticks. Final CPU uses wait4's timeval conversion.
static double cpu(pid_t p) {
  rusage_info_v2 r{};
  if (proc_pid_rusage(p,RUSAGE_INFO_V2,(rusage_info_t*)&r)) return -1;
  return (r.ri_user_time+r.ri_system_time)*1e-9;
}
static double sec(timeval t) {return t.tv_sec+t.tv_usec*1e-6;}
int main(int argc,char**argv) {
  if(argc<3) return 64;
  FILE*log=fopen(argv[1],"a"); if(!log)return 65;
  if(!strcmp(argv[2],"--selftest")) {
    pid_t p=fork(); if(!p){for(;;)pause();}
    usleep(100000); double c=cpu(p); kill(p,SIGTERM);
    int s; rusage ru{}; if(wait4(p,&s,0,&ru)!=p)return 66;
    bool ok=WIFSIGNALED(s)&&WTERMSIG(s)==SIGTERM&&c>=0;
    fprintf(log,"{\"mode\":\"own_child_interruption_collection\",\"pass\":%s,\"sample_cpu_seconds\":%.9f,\"final_cpu_seconds\":%.9f,\"collected\":true}\n",ok?"true":"false",c,sec(ru.ru_utime)+sec(ru.ru_stime)); fclose(log);return ok?0:67;
  }
  if(argc<5)return 64;
  double cap=atof(argv[2]);
  for(int attempt=0;attempt<3;attempt++) {
    pid_t p=fork(); if(!p){execv(argv[3],argv+3);_exit(127);} if(p<0)return 68;
    auto t0=std::chrono::steady_clock::now();
    int st=0; rusage ru{}; bool stop=false,stall=false; double last=-1;
    while(true) {
      pid_t got=wait4(p,&st,WNOHANG,&ru); if(got==p)break; if(got<0)return 69;
      double wall=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
      double now=cpu(p); if(now>=0)last=now;
      stall=wall>=90&&last>=0&&last<1;
      bool monitor_failure=wall>=90&&last<0;
      if(stall||monitor_failure||wall>=cap) {
        stop=true;kill(p,SIGTERM);usleep(100000);kill(p,SIGKILL);
        if(wait4(p,&st,0,&ru)!=p)return 70;break;
      }
      usleep(200000);
    }
    double wall=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
    fprintf(log,"{\"attempt\":%d,\"wall_seconds\":%.6f,\"last_sample_cpu_seconds\":%.9f,\"final_cpu_seconds\":%.9f,\"STARTUP_STALL\":%s,\"stopped\":%s,\"collected\":true,\"wait_status\":%d}\n",attempt,wall,last,sec(ru.ru_utime)+sec(ru.ru_stime),stall?"true":"false",stop?"true":"false",st);fflush(log);
    if(stall&&attempt<2)continue;
    fclose(log);return !stop&&WIFEXITED(st)?WEXITSTATUS(st):71;
  }
  return 72;
}
