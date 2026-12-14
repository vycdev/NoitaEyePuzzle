// Fixed threshold for the menu maximum at free selection. Stream the
// left windows, intersect matching owner indices of all right windows.
#include <vector>
#include <cstdint>
#include <cassert>
#include <algorithm>
using namespace std;
using B=unsigned char;
using U=uint64_t;
struct Match { B names[30],sites[30]; int occupied,distinct; };
extern "C" int threshold(int A,const B* src,const int* offsets,int n,
                         const B* k,const B* y0,const B* y1,int *out){
    vector<Match> lists[2];
    for(int s=0;s<2;s++){
        const B* y=s?y1:y0;
        // Don't clear an 82-slot array at each failure.
        int last[82];fill_n(last,82,-1);int owner[82]={};
        int turn[30];
        for(int i=0;i<30;i++)turn[i]=k[i]+y[i];
        for(int j=0;j<n;j++){
            const B *x=src+offsets[j]; int prev=0,count=0;
            unsigned letters=0;
            Match r;
            int t;
            for(t=0;t<30;t++){
                int b=(turn[t]+prev)%82;
                if(last[b]==j){
                    if(owner[b]!=x[t])break;
                }else{
                    r.names[count]=x[t];r.sites[count++]=b;
                    last[b]=j;owner[b]=x[t];letters|=1u<<x[t];
                }
                prev=x[t];
            }
            if(t==30){
                r.occupied=count;r.distinct=__builtin_popcount(letters);
                lists[s].push_back(r);
            }
        }
        out[s]=lists[s].size();
    }
    int w=(out[1]+63)/64;
    if(!w||!out[0])return 0;
    vector<U> any(82*w),same(82*A*w);
    for(int j=0;j<out[1];j++){
        auto &r=lists[1][j];
        U mask=U(1)<<(j%64);
        for(int i=0;i<r.occupied;i++){
            int b=r.sites[i],x=r.names[i];
            any[w*b+j/64]|=mask;
            same[w*(A*b+x)+j/64]|=mask;
        }
    }
    int result=0;
    for(auto &l:lists[0]){
        for(int j=0;j<w;j++){
            U m=~U(0);
            if(j==w-1&&out[1]%64)m=(U(1)<<(out[1]%64))-1;
            for(int i=0;i<l.occupied&&m;i++){
                int b=l.sites[i],x=l.names[i];
                m&=~(any[b*w+j]^same[w*(A*b+x)+j]);
            }
            if(l.occupied+30-l.distinct<=82-A){result+=__builtin_popcountll(m);continue;}
            for(;m;m&=m-1){
                auto &r=lists[1][64*j+__builtin_ctzll(m)];
                bool used[82]={};int total=0;unsigned names=0;
                for(auto row:{&l,&r})for(int z=0;z<row->occupied;z++){
                    int b=row->sites[z];
                    if(!used[b]){++total;used[b]=true;}
                    names|=1u<<row->names[z];
                }
                if(total-__builtin_popcount(names)<=82-A)result++;
                if(++out[2]>2000000)return -1;
            }
        }
    }
    return result;
}
