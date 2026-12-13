#include <vector>
#include <algorithm>
#include <array>

// IDs are global across runos, dense in [0,n). Windows never cross a runo.
extern "C" int qualify(int n, int *ends, int nr, int *sizes, int *literal,
                       int *sorted, int *widths, int *totals, int *out, int *first) {
    std::array<int,136> panel;
    panel.fill(-1);
    for(int p=0;p<9;p++)panel[widths[p]]=p;
    int k=0,lo=0;
    std::vector<int> count(n);
    for(int mode=0;mode<2;mode++) {
        int *ids=mode?sorted:literal;
        lo=0;
        for(int r=0;r<nr;r++) {
            for(int i=lo;i<ends[r];i++) {
                int f=-1,len=0, repeat=0, mass=0,j=i;
                for(;j<ends[r] && (len+=sizes[j])<=135;j++) {
                    int c=++count[ids[j]];
                    if(c==2 && f<0){
                        int a=0;
                        for(int t=i;ids[t]!=ids[j];t++)a+=sizes[t];
                        f=(sizes[j]*136+a)*136+len-sizes[j];
                    }
                    repeat+=c==2;
                    if(c>=2) mass+=sizes[j];
                    int p=panel[len];
                    if(p<0)continue;
                    totals[mode*9+p]++;
                    if(repeat>=3 && mass>=12) {
                        first[k/3]=f;
                        out[k++]=mode*9+p;
                        out[k++]=i;
                        out[k++]=j+1;
                    }
                }
                while(j>i)count[ids[--j]]=0;
            }
            lo=ends[r];
        }
    }
    return k;
}

// Inverted index. Set a bit only at a pair of exactly equal, disjoint slices.
// Lexicographic ordering of sorted slices avoids hashing or modular signatures.
#include <cstdint>
#include <cstring>
extern "C" void index_wire(int n,int width,int stride,const unsigned char* z,uint64_t* bits){
    struct Bag { unsigned char data[20]; };
    for(int q=0;q<n;q++,z+=width){
        Bag rows[135]={};
        int order[135];
        for(int l=1;l<=20;l++){
            int m=width-l+1;
            for(int i=0;i<m;i++){
                order[i]=i;
                auto a=rows[i].data;
                a[l-1]=z[i+l-1];
                for(int j=l-1;j>0 && a[j]<a[j-1];j--)std::swap(a[j],a[j-1]);
            }
            std::sort(order,order+m,[&](int i,int j){return std::memcmp(rows[i].data,rows[j].data,l)<0;});
            for(int i=0;i<m;i++){
                for(int j=i+1;j<m && !std::memcmp(rows[order[i]].data,rows[order[j]].data,l);j++){
                    int a=std::min(order[i],order[j]),b=std::max(order[i],order[j]);
                    if(b-a>=l)bits[((l*width+a)*width+b)*stride+q/64]|=uint64_t(1)<<(q%64);
                }
            }
        }
    }
}
