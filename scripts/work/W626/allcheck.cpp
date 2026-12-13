#include <chrono>
#define ALL_PANELS
using Clock=std::chrono::steady_clock;
static auto origin=Clock::now();
static bool limited;
static bool over(long long n){
    if(n==1)limited=false;
    if(n>1000000000 || (!(n%1048576) && (Clock::now()-origin)>std::chrono::seconds(1200)))limited=true;
    return limited;
}
#include "flexcheck.cpp"
