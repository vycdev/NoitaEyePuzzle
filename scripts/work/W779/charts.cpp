// Batch wrapper. Same fixed-space decision as Follow-up 3.
#include "free.cpp"

extern "C" void charts(int mode,int h,const u8* length,const u8* y,const u8* maps,
                       const u8* shapes,int n,int* out){
    for(int i=0;i<n;i++)
        free_keys(mode,82,h,9,length,y,maps,37,shapes+37*i,0,2000000,out+2*i);
}
