// Observational scaling companion, linked with the byte-identical349 source.
// Forward every steady_clock call to libc++; read counters between base draws.
// It never changes RNG, actions, weights, branches, source or selection.
// STOP_AT_FIRST terminates this diagnostic replay after its first completed base.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <dlfcn.h>
extern uint64_t leaves, endpoint_tests, nodes;
namespace {
uint64_t calls=0;
bool recorded=false;
std::chrono::steady_clock::time_point observer_begin;
void receipt(bool first, uint64_t draws, double seconds) {
  const char* path=std::getenv("OBSERVER425_OUTPUT");
  if(!path)return;
  auto* fp=std::fopen(path,"w");
  if(!fp)std::abort();
  std::fprintf(fp,"{\"event\":\"%s\",\"draws\":%llu,\"endpoint_tests\":%llu,\"nodes\":%llu,\"leaves\":%llu,\"seconds\":%.12g}\n",
    first?"first_complete_base":"right_censored",(unsigned long long)draws,
    (unsigned long long)endpoint_tests,(unsigned long long)nodes,(unsigned long long)leaves,seconds);
  std::fclose(fp);
}
double last_seconds=0;
struct Finish {
  ~Finish(){if(!recorded&&calls>=3)receipt(false,calls-3,last_seconds);}
} finish;
}
namespace std { inline namespace __1 { namespace chrono {
steady_clock::time_point steady_clock::now() noexcept {
  using Fn=steady_clock::time_point(*)() noexcept;
  static Fn real=reinterpret_cast<Fn>(dlsym(RTLD_NEXT,"_ZNSt3__16chrono12steady_clock3nowEv"));
  if(!real)std::abort();
  auto t=real();
  if(!calls)observer_begin=t;
  ++calls;
  last_seconds=std::chrono::duration<double>(t-observer_begin).count();
  if(!recorded&&leaves){
    recorded=true;
    receipt(true,calls-2,last_seconds);
    if(std::getenv("OBSERVER425_STOP_AT_FIRST"))std::_Exit(0);
  }
  return t;
}
}}}
