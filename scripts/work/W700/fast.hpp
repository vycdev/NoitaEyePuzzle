// Old slot -> new slot. AArch64 vector lookups and a portable scalar route.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <chrono>
#include <numeric>
#include <string>
#include <map>
#include <sstream>
#ifdef __aarch64__
#include <arm_neon.h>
#endif

using namespace std;
using Byte = unsigned char;
using Count = uint64_t;
using Wire = vector<int>;
struct alignas(16) Perm {
    Byte v[96]{};
    Byte &operator[](int i) {return v[i];}
    Byte operator[](int i) const {return v[i];}
    void apply(const Perm& p) {
#ifdef __aarch64__
        uint8x16x4_t low = vld1q_u8_x4(p.v);
        uint8x16x2_t high = vld1q_u8_x2(p.v+64);
        for (int i=0;i<96;i+=16) {
            uint8x16_t x = vld1q_u8(v+i);
            uint8x16_t y = vqtbl4q_u8(low,x);
            vst1q_u8(v+i, vqtbx2q_u8(y,high,vsubq_u8(x,vdupq_n_u8(64))));
        }
#else
        for (int i=0;i<83;++i) v[i]=p[v[i]];
#endif
    }
};
Perm identity() {
    Perm p;
    iota(p.v,p.v+83,0);
    return p;
}
Perm inverse(const Perm& p) {
    Perm q;
    for(int i=0;i<83;i++) q[p[i]]=i;
    return q;
}
Perm hold(Perm image,int r,bool first,int zeroSource) {
    // Pre-hold at r before the interval, or post-hold at the new location
    // of the emitted card. zeroSource is the old slot whose image is zero.
    swap(image[r],image[first ? 0 : zeroSource]);
    assert(image[r]==0);
    return image;
}
struct Record {
    Perm deck;
    int j[82];
    vector<Wire> lines;
    Record() {
        deck=identity();
        int64_t s=234899046, p=2147483647;
        for(int t=0;t<82;t++){
            s=s*16807%p;
            j[t]=((82-t)*s+p/2)/p;
            swap(deck[82-t],deck[j[t]]);
        }
        assert(s==278659395);
        for(int id=0;id<9;id++){
            int n; cin>>n;
            assert(cin && n>3 && n<150);
            Wire a(n);
            for(int &c:a){cin>>c; assert(cin && c>=0 && c<83);}
            assert(a[0]==deck[74+id]);
            lines.push_back(a);
        }
    }
};

