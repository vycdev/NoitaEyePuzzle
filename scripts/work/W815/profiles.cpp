#include "variants.hpp"
// Enumerate all six-pair cut tuples. Count hidden cuts and longest gap
// among full completions; keep one cut witness per gap length.
extern "C" void profile(const Byte* row,int n,int left,int alt,int* totals,int* gaps,int* witness){
    Mask t[4][4][90]={};
    Byte flags[90*90];
    for(int i=0;i<4;i++) for(int j=i+1;j<4;j++){
        table(row+i*n,row+j*n,n,alt,flags);
        bool any=false;
        for(int a=0;a<=n;a++) for(int b=0;b<=n;b++) if(flags[a*(n+1)+b]==2){
            t[i][j][a]|=Mask(1)<<b;
            any=true;
        }
        if(!any) return;
    }
    for(int a=0;a<=n;a++) for(Mask v=t[0][1][a];v;v&=v-1){
        int b=bit(v);
        for(Mask u=t[0][2][a]&t[1][2][b];u;u&=u-1){
            int c=bit(u);
            for(Mask w=t[0][3][a]&t[1][3][b]&t[2][3][c];w;w&=w-1){
                int d=bit(w),cuts[]={a-1,b-1,c-1,d-1};
                int k=0;
                for(int x:cuts) if(left<=x && x<left+28) k++;
                totals[k]++;
                int status=(alt?graph:joint)(row,n,cuts,true);
                if(status<5) continue;
                totals[5+k]++;
                int length=0;
                if(alt){
                    int run=0;
                    for(int t=0;t<n;t++){
                        run=(t==a-1 || t==b-1 || t==c-1 || t==d-1)?0:run+1;
                        length=max(length,run);
                    }
                } else {
                    int z[]={-1,a-1,b-1,c-1,d-1,n};
                    sort(z,z+6);
                    for(int i=1;i<=5;i++) length=max(length,z[i]-z[i-1]-1);
                }
                if(!gaps[length]++) copy(cuts,cuts+4,witness+4*length);
            }
        }
    }
}
