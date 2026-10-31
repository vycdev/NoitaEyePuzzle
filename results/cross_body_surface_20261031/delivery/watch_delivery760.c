#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/poll.h>
#include <sys/time.h>
#include <sys/resource.h>
#include <libproc.h>
#include <signal.h>
#include <time.h>
#include <string.h>
#include <errno.h>
int main(int argc,char**argv){
 setbuf(stdout,NULL);setbuf(stderr,NULL);printf("760_NATIVE_DELIVERY_WATCH_ENTERED pid=%d\n",getpid());
 if(argc<2)return 2;
 const char*D="/Users/vycdev/code/NoitaEyePuzzle/results/cross_body_surface_20261031";
 char script[2048],logp[2048],events[2048];snprintf(script,sizeof(script),"%s/%s",D,argv[1]);snprintf(logp,sizeof(logp),"%s/generated/native_%s.log",D,argv[1]);snprintf(events,sizeof(events),"%s/STARTUP_STALL.jsonl",D);
 setenv("RUN760_REPAIRED_CONTROLLER","1",1);setenv("OMP_NUM_THREADS","1",1);setenv("OPENBLAS_NUM_THREADS","1",1);setenv("VECLIB_MAXIMUM_THREADS","1",1);setenv("MKL_NUM_THREADS","1",1);setenv("NUMEXPR_NUM_THREADS","1",1);setenv("EDIT_NAMESPACE","760000000",1);
 FILE*log=fopen(logp,"a");
 for(int attempt=0;attempt<3;attempt++){
  int in[2],out[2];if(pipe(in)||pipe(out))return 3;
  pid_t pid=fork();
  if(pid==0){dup2(in[0],0);dup2(out[1],1);dup2(out[1],2);close(in[0]);close(in[1]);close(out[0]);close(out[1]);
   char*aa[128];int k=0;aa[k++]="/Users/vycdev/eyeloop/venv/bin/python";aa[k++]="-I";aa[k++]="-S";aa[k++]="-B";aa[k++]="/Users/vycdev/code/NoitaEyePuzzle/results/key_selected_return_20261031/boot754.py";aa[k++]=script;for(int i=2;i<argc&&k<126;i++)aa[k++]=argv[i];aa[k]=NULL;execv(aa[0],aa);_exit(127);
  }
  if(pid<0)return 4;close(in[0]);close(in[1]);close(out[1]);printf("760_OWN_CHILD_PID=%d attempt=%d script=%s\n",pid,attempt,argv[1]);
  time_t start=time(NULL);int checked=0,stall=0,status=0,done=0,eof=0;
  while(!done||!eof){
   struct pollfd p={out[0],POLLIN|POLLHUP,0};int pr=poll(&p,1,500);
   if(pr>0&&(p.revents&(POLLIN|POLLHUP))){char b[8192];ssize_t n=read(out[0],b,sizeof(b));if(n>0){fwrite(b,1,n,stdout);if(log){fwrite(b,1,n,log);fflush(log);}}else eof=1;}
   if(!done&&waitpid(pid,&status,WNOHANG)==pid)done=1;
   if(!done&&!checked&&time(NULL)-start>=90){
    checked=1;struct rusage_info_v2 r;memset(&r,0,sizeof(r));
    if(proc_pid_rusage(pid,RUSAGE_INFO_V2,(rusage_info_t*)&r)==0){double cpu=(r.ri_user_time+r.ri_system_time)/1e9;
     if(cpu<1){FILE*f=fopen(events,"a");if(f){fprintf(f,"{\"event\":\"STARTUP_STALL\",\"kind\":\"NATIVE_DELIVERY_CHILD\",\"script\":\"%s\",\"pid\":%d,\"attempt\":%d,\"cpu_seconds\":%.9f,\"wall_seconds\":90}\n",argv[1],pid,attempt,cpu);fclose(f);}printf("STARTUP_STALL own_child=%d cpu=%.9f\n",pid,cpu);if(kill(pid,SIGKILL)){fprintf(stderr,"OWN_CHILD_KILL_BLOCKED errno=%d\n",errno);return 5;}stall=1;}
    }else{fprintf(stderr,"OWN_CHILD_CPU_UNAVAILABLE errno=%d\n",errno);return 6;}
   }
  }
  close(out[0]);if(!stall){if(log)fclose(log);return WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);}
 }
 if(log)fclose(log);return 7;
}
