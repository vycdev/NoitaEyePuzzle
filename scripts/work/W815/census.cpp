// Count all six-pair solutions by layer, number of edits, and flank status.
#include "variants.hpp"

namespace {
bool faces(const Byte* row,int n,const int* cuts){
    // W799 common-segment criterion on each of the four triples.
    for(int skip=0;skip<4;skip++){
        Byte labels[8][83]={}, map[8][96]={};
        Forest link;
        for(int z=0;z<n+4;z++) link.up[z]=z;
        for(int r=0;r<4;r++) if(r!=skip) for(int j=0;j<n;j++){
            int t=cuts[r],s=2*r+(t>=0 && j>t),z=j==t?n+r:j;
            auto& at=labels[s][row[r*n+j]];
            if(at) link.link(at-1,z);
            at=z+1;
        }
        for(int r=0;r<4;r++) if(r!=skip && cuts[r]>=0 &&
            link.find(cuts[r])==link.find(n+r)) return false;
        for(int s=0;s<8;s++) for(int x=0;x<83;x++) if(labels[s][x]){
            auto& at=map[s][link.find(labels[s][x]-1)];
            if(at) return false;
            at=x+1;
        }
        for(int r=0;r<4;r++) if(r!=skip){
            int cnt=0;
            Forest f;
            for(int i=1;i<=83;i++) f.up[i]=i;
            for(int z=0;z<n+4;z++){
                int x=map[r*2][z],y=map[r*2+1][z];
                if(x&&y&&f.link(x,y)&&++cnt>2) return false;
            }
        }
    }
    return true;
}
}

extern "C" void census(const Byte* row,int n,int left,int alt,int split,int* count,int* freq,int* first){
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
                int k=(a>0)+(b>0)+(c>0)+(d>0);
                bool clean=true;
                for(int x:cuts) if(x>=left && x<left+28) clean=false;
                int status=(alt?graph:joint)(row,n,cuts,true);
                bool all=split && faces(row,n,cuts);
                assert(!split || status<4 || all);
                for(int l=0;l<=clean;l++){
                    auto* dest=count+l*20+k;
                    dest[0]++;
                    dest[5]+=all;
                    dest[10]+=status>=4;
                    dest[15]+=status==5;
                }
                if(status==5){
                    if(!first[0]++) copy(cuts,cuts+4,first+1);
                    for(int i=0;i<4;i++) freq[i*(n+1)+cuts[i]+1]++;
                }
            }
        }
    }
}
