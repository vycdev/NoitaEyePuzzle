#include <sys/resource.h>
#include <mach/mach_time.h>
#include <libproc.h>
#include <unistd.h>
#include <iostream>
#include <ctime>
int main(){std::cerr<<"799_UNITS_ENTRY\n";auto start=clock();volatile unsigned long long x=1;while(double(clock()-start)/CLOCKS_PER_SEC<.25)x=x*1664525+1013904223;rusage ru{};getrusage(RUSAGE_SELF,&ru);rusage_info_v0 ri{};int rc=proc_pid_rusage(getpid(),RUSAGE_INFO_V0,(rusage_info_t*)&ri);mach_timebase_info_data_t tb;mach_timebase_info(&tb);double usage=ru.ru_utime.tv_sec+ru.ru_utime.tv_usec/1e6+ru.ru_stime.tv_sec+ru.ru_stime.tv_usec/1e6;double converted=(ri.ri_user_time+ri.ri_system_time)*double(tb.numer)/tb.denom/1e9;double ratio=converted/usage;std::cout<<"{\"rusage\":"<<usage<<",\"mach_converted\":"<<converted<<",\"ratio\":"<<ratio<<",\"numer\":"<<tb.numer<<",\"denom\":"<<tb.denom<<"}\n";return rc||ratio<.98||ratio>1.02;}
