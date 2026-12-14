// Effect-size census, never emit a state or identifying a maximizing cell.
#define main initial_screen
#include "screen.cpp"
#undef main
#include <chrono>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
using Timer=chrono::steady_clock;
constexpr int block=16384;

using Vec8=array<int,8>;
struct Plan {
    int denom[2]{},same[2]{};
    u8 ends[51][9],n[51]{};
    struct Point { int t,slot[2]; } points[450];
    int end[51]{};
    array<Perm,2> bases;
    Plan(Rows r,array<Perm,2> B):bases(B){
        Perm p0=inverse(B[0]),p1=inverse(B[1]);
        for(int i=1;i<=50;i++){
            int idx=end[i-1];
            for(int j=0;j<9;j++){
                bool fresh=true;
                for(int k=0;k<j;k++)
                    if(equal(r[j].begin()+1,r[j].begin()+i+1,r[k].begin()+1))fresh=false;
                if(!fresh)continue;
                int g=r[j][i];
                ends[i][n[i]++]=g;
                points[idx++]={i-1,{p0[g],p1[g]}};
            }
            end[i]=idx;
        }
        assert(n[1]==1 && n[2]==1);
        for(int f:{0,1}){
            Archive ar(r,1+2*f);
            int cap=0;
            for(int t=0;t<48;t++){
                int c=t+1+2*f;
                Perm freq{};
                for(int j=0;j<n[c];j++)same[f]+=freq[ends[c][j]]++;
                assert(freq==ar.freq[t]);
                cap+=*max_element(freq.begin(),freq.end());
                for(int i=1+2*f;i<c;i++)denom[f]+=n[c]*n[i];
            }
            assert(denom[f]==ar.den && cap<256);
        }
    }
};
// Forward stream, rounded descending swaps and repeated lists of cycle members.
Perm direct(const uint32_t* stream){
    Perm q=identity();
    for(int i=82;i>=1;i--){
        uint64_t z=uint64_t(*stream++)*i+(P>>1);
        unsigned a=z>>31;
        unsigned r=a+(((z&P)+a)>=P);
        swap(q[i],q[r]);
    }
    return q;
}
struct Repeat {
    u8 list[83*101];
    int ix[83];
    explicit Repeat(const Perm& s){
        bool seen[83]{};
        int w=49;
        for(int i=0;i<83;i++)if(!seen[i]){
            int k=i,lo=w;
            do{ix[k]=w;list[w++]=k;seen[k]=true;k=s[k];}while(i!=k);
            int n=w-lo;
            if(n>=49){
                memcpy(list+lo-49,list+w-49,49);
                memcpy(list+w,list+lo,49);
            }else{
                for(int h=0;h<49;h++){
                    list[lo-1-h]=list[lo-1-h+n];
                    list[w+h]=list[w+h-n];
                }
            }
            w+=98;
        }
    }
};
Vec8 by_cycle(const Plan& d,const Perm& s){
    Repeat r(s);
    Vec8 result;
    for(int b:{0,1}){
        int hl[83]{},hr[83]{},left=0,right=0;
        for(int j=0;j<d.end[48];j++){
            auto pt=d.points[j];
            int x=r.ix[pt.slot[b]];
            left+=hl[r.list[x-pt.t]]++;
            right+=hr[r.list[x+pt.t]]++;
        }
        result[4*b]=left-d.same[0];
        result[4*b+2]=right-d.same[0];
        for(int j=0;j<2;j++){
            auto pt=d.points[j];
            int x=r.ix[pt.slot[b]];
            left-=--hl[r.list[x-pt.t]];
            right-=--hr[r.list[x+pt.t]];
        }
        for(int j=d.end[48];j<d.end[50];j++){
            auto pt=d.points[j];
            int x=r.ix[pt.slot[b]];
            left+=hl[r.list[x-pt.t]]++;
            right+=hr[r.list[x+pt.t]]++;
        }
        result[4*b+1]=left-d.same[1];
        result[4*b+3]=right-d.same[1];
    }
    return result;
}
// Reverse stream and ascending swaps produce inverse first. Use exact quotient/remainder.
Perm reverse_moves(const uint32_t* last){
    Perm z=identity();
    for(int i=1;i<=82;i++){
        i64 x=i64(*last--)*i;
        int j=(2*x/P+1)/2;
        swap(z[i],z[j]);
    }
    return z;
}
struct alignas(16) Wide {
    u8 d[96]{};
    void set(const Perm& s){memcpy(d,s.data(),83);}
    void compose(const Wide& after,const Wide& before){
#ifdef __aarch64__
        uint8x16x4_t lo=vld1q_u8_x4(after.d);
        uint8x16x2_t hi=vld1q_u8_x2(after.d+64);
        for(int k=0;k<96;k+=16){
            auto a=vld1q_u8(before.d+k);
            auto first=vqtbl4q_u8(lo,a);
            auto out=vqtbx2q_u8(first,hi,vsubq_u8(a,vdupq_n_u8(64)));
            vst1q_u8(d+k,out);
        }
#else
        for(int i=0;i<83;i++)d[i]=after.d[before.d[i]];
#endif
    }
    int pairs() const {
        int a=0;
        for(int i=0;i<96;i++) a+=int(d[i])*(d[i]-1);
        return a/2;
    }
};
// Decompose the absolute clock into quotient and remainder modulo 7. Count final occupancies.
Vec8 by_powers(const Plan& d,const Perm& z){
    Vec8 result;
    for(int inv:{0,1}){
        Wide little[7],big[8];
        little[0].set(identity());little[1].set(inv?inverse(z):z);
        for(int i=2;i<=6;i++)little[i].compose(little[1],little[i-1]);
        big[0]=little[0];big[1].compose(little[6],little[1]);
        for(int i=2;i<=7;i++)big[i].compose(big[1],big[i-1]);
        Wide hist[2];
        for(int c=3;c<=48;c++){
            const u8* a=little[(c-1)%7].d;
            const u8* p=big[(c-1)/7].d;
            for(int j=d.end[c-1];j<d.end[c];j++){
                auto& node=d.points[j];
                ++hist[0].d[p[a[node.slot[0]]]];
                ++hist[1].d[p[a[node.slot[1]]]];
            }
        }
        for(int f:{0,1}){
            Wide h0=hist[0],h1=hist[1];
            for(int c=1+48*f;c<=2+48*f;c++){
                const u8* a=little[(c-1)%7].d;
                const u8* p=big[(c-1)/7].d;
                for(int j=d.end[c-1];j<d.end[c];j++){
                    auto& node=d.points[j];
                    ++h0.d[p[a[node.slot[0]]]];
                    ++h1.d[p[a[node.slot[1]]]];
                }
            }
            result[2*inv+f]=h0.pairs()-d.same[f];
            result[4+2*inv+f]=h1.pairs()-d.same[f];
        }
    }
    return result;
}
void replay(const Plan& d,const Rows& rows,const Perm& s,const Vec8& scores){
    for(int i=0;i<8;i++){
        Tables tab;
        auto move=(i&2)?inverse(s):s;
        tab.init(move,move,d.bases[i/4]);
        Archive a(rows,(i&1)?3:1);
        assert(a.den==d.denom[i&1] && scores[i]==tab.physical(a,identity()));
    }
}
struct Census {
    uint64_t sum[8]{},square[8]{},sig[8]{},large[8]{};
    int greatest[8]{};
    uint32_t hist[8][32]{};
    // Code paths see the same scores in opposite order. Check score/state association too.
    void add(const Vec8& v,const int* den,uint32_t state){
        for(int i=0;i<8;i++){
            unsigned x=v[i];
            assert(x<=unsigned(den[i&1]));
            hist[i][min(31u,x>>6)]++; sum[i]+=x;square[i]+=x*x;sig[i]+=uint64_t(x)*state;
            large[i]+=50*x>=unsigned(den[i&1]);
            greatest[i]=max(greatest[i],v[i]);
        }
    }
    void write()const{
        for(int i=0;i<8;i++) cout<<" "<<sum[i]<<" "<<square[i]<<" "<<sig[i]<<" "<<large[i]<<" "<<greatest[i];
        for(auto& row:hist) for(auto x:row)cout<<" "<<x;
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    bool back=atoi(argv[1]);
    Rows rows;array<Perm,2> bases;
    read_exact(rows);read_exact(bases);
    Plan d(rows,bases);
    uint32_t offset=0,n=0;
    while(fread(&offset,sizeof(offset),1,stdin)==1){
        read_exact(n);
        auto tic=Timer::now();
        Census count;
        uint32_t v[block+83];
        uint64_t stop=uint64_t(offset)+n;
        i64 start=START*power(offset)%P;
        i64 s=back?start*power(n+81)%P:start,step=power(P-2);
        for(unsigned j=0;j<n;j+=block){
            int span=min(block,int(n-j));
            if(!back){
                v[0]=s;
                for(int i=1;i<span+82;i++) v[i]=s=s*M%P;
                s=v[span];
            }else{
                for(int i=span+81;i>=0;i--){v[i]=s;s=s*step%P;}
                s=v[81];
            }
            for(int i=0;i<span;i++){
                int idx=back?span-1-i:i;
                auto move=back?reverse_moves(v+idx+82):direct(v+idx+1);
                auto scores=back?by_powers(d,move):by_cycle(d,move);
                count.add(scores,d.denom,v[idx]);
                if(i==0||i==span-1){
                    i64 e=back?(stop-j-i-1):(i64(offset)+j+i);
                    i64 root=START*power(int(e%(P-1)))%P;
                    assert(root==v[idx]);
                    auto ref=make_menu(root*power(P-1-9)%P)[0];
                    assert((back?inverse(move):move)==ref);
                    replay(d,rows,ref,scores);
                }
            }
        }
        cout<<offset<<" "<<n;count.write();
        cout<<" "<<chrono::duration<double>(Timer::now()-tic).count()<<endl;
    }
    return 0;
}
