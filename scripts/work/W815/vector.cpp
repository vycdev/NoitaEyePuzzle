static int maximum_cost[4];
#include "vector_limits.hpp"
extern "C" int constrained(const Byte* row,int n,int alt,int* limits,int* result) {
    copy(limits,limits+4,maximum_cost);
    int first[4],common[4],counts[6]={};
    return search4(row,n,alt,2,0,1,first,common,result,counts);
}