// Physical interval products on an identity deck, independently verified
// from products relative to a fixed boundary of the loop.
struct Products {
    struct Entry {Perm image; int zeroSource, next;};
    using Row = array<Entry,83>;
    vector<Row> table;
    int L;
    Products(const Record& rec,const Wire& seq,bool first):table(seq.size()),L(seq.size()){
        assert(L);
        vector<Perm> pre(L+83);
        pre[0]=identity();
        for(int k=0;k<L+82;k++){
            int t=seq[k%L], a=82-t,b=rec.j[t];
            for(int x=0;x<83;x++){
                int y=pre[k][x];
                pre[k+1][x]=(first && !b) ? y : (y==a?b:y==b?a:y);
            }
        }
        for(int k=0;k<L;k++){
            Perm d=identity();
            // Derive endpoints by walking cyclically, independently of
            // the repeated-prefix indices.
            int at=k;
            for(int n=0;n<=82;n++){
                Entry& e=table[k][n];
                e={inverse(d),d[0],at};
                assert(e.next==(k+n)%L);
                for(int x=0;x<83;x++){
                    assert(e.image[pre[k][x]]==pre[k+n][x]);
                    assert(e.image[d[x]]==x);
                }
                int t=seq[at];
                if(!first || rec.j[t]) swap(d[82-t],d[rec.j[t]]);
                at=(at+1==L?0:at+1);
            }
        }
    }
};
struct Steps {
    struct Entry {Perm image; int next;};
    using Row = array<Entry,83>;
    vector<Row> table;
    Steps(const Products& tx,bool first,const Wire& counts):table(tx.L){
        for(int k=0;k<tx.L;k++){
            for(int r=1;r<=82;r++){
                auto& e=tx.table[k][counts[r]];
                auto& action=table[k][r];
                action={hold(e.image,r,first,e.zeroSource),e.next};
                Perm check=identity();
                check.apply(action.image);
                for(int z=0;z<83;z++){
                    int y=z;
                    if(first) y=(z==r ? 0 : z==0 ? r : z);
                    y=e.image[y];
                    if(!first) y=y==e.image[r]?0:y==0?e.image[r]:y;
                    assert(check[z]==y);
                }
            }
        }
    }
};
struct Path {
    int stop=0, fail27=0,fail30=0, distinct=0;
};
Path test(const Steps& bank,const Wire& line,int f,Perm pos,int start,bool reset, Wire* dump=nullptr){
    int q=start;
    uint64_t seen[2]={};
    Path hit;
    for(int k=f;k<int(line.size());k++){
        int r=pos[line[k]];
        if(dump) dump->push_back(r);
        if(!r){hit.stop=-k;break;}
        if(!hit.fail27 && r>27) hit.fail27=k;
        if(!hit.fail30 && r>30) hit.fail30=k;
        uint64_t bit=uint64_t(1)<<(r&63);
        if(!(seen[r>>6]&bit)){
            seen[r>>6]|=bit;
            if(++hit.distinct==38){hit.stop=k;break;}
        }
        const auto& move=bank.table[q][r];
        pos.apply(move.image);
        q=reset ? start : move.next;
    }
    return hit;
}
struct Stats {
    Count n=0, zero=0, valid=0, sum=0;
    array<Count,151> hist{},en{},fi{};
    string last, lastEN,lastFI;
    int maxStop=0,maxEN=0,maxFI=0;
    template<class Tag>
    void update(Path p,int size,int f,Tag tag){
        n++;
        sum+=(p.stop ? abs(p.stop)+1 : size)-f;
        if(p.stop<0) zero++;
        if(!p.stop) {
            valid++;
            cout<<"pass "<<tag()<<' '<<p.distinct<<"\n";
        }
        hist[abs(p.stop)]++;
        en[p.fail27]++;
        fi[p.fail30]++;
        if(p.stop>maxStop){maxStop=p.stop;last=tag();}
        if(p.fail27>maxEN){maxEN=p.fail27;lastEN=tag();}
        if(p.fail30>maxFI){maxFI=p.fail30;lastFI=tag();}
    }
    void report(string key){
        cout<<"counts "<<key<<' '<<n<<' '<<zero<<' '<<valid<<' '<<sum<<"\n";
        cout<<"maxima "<<key<<' '<<maxStop<<' '<<last<<' '<<maxEN<<' '<<lastEN<<' '<<maxFI<<' '<<lastFI<<"\n";
        auto histout=[&](string name,const auto& a){
            cout<<name<<' '<<key;
            for(int i=0;i<=150;i++) if(a[i]) cout<<' '<<i<<':'<<a[i];
            cout<<"\n";
        };
        histout("support",hist); histout("en",en); histout("fi",fi);
    }
};
struct Starts {
    Perm pos[2][2][9];
    explicit Starts(const Record& rec){
        for(int f:{1,3}) for(int h:{0,1}) for(int m=0;m<9;m++){
            Perm d=rec.deck;
            if(h) swap(d[0],*find(d.v,d.v+83,rec.lines[m][f-1]));
            pos[f/2][h][m]=inverse(d);
        }
    }
};
Wire linear(int lo,int hi,int dir){
    Wire a(hi-lo);iota(a.begin(),a.end(),lo);
    if(dir<0) reverse(a.begin(),a.end());
    return a;
}
Wire sizes(int complement){
    Wire a(83);
    for(int i=1;i<=82;i++) a[i]=complement?83-i:i;
    return a;
}
