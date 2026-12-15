static int budget=2;
#include "different.hpp"
extern "C" int check(const Byte* row,int n,int alt,int k,int* witnesses){
    assert(k==0||k==1||k==2||k==83);
    budget=k;
    int first[4],common[4],counts[6]={};
    return search4(row,n,alt,2,0,1,first,common,witnesses,counts);
}
extern "C" int marked(const Byte* row,int n,int k,const int* cuts){
    budget=k;
    return graph(row,n,cuts,true);
}
