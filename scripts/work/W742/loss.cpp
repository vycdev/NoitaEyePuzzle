// Minimum number of individual events to discard for consistent owners.
// Two routes: online majority updates vs. independent grouped frequencies.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <ctime>
using namespace std;
using B=uint8_t;
using U=uint64_t;
struct Window{uint16_t obs[64];};
struct Vote{
    B count[82*32]={},top[82]={};
    int eval(const Window& l,const Window* r=nullptr){
        int d=r?128:64;
        for(auto row:{&l,r})if(row)
            for(int z:row->obs){
                B &a=top[z>>5];
                if(++count[z]>a){++a;--d;}
            }
        for(auto row:{&l,r})if(row)
            for(int z:row->obs)count[z]=top[z>>5]=0;
        return d;
    }
};
struct Scan{
    int prev[82]={},next[129],x[129],count[32]={};
    int eval(const Window& l,const Window* r=nullptr){
        int k=0;
        for(auto row:{r,&l})if(row)for(int z:row->obs){
            int b=z>>5;
            ++k;
            next[k]=prev[b];x[k]=z%32;prev[b]=k;
        }
        int loss=k;
        for(int& start:prev)if(start){
            if(!next[start])--loss;
            else{
                int high=0;
                for(int j=start;j;j=next[j])high=max(high,++count[x[j]]);
                loss-=high;
                for(int j=start;j;j=next[j])count[x[j]]=0;
            }
            start=0;
        }
        return loss;
    }
};
extern "C" int loss(int num,const int *starts,const B *src,const B *k,const B *left,
                     const B *right,int mode,int maxpairs,U *counts,int *summary,double seconds){
    auto start=clock();
    Vote v;Scan scan;
    vector<vector<Window>> L(64),R(64);
    for(int s=0;s<2;s++){
        auto &groups=s?R:L;
        auto y=s?right:left;
        for(int j=0;j<num;j++){
            auto z=src+starts[j];
            Window w;
            int prev=0;
            for(int i=0;i<64;i++){
                int site=mode?((k[i]+(i?z[i-1]:0))%82+y[i])%82:(k[i]+y[i]+prev)%82;
                w.obs[i]=32*site+z[i];prev=z[i];
            }
            int d=mode?scan.eval(w):v.eval(w);
            groups[d].push_back(w);
        }
        for(int i=0;i<64;i++)counts[64*s+i]=groups[i].size();
    }
    int tested=0,first_skipped=128,bound=128;
    for(int group=0;group<=126;group++){
        U n=0;
        for(int i=max(0,group-63);i<=min(63,group);i++)n+=L[i].size()*R[group-i].size();
        if(n+tested>U(maxpairs)){first_skipped=group;break;}
        if(!n)continue;
        for(int i=max(0,group-63);i<=min(63,group);i++){
            int j=group-i;
            for(auto& a:L[i])for(auto& b:R[j]){
                int d=mode?scan.eval(a,&b):v.eval(a,&b);
                if(d<group)return -2;
                ++counts[128+d];++tested;
                bound=min(bound,max((d+1)/2,(i+1)/2+(j+1)/2));
            }
        }
        if((clock()-start)>seconds*CLOCKS_PER_SEC)return -1;
    }
    summary[0]=tested;summary[1]=first_skipped;summary[2]=bound;
    for(int i=0;i<64;i++)if(!L[i].empty())for(int j=0;j<64;j++)
        if(!R[j].empty()&&i+j>=first_skipped)bound=min(bound,(i+1)/2+(j+1)/2);
    summary[3]=bound;
    return 0;
}
