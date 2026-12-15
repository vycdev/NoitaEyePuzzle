#pragma once
#include "practice.h"
#include <chrono>
using U=__uint128_t;
struct Source: Stream{
    bool test=false;
    using Stream::Stream;
    uint64_t below(uint64_t n){
        if(test){
            uint32_t bound,x;
            read_exact(bound);read_exact(x);
            assert(bound==n && x<n);
            return x;
        }
        auto x=gen();
        while(x<(-n)%n)x=gen();
        return x%n;
    }
    U rank(U n){
        U x;
        do{x=U(gen())<<64;x|=gen();}while(x<(-n)%n);
        return x%n;
    }
};
struct Book{
    Body text;
    int pre[9][9]{},parent[9]{};
    Book(){
        uint32_t n;read_exact(n);
        text.resize(n);
        assert(fread(text.data(),1,n,stdin)==n);
        for(int p=0;p<9;p++)for(int q=0;q<p;q++){
            pre[p][q]=getchar();
            if(pre[p][q]>pre[p][parent[p]])parent[p]=q;
        }
    }
    void sample(Source& r,Nine& out) const{
        for(int p=0;p<9;p++)out[p].resize(L[p]+1);
        for(int restart=0;restart<200;restart++){
            int length[]={1+int(r.below(4)),1+int(r.below(4)),1+int(r.below(4)),1};
            const int start[]={25,33,21,28};
            int p=0;
            for(;p<9;p++){
                auto& row=out[p];
                bool done=false;
                for(int trial=0;trial<50;trial++){
                    if(p){
                        int q=parent[p],copylen=pre[p][q];
                        if(p==1 || p==8){
                            q=p==1?0:6;
                            copylen=p==1?49:31;
                        }
                        copy_n(out[q].begin()+1,copylen,row.begin()+1);
                        if(p==1 || p==8){
                            for(int j=p==1?0:2;j<(p==1?2:4);j++){
                                int offset=start[j],size=length[j];
                                int k;
                                do{k=r.below(text.size()-size);}
                                while(text[k]==out[q][offset] || text[k+size-1]==out[q][offset+size-1]);
                                copy_n(text.begin()+k,size,row.begin()+offset);
                            }
                        }
                    }
                    int pos=r.below(text.size()-L[p]-1);
                    int n=p==1?49:p==8?31:pre[p][parent[p]];
                    copy_n(text.begin()+pos+n,L[p]-n,row.begin()+1+n);
                    bool ok=true;
                    for(int q=0;q<p;q++){
                        int t=pre[p][q]+1;
                        ok&=out[q][t]!=row[t];
                    }
                    if(p==1)ok&=out[0][50]!=row[50];
                    if(p==8)ok&=out[6][32]!=row[32];
                    if(ok){done=true;break;}
                }
                if(!done)break;
            }
            if(p==9)return;
        }
        abort();
    }
};

// A backwards DP in cycle order. State bits are previous and first chosen.
// Count 27-reader subsets with 128-bit integers, then unrank skip before take.
struct Banks27{
    U dp[84][4][28];
    int order[83],skip[83][4],take[83][4];
    Banks27(){
        for(int s=0;s<4;s++)for(int n=0;n<=27;n++)dp[83][s][n]=!n;
    }
    U count(const Perm& S){
        bool seen[83]{};
        int i=0;
        for(int x=0;x<83;x++)if(!seen[x]){
            int y=x;
            do{
                order[i]=y;seen[y]=true;
                for(int s=0;s<4;s++){
                    bool first=x==y,last=S[y]==x;
                    int f=(s&2);
                    skip[i][s]=(first||last)?0:f;
                    take[i][s]=(s&1)||(last&&(first||f))?-1:last?0:1+(first?2:f);
                }
                i++;
                y=S[y];
            }while(y!=x);
        }
        for(i=82;i>=0;i--)for(int s=0;s<4;s++){
            auto z=dp[i+1][skip[i][s]];
            auto v=dp[i][s];
            if(take[i][s]<0)copy_n(z,28,v);
            else{
                auto a=dp[i+1][take[i][s]];
                v[0]=1;
                for(int n=1;n<=27;n++)v[n]=z[n]+a[n-1];
            }
        }
        return dp[0][0][27];
    }
    void unrank(Perm& R,U rank){
        int n=27,s=0;
        for(int i=0;i<83 && n;i++){
            int next=skip[i][s];
            U mass=dp[i+1][next][n];
            if(rank<mass)s=next;
            else{
                rank-=mass;
                R[27-n--]=order[i];
                s=take[i][s];assert(s>=0);
            }
        }
        assert(!n && !rank);
    }
    void draw(Source& r,Key& k){
        U n;
        do{k.S=r.random(83);n=count(k.S);}while(!n);
        unrank(k.read,r.rank(n));
        k.inv=inverse(k.S);
        bool in[N]{};
        for(int i=0;i<27;i++)in[k.read[i]]=true;
        for(int i=26;i>0;i--)swap(k.read[i],k.read[r.below(i+1)]);
        for(int i=0;i<27;i++){
            int x=k.read[i];
            assert(!in[k.S[x]] && !in[k.inv[x]]);
            auto& m=k.swaps[i];
            do{
                int pair[4];
                for(int j=0;j<4;j++){
                    int t;
                    do{t=r.below(83);}while(find(pair,pair+j,t)!=pair+j);
                    pair[j]=t;
                }
                m=identity();
                swap(m[pair[0]],m[pair[1]]);swap(m[pair[2]],m[pair[3]]);
            }while(in[m[k.S[x]]] || in[m[k.inv[x]]]);
            for(int t=0;t<83;t++){
                k.after[0][i][t]=k.inv[m[t]];
                k.after[1][i][t]=k.S[m[t]];
            }
        }
    }
};
