#include <algorithm>
#include <vector>
#include <arm_neon.h>
#include <cassert>
using B=unsigned char;
using V=uint8x16_t;

// Maximal length ending at each payload position. Process 64 source offsets
// together. Padding has zero available runo length, so cannot contribute.
extern "C" void frontier(const B *stream,int n,const int *ends,int nr,const B *y,int w,B *out){
    assert(w<255);
    std::vector<B> dist(n+1024,255),tag(n+1024),avail(n+1024);
    int last[256],prev[256],r=0,base=0;
    std::fill_n(last,256,-256);
    for(int i=0;i<n;++i){
        if(i==ends[r])base=ends[r++];
        int a=stream[i];
        dist[512+i]=std::min(i-last[a],255);last[a]=i;
        tag[512+i]=a>=128?255:0;
        avail[512+i]=std::min(i-base+1,255);
    }
    assert(r+1==nr && ends[r]==n);
    std::fill_n(last,256,-256);
    for(int j=0;j<w;++j){
        prev[j]=std::min(j-last[y[j]],255);last[y[j]]=j;
    }
    V best[512]={};
    for(int s=512-w+1;s<n+512;s+=64){
        V a[4]={},b[4]={};
        for(int j=0;j<w;++j){
            V dy=vdupq_n_u8(prev[j]);
            #pragma clang loop unroll(full)
            for(int t=0;t<4;++t){
                int pos=s+j+t*16;
                V dx=vld1q_u8(&dist[pos]),room=vld1q_u8(&avail[pos]);
                V limit=vorrq_u8(vceqq_u8(dx,dy),vminq_u8(dx,dy));
                V letter=vorrq_u8(dy,vmvnq_u8(vld1q_u8(&tag[pos-prev[j]])));
                V marker=vbslq_u8(vld1q_u8(&tag[pos]),limit,letter);
                a[t]=vminq_u8(room,vminq_u8(limit,vaddq_u8(a[t],vdupq_n_u8(1))));
                b[t]=vminq_u8(room,vminq_u8(marker,vaddq_u8(b[t],vdupq_n_u8(1))));
            }
            best[j]=vmaxq_u8(best[j],vmaxq_u8(vmaxq_u8(a[0],a[1]),vmaxq_u8(a[2],a[3])));
            best[j+w]=vmaxq_u8(best[j+w],vmaxq_u8(vmaxq_u8(b[0],b[1]),vmaxq_u8(b[2],b[3])));
        }
    }
    for(int j=0;j<2*w;++j)out[j]=vmaxvq_u8(best[j]);
}

// Direct replay. On each diagonal retain latest assignments and move the
// left edge past each conflict. No distance table, padding or vector code.
extern "C" void dictionaries(const B *x,int n,const B *y,int w,B *out){
    int seenX[256],seenY[256];
    std::fill_n(seenX,256,-1);
    std::fill_n(seenY,256,-1);
    for(int s=1-w,epoch=0;s<n;++s,epoch+=256){
        int l=std::max(0,-s),h=std::min(w,n-s),f=l,g=l;
        for(int j=l;j<h;++j){
            B a=x[s+j],b=y[j];
            int i=seenX[a]-epoch,k=seenY[b]-epoch;
            if(i>=l && y[i]!=b){
                f=std::max(f,i+1);
                if(a>=128)g=std::max(g,i+1);
            }
            if(k>=l && x[s+k]!=a){
                f=std::max(f,k+1);
                if(a>=128 || x[s+k]>=128)g=std::max(g,k+1);
            }
            seenX[a]=seenY[b]=epoch+j;
            out[j]=std::max<int>(out[j],j+1-f);
            out[j+w]=std::max<int>(out[j+w],j+1-g);
        }
    }
}
