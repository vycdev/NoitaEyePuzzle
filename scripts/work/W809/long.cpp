// Fast necessary condition: price each endpoint by the strongest paid-for
// one- or two-row restriction. Unit 252, always rounded down.
// All positions outside the n true sites have zero price.
#define WORD_LIBRARY
#include "word.cpp"
#ifdef __ARM_NEON
#include <arm_neon.h>
#endif
using Byte=unsigned char;
constexpr int U=252, B=96;
struct Prices{alignas(16) Byte z[B];};
struct DoubleLine{ Byte z[2*N+B]; };
struct Fast : Problem {
    vector<DoubleLine> charges[MAXL][MAXL];
    Prices path[MAXL+1]={};
    int best[MAXL+1]={};
    unsigned char fee(Mask z){return U/high(z);}
    void compile(int h,int r) {
        auto &v=charges[h][r];
        if(!v.empty())return;
        v.resize(n);
        auto &pairs=edge(h,r).table;
        for(int d=0;d<n;d++){
            auto &a=v[d];
            for(int j=0;j<n;j++)a.z[j]=fee(pairs[d][j]);
            for(int j=n;j<2*N+B;j++)a.z[j]=a.z[j-n];
        }
    }
    void prepare(){
        // Base pass uses single rows. Deep passes average paired costs.
        for(int d=0;d<L;d++)best[d]=n*U+1;
        if(!supplied){
            int score[MAXL]={};
            for(int r:order)for(int b=0;b<n;b++)score[r]+=fee(alone[r][b]);
            stable_sort(order.begin(),order.end(),[&](int i,int j){return score[i]>score[j];});
#ifdef DEEP
            // At depth j, estimate the extra charge from cross-row collisions
            // against each of the j preceding rows, with uniform relative shifts.
            long long quality[MAXL]={};
            for(int r:order)quality[r]=score[r]*n;
            for(int j=1;j<min(7,L);j++){
                int h=order[j-1];
                for(int u=j;u<L;u++){
                    int r=order[u];
                    compile(h,r);
                    int total=0;
                    for(auto &line:charges[h][r])for(int b=0;b<n;b++)total+=line.z[b];
                    quality[r]+=total-n*(score[r]+score[h]);
                }
                stable_sort(order.begin()+j,order.end(),[&](int i,int k){return quality[i]>quality[k];});
            }
#endif
        }
    }
    int step(int d,int a){
        Byte *out=path[d+1].z;
        const Byte *in=path[d].z;
        const Byte *v[MAXL];
        for(int j=0;j<d;j++){
            int h=order[j];
            int b=n-w[h];
            int delta=a+b;
            v[j]=charges[h][order[d]][delta>=n?delta-n:delta].z+b;
        }
        int total=0;
#ifdef __ARM_NEON
        if(n==82 && d){
            uint8x16_t a0=vld1q_u8(in),a1=vld1q_u8(in+16),a2=vld1q_u8(in+32);
            uint8x16_t a3=vld1q_u8(in+48),a4=vld1q_u8(in+64),a5=vld1q_u8(in+80);
            for(int j=0;j<d;j++){
                auto p=v[j];
                a0=vmaxq_u8(a0,vld1q_u8(p));
                a1=vmaxq_u8(a1,vld1q_u8(p+16));
                a2=vmaxq_u8(a2,vld1q_u8(p+32));
                a3=vmaxq_u8(a3,vld1q_u8(p+48));
                a4=vmaxq_u8(a4,vld1q_u8(p+64));
                a5=vmaxq_u8(a5,vld1q_u8(p+80));
            }
            vst1q_u8(out,a0);vst1q_u8(out+16,a1);vst1q_u8(out+32,a2);
            vst1q_u8(out+48,a3);vst1q_u8(out+64,a4);vst1q_u8(out+80,a5);
            auto acc=vpaddlq_u8(a0);
            acc=vpadalq_u8(acc,a1);acc=vpadalq_u8(acc,a2);
            acc=vpadalq_u8(acc,a3);acc=vpadalq_u8(acc,a4);
            return vaddvq_u16(acc)+out[80]+out[81];
        }
#endif
        for(int i=0;i<n;i++){
            int q=in[i];
            if(!d)q=fee(alone[order[0]][(i+n-a)%n]);
            for(int j=0;j<d;j++)q=max(q,int(v[j][i]));
            out[i]=q;total+=q;
        }
        return total;
    }
#ifdef WHOLE
    // Round capacity up when inverting a rounded-down reciprocal. An
    // admissible partition into at most maxA groups remains admissible.
    int whole(int d){
        const auto fees=path[d].z;
        int hist[K+1]={};
        static const auto ceilings=[](){
            array<int,253> z={};
            for(int i=1;i<=U;i++)z[i]=min(K,U/i);
            return z;
        }();
        for(int i=0;i<n;i++)hist[min(M,ceilings[fees[i]])]++;
        if(!rev){
            // Batch groups with the same smallest permitted upper bound.
            int groups=0,free=0;
            for(int h=1;h<=M;h++){
                free-=hist[h];
                if(free<0){
                    int add=(h-1-free)/h;
                    groups+=add;
                    free+=add*h;
                }
            }
            return groups;
        }
        // Prefix-length recurrence. Maximum possible number covered by k+1
        // groups is R(k) plus the next entry's upper bound (clipped at n).
        int groups=0,reached=0,index=0,cumulative=0;
        while(reached<n){
            while(cumulative<=reached)cumulative+=hist[++index];
            reached+=index; groups++;
        }
        return groups;
    }
#endif
#ifdef PARTNER
#include "partner.h"
#endif
    bool scan(int d){
        if(d==L){leaves++;return true;}
        int r=order[d];
        for(int j=0;j<d;j++)compile(order[j],r);
        int start=supplied?target[r]:0,end=(supplied || !d)?start+1:n;
        for(int i=start;i<end;i++){
            int a=rev?end-1-(i-start):i;
            if(((++nodes)&65535)==0 && late())return false;
            w[r]=a;
            tried[d]++;
            int val=step(d,a);
#ifdef WHOLE
            if(val<=maxA*U)val=U*whole(d+1);
#endif
#ifdef PARTNER
            if(d+1==L && val<=maxA*U){
                leaves++;
                if(!terminal())val=maxA*U+1; // rejection flag, not cost
            }
#endif
            best[d]=min(best[d],val);
            digest=(digest ^ (Mask(d)<<48) ^ (Mask(val)<<16) ^ a)*1099511628211ULL;
            if(val<=maxA*U){
                kept[d]++;
                if(scan(d+1))return true;
                if(cap)return false;
            }
        }
        return false;
    }
    void check(){
        prepare();
        // Reverse traversal uses a distinct pivot/order for proof replay.
        if(rev && !supplied && L>1)swap(order[0],order[1]);
        bool open=scan(0);
#ifdef PARTNER
        digest=leaves;
#endif
        cout<<(open?"OPEN":cap?"CAP":"NO")<<" "<<nodes<<" "<<digest;
        for(int d=0;d<L && tried[d];d++)cout<<" "<<order[d]<<" "<<tried[d]<<" "<<kept[d]<<" "<<best[d];
    }
};
#ifndef LONG_LIBRARY
int main(){
    ios_base::sync_with_stdio(false);cin.tie(nullptr);
    cout.precision(12);
    while(true){
        Fast p;
        int nv;
        double budget;
        if(!(cin>>p.n>>p.L>>p.A>>p.maxA>>p.rev>>p.supplied>>p.rounding>>nv>>budget))break;
        double start=cpu();
        p.M=p.n+1-p.A;p.until=start+budget;
        p.read(nv);
        p.check();
        cout<<" "<<cpu()-start<<endl;
    }
}
#endif
