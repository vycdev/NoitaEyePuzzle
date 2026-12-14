#include <algorithm>
#include <numeric>
#include <cstdint>
#include <cstring>

using byte=uint8_t;
using word=uint16_t;

// Simultaneously push physical cards and pull a unit-coordinate deck.
// Decode each emission using the card's position in the physical deck.
extern "C" int physical(const byte* in,const byte* lens,const byte* base,
                        const byte* bank,const byte* move,int d,byte* out) {
    byte names[83],push[83],normal[83],sites[27];
    std::fill_n(names,83,27);
    for(int x=0;x<27;x++) {
        sites[x]=bank[x]*d%83;
        names[sites[x]]=x;
    }
    for(int k=0;k<83;k++){
        push[move[k]*d%83]=k*d%83;
        normal[k]=base[k*d%83];
    }
    for(int i=0;i<9;i++){
        byte pos[83],a[83],b[83];
        for(int k=0;k<83;k++) pos[base[k]]=k;
        std::copy_n(normal,83,a);
        for(int t=0;t<lens[i];t++){
            byte x=*in++;
            byte c=a[bank[x]];
            if(names[pos[c]]!=x || (t>0 && c==out[-1])) return 0;
            *out++=c;
            for(int j=0;j<83;j++){
                int next=pos[j]+83-d;
                if(next>=83)next-=83;
                pos[j]=x==26?push[next]:next;
            }
            if(x==26) {
                for(int j=0;j<83;j++) b[j]=a[(move[j]+1)%83];
                std::copy_n(b,83,a);
            } else {
                std::rotate(a,a+1,a+83);
            }
        }
    }
    return 1;
}

// Independent width check. Rotation lookups reuse the physical order
// at each clock. Counting sort supplies the top 27 after each column.
extern "C" void counting(const byte* obs,const int* stop,int w,
                         const byte* decks,int n,word* output) {
    byte order[83],rot[136][83];
    for(int d=1;d<83;d++){
        std::iota(order,order+83,0);
        for(int i=0;i<w;i++){
            for(int j=0;j<83;j++)rot[i][order[j]]=j;
            std::rotate(order,order+d,order+83);
        }
        for(int r=0;r<n;r++){
            byte inv[83],hist[1028]={};
            word cnt[83]={};
            for(int j=0;j<83;j++)inv[decks[83*r+j]]=j;
            hist[0]=83;
            int k=0,maxv=0;
            for(int i=0;i<w;i++){
                for(;k<stop[i];k++){
                    int slot=rot[i][inv[obs[k]]];
                    hist[cnt[slot]]--;
                    hist[++cnt[slot]]++;
                    maxv=std::max(maxv,int(cnt[slot]));
                }
                int left=27,total=0;
                for(int h=maxv;h && left;h--) {
                    int take=std::min(left,int(hist[h]));
                    total+=h*take;
                    left-=take;
                }
                output[r*w+i]=std::max(output[r*w+i],word(total));
            }
        }
    }
}

// Symmetric inclusive ranks from a descending cumulative frequency table.
extern "C" void ranks(const word *scores,int n,int w,int *best,int *raw) {
    std::fill_n(best,n,n);
    for(int i=0;i<w;i++) {
        int f[1028]={};
        for(int j=0;j<n;j++) ++f[scores[w*j+i]];
        for(int h=1026;h>=0;h--) f[h]+=f[h+1];
        for(int j=0;j<n;j++) best[j]=std::min(best[j],f[scores[w*j+i]]);
        raw[i]=f[scores[i]];
    }
}
