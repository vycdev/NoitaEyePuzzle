// Fast return-only enumeration for Apple ARM64. Each byte lane is one assignment.
#include <arm_neon.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <vector>
#include <chrono>
using namespace std;
using V=uint8x16_t;
using M=__uint128_t;
int pc(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
M flip(M x){
    M y=0;
    for(int i=0;i<83;++i)if((x>>i)&1)y|=M(1)<<(82-i);
    return y;
}
int states,rev,limit,mode,cap,n;
int row[192],old[192],prior[192],action[192],successor[12];
vector<vector<int>> mids;
vector<int> hits;
long long tables,examined,passing,full27,full30;
int least=84,minfull=84;
string win;
vector<M> output;
int lsb(int a){return __builtin_ctz(a);}
V dup(int a){return vdupq_n_u8(a);}
struct Batch{
    V delta[128][4]; // 4 groups of 16 low assignments
    unsigned char shift[128][32];
    int L,H;
    void prepare(){
        L=1<<(states==6?6:4);
        H=(1<<(2*states-1))/L;
        int split=lsb(L);
        for(int i=0;i<int(hits.size());++i){
            int t=hits[i],d=mids[t].size();
            int w[12]={};
            if(!rev){
                for(int j:mids[t])--w[action[j]];
                w[action[prior[t]]]+=82-d;
            }else{
                // Reverse order counts front placements. A front anchor has no offset.
                for(int j:mids[t])++w[action[j]];
                w[action[prior[t]]]-=82-d;
            }
            unsigned char lo[64];
            lo[0]=rev?82-d:d;
            for(int j=1;j<L;++j)lo[j]=lo[j&(j-1)]+w[lsb(j)];
            for(int j=0;j<L/16;++j)delta[i][j]=vld1q_u8(lo+j*16);
            shift[i][0]=0;
            for(int j=1;j<H;++j)shift[i][j]=shift[i][j&(j-1)]+w[split+lsb(j)];
        }
    }
    void save(int code,int expected){
        if(rev)code^=(1<<(2*states))-1;
        M mask=0;
        vector<pair<int,int>> gaps;
        for(int t=0;t<n;++t){
            int b=0;
            for(int j:mids[t])b+=(code>>action[j])&1;
            int f=int(mids[t].size())-b;
            if(old[t]){
                int x=(code>>action[prior[t]]&1)?82-b:f;
                mask|=M(1)<<x;
            }else gaps.push_back({f,82-b});
        }
        int count=pc(mask);
        assert(expected==count);
        if(count>limit)return;
        least=min(least,count);
        passing+=2;
        output.push_back(mask);
        output.push_back(flip(mask));
        if(count>minfull&&count>27)return;
        M bank=mask;
        if(!rev){
            sort(gaps.begin(),gaps.end(),[](auto a,auto b){return a.second<b.second;});
            for(auto [l,h]:gaps)if((bank&((M(2)<<h)-(M(1)<<l)))==0)bank|=M(1)<<h;
        }else{
            sort(gaps.rbegin(),gaps.rend());
            for(auto [l,h]:gaps)if((bank&((M(2)<<h)-(M(1)<<l)))==0)bank|=M(1)<<l;
        }
        int cost=pc(bank);
        if(cost<=27)full27+=2;
        if(cost<=30)full30+=2;
        if(cost<minfull){
            minfull=cost;win.clear();
            for(int j=0;j<2*states;++j){
                win+=char('0'+successor[j]);
                win+=code>>j&1?'B':'F';
            }
        }
    }
    void run(){
        prepare();
        V powers={1,2,4,8,16,32,64,128,0,0,0,0,0,0,0,0};
        for(int h=0;h<H;++h)for(int l=0;l<L/16;++l){
            V used[11]={};
            for(int i=0;i<int(hits.size());++i){
                V rank=delta[i][l]+dup(shift[i][h]);
                #pragma clang loop unroll(full)
                for(int b=0;b<11;++b)
                    used[b]|=vqtbl1q_u8(powers,rank-dup(8*b));
            }
            V counts={};
            #pragma clang loop unroll(full)
            for(int b=0;b<11;++b)counts+=vcntq_u8(used[b]);
            if(vminvq_u8(counts)<=limit){
                uint8_t c[16];vst1q_u8(c,counts);
                for(int j=0;j<16;++j)if(c[j]<=limit)save(h*L+16*l+j,c[j]);
            }
        }
    }
} batch;
void evaluate(){
    if(cap&&tables>=cap)return;
    ++tables;
    int s=0;
    for(int t=0;t<n;++t){
        action[t]=2*s+old[t];s=successor[action[t]];
    }
    batch.run();
    examined+=1LL<<(2*states);
}
void grow(int k,int seen,int a,int b){
    if(cap&&tables>=cap)return;
    if(k>=2*seen){if(seen==states)evaluate();return;}
    if(seen+2*states-k<states)return;
    int j=k^rev;
    for(int x=0;x<min(states,seen+1);++x){
        if(mode&&((j%2?b:a)>>x&1))continue;
        successor[j]=x;
        grow(k+1,max(seen,x+1),a|(j%2?0:1<<x),b|(j%2?1<<x:0));
    }
}
int main(int argc,char**argv){
    assert(argc==7);
    states=atoi(argv[1]);rev=atoi(argv[2]);limit=atoi(argv[3]);mode=atoi(argv[4]);cap=atoi(argv[5]);
    assert(states>=3&&states<=6&&rev>=0&&rev<=1);
    cin>>n;assert(n>0&&n<=192);
    for(int t=0;t<n;++t)cin>>row[t];
    map<int,int> last;
    for(int t=0;t<n;++t){
        vector<int> v;
        int a=-1;
        if(rev){
            map<int,int> seen;
            for(int j=t-1;j>=0;--j){
                if(row[j]==row[t]){a=j;break;}
                if(!seen[row[j]]++)v.push_back(j);
            }
        }else{
            if(last.count(row[t]))a=last.at(row[t]);
            for(auto p:last)if(p.second>a)v.push_back(p.second);
        }
        last[row[t]]=t;
        old[t]=a>=0;prior[t]=a;
        if(old[t])hits.push_back(t);
        mids.push_back(v);
    }
    assert(hits.size()<=128);
    if(rev)reverse(hits.begin(),hits.end());
    auto start=chrono::steady_clock::now();
    grow(0,1,0,0);
    sort(output.begin(),output.end());
    output.erase(unique(output.begin(),output.end()),output.end());
    FILE*f=fopen(argv[6],"wb");assert(f);
    assert(fwrite(output.data(),sizeof(M),output.size(),f)==output.size());fclose(f);
    cout<<tables<<" "<<examined<<" "<<passing<<" "<<output.size()<<" "<<least<<" "<<minfull<<" "<<full27<<" "<<(win.empty()?"-":win)<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
