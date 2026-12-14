// Second sampler for W780. All coordinates in tables start at payload c=1.
// Text and key only cross an in-memory pipe for the audit.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>

using octet = uint8_t;
using namespace std;
mt19937_64 gen;
int bounded(unsigned n) {
    // Unbiased reduction from an independent uniform 32-bit word.
    uint64_t z = (gen() >> 32) * n;
    if (uint32_t(z)<n) {
        unsigned cutoff = (-n)%n;
        while (uint32_t(z)<cutoff) z = (gen() >> 32) * n;
    }
    return z>>32;
}
struct Link {int p,c,d;}; // copy q[c] from p[d]
struct Edit {int c,w;};
struct Plan {
    int k[3];
    vector<Link> copy[9], different[9];
    vector<Edit> spans[9];
};
struct Atlas {int p,a,n,need,q,b;};
struct Event {int p,q,c;};
vector<Atlas> windows;
vector<Event> events;
vector<Plan> plans;
vector<octet> book;
int A, activity, len[9];
octet B[83], base[83], u[30], v[30];
octet tx[9][144], ct[9][144];
uint64_t panel_fail=0, full_fail=0, rejects=0;

void read_input(const char *file) {
    ifstream f(file);
    f >> A;
    for (auto &z:len) f >> z;
    for (auto &z:B) {int i; f>>i; z=i;}
    for (int i=0;i<18;i++) {
        Atlas w{};
        f>>w.p>>w.a>>w.n>>w.need;
        #ifdef RELAX
        f>>w.q>>w.b;
        #endif
        windows.push_back(w);
    }
    int n;
    f>>n;
    for (int i=0;i<n;i++) {
        Event e; f>>e.p>>e.q>>e.c;
        events.push_back(e);
    }
    f>>n;
    plans.resize(n);
    for (Plan &pl:plans) {
        for (auto &z:pl.k) f>>z;
        for (int p=0;p<9;p++) {
            for (auto links:{&pl.copy[p],&pl.different[p]}) {
                int m; f>>m;
                for(int i=0;i<m;i++) {
                    Link l; f>>l.p>>l.c>>l.d;
                    links->push_back(l);
                }
            }
            int m; f>>m;
            for (int i=0;i<m;i++) {
                Edit e; f>>e.c>>e.w;
                pl.spans[p].push_back(e);
            }
        }
    }
    assert(f.good());
}
const Plan& sample_text() {
    for (int packet=0;packet<200;packet++) {
        auto &pl = plans[bounded(plans.size())];
        bool ok=true;
        for (int p=0;p<9;p++) {
            bool valid=false;
            for (int draw=0;draw<50;draw++) {
                octet *row = tx[p];
                // Draw the independent excerpt before the independent edits.
                memcpy(row+1, &book[bounded(book.size()-len[p]-1)], len[p]);
                for (Edit e:pl.spans[p]) {
                    octet *ref = &tx[p==1?0:6][e.c];
                    const octet *alt;
                    do {
                        alt=&book[bounded(book.size()-e.w)];
                    } while (alt[0]==ref[0] || alt[e.w-1]==ref[e.w-1]);
                    memcpy(row+e.c,alt,e.w);
                }
                // Root is earlier in natural order. Earlier-panel links
                // override edit spans, as in W773.
                for (Link t:pl.copy[p]) row[t.c]=tx[t.p][t.d];
                valid=true;
                for (Link t:pl.different[p]) if (row[t.c]==tx[t.p][t.d]) {
                    valid=false;
                    break;
                }
                if (valid) break;
                panel_fail++;
            }
            if (!valid) {ok=false; break;}
        }
        if (ok) return pl;
        full_fail++;
    }
    cerr<<"packet cap\n";
    exit(4);
}
void sample_key() {
    iota(base,base+83,0);
    // Fill readers from the complement. Their displaced images take
    // the sampled places, and cannot be selected by a later reader.
    for (int i=0;i<A;i++) {
        int j=A+i+bounded(83-A-i);
        swap(base[A+i],base[j]);
        swap(base[i],base[A+i]);
    }
    for (int i=82;i>A;i--) swap(base[i],base[A+bounded(i-A+1)]);
    for (int a=0;a<A;a++) {
        u[a]=v[a]=0;
        if (bounded(4)>=activity) continue;
        for (;;) {
            int i=bounded(83), j=bounded(82);
            j+=j>=i;
            if ((i<A && base[j]==a) || (j<A && base[i]==a)) {
                rejects++;
                continue;
            }
            u[a]=i; v[a]=j;
            break;
        }
    }
}
void encrypt() {
    for (int p=0;p<9;p++) {
        octet deck[2][83];
        memcpy(deck[0],B,83);
        for (int c=1;c<=len[p];c++) {
            int a=tx[p][c];
            octet *old=deck[(c-1)&1];
            octet *next=deck[c&1];
            ct[p][c]=old[a];
            for (int j=0;j<83;j++) next[j]=old[base[j]];
            swap(next[u[a]],next[v[a]]);
        }
    }
}
#ifdef OVERLAP
#include "overlap.hpp"
#endif
#ifdef CONDITION
#include "conditional.hpp"
#endif
#pragma pack(push,1)
struct Record {
    octet returns;
    uint16_t s2;
    uint32_t s3;
    uint16_t s4;
    octet strict, longest, moved, k, n;
    uint32_t mask1, mask2;
    #ifdef RELAX
    uint32_t iso;
    #ifdef OVERLAP
    uint16_t plan_index;
    uint16_t H;
    #ifdef CONDITION
    octet balanced, distinct;
    #endif
    #endif
    #endif
};
#pragma pack(pop)
struct Count {int epoch; uint16_t n, clock, same;};
Count triples[83*83*83];
int marks[83];
int epoch=0, stamp=0;
int bitmask(int p,int q,int a,int end) {
    int r=0;
    for (int i=end;i>=a;i--) r=2*r+(ct[p][i]!=ct[q][i]);
    return r;
}
int hit(int mask,int w,int deadline) {
    for (int i=1;i<=deadline;i++) if (!((mask>>i)&((1<<w)-1))) return 1;
    return 0;
}
int longest(int mask,int length) {
    int run=0,best=0;
    assert(mask&1);
    for(int i=1;i<length;i++) {
        if ((mask>>i)&1) run=0;
        else {run++;best=max(best,run);}
    }
    return best;
}
Record score(int k) {
    Record r{};
    r.k=k;
    r.mask1=bitmask(0,1,25,49);
    r.mask2=bitmask(6,8,21,42);
    r.returns=hit(r.mask1,4,4)+hit(r.mask1>>8,13,4)+hit(r.mask2,3,4)+hit(r.mask2>>7,3,1);
    r.longest=max(longest(r.mask1,25),longest(r.mask2,11));
    ++stamp;
    for (int c=25;c<=42;c++) if (ct[6][c]!=ct[8][c]) {
        ++r.n;
        for (int p:{6,8}) {
            int &m=marks[ct[p][c]];
            r.moved+=m!=stamp;
            m=stamp;
        }
    }
    for (const Event &e:events) r.s2+=ct[e.p][e.c]==ct[e.q][e.c];
    ++epoch;
    for(int c=1;c<=134;c++) for (int p=0;p<9;p++) if(c+2<=len[p]) {
        const octet *g=ct[p]+c;
        auto &z=triples[(g[0]*83+g[1])*83+g[2]];
        if (z.epoch!=epoch) z={epoch,0,0,0};
        if(z.clock!=c) {z.clock=c; z.same=0;}
        r.s3+=z.n-z.same;
        ++z.n; ++z.same;
    }
    for (int p=0;p<9;p++) {
        ++stamp;
        for (int i=1;i<=len[p];i++) {
            auto &m=marks[ct[p][i]];
            r.s4+=m!=stamp;
            m=stamp;
        }
    }
    // A shared plaintext passage forces a fixed card permutation.
    #ifdef RELAX
    int j=0;
    #endif
    for (Atlas w:windows) {
        ++stamp;
        int repeats=0;
        for(int i=w.a;i<w.a+w.n;i++) {
            auto &m=marks[ct[w.p][i]];
            repeats+=m==stamp;
            m=stamp;
        }
        #ifdef RELAX
        // Check the whole atlas even when only part was planted.
        int8_t src[83],dst[83];
        memset(src,-1,83);
        memset(dst,-1,83);
        bool iso=true;
        for(int i=0;i<w.n;i++) {
            int x=ct[w.p][w.a+i],y=ct[w.q][w.b+i];
            if ((src[x]!=-1 && src[x]!=y)||(dst[y]!=-1 && dst[y]!=x)) {
                iso=false; break;
            }
            src[x]=y; dst[y]=x;
        }
        if(iso) r.iso|=(1u<<j);
        ++j;
        if(!iso) continue;
        #endif
        r.strict+=repeats>=w.need;
    }
    return r;
}
int main(int argc,char **argv) {
    #ifdef CONDITION
    assert(argc==8);
    bool filter=stoi(argv[7]);
    int kept=0;
    #else
    assert(argc==7);
    #endif
    read_input(argv[1]);
    ifstream b(argv[2],ios::binary);
    book.assign(istreambuf_iterator<char>(b),istreambuf_iterator<char>());
    assert(book.size()>500000);
    gen.seed(stoull(argv[3]));
    activity=stoi(argv[4])/25;
    int n=stoi(argv[5]);
    FILE *target=fopen(argv[6],"wb");
    #ifdef RELAX
    #ifdef OVERLAP
    #ifdef CONDITION
    assert(target && sizeof(Record)==32);
    #else
    assert(target && sizeof(Record)==30);
    #endif
    #else
    assert(target && sizeof(Record)==26);
    #endif
    #else
    assert(target && sizeof(Record)==22);
    #endif
    for (int i=0;i<n;i++) {
        auto &pl=sample_text();
        sample_key();
        #ifdef CONDITION
        bool ok=(filter || i<100000) && matches();
        if (filter && !ok) continue;
        #endif
        encrypt();
        auto r=score(pl.k[2]);
        #ifdef OVERLAP
        r.plan_index=&pl-plans.data();
        r.H=excess(6,7,3)+excess(6,8,1)+excess(7,8,-2);
        #endif
        #ifdef CONDITION
        if (filter || i<100000)
            assert(ok==(r.mask1==MASK1 && r.mask2==MASK2 && r.moved==13));
        int h[]={excess(6,7,3),excess(6,8,1),excess(7,8,-2)};
        sort(h,h+3);
        r.balanced=h[0]>=1 && h[1]>=2 && h[2]>=3;
        r.distinct=r.strict==18 && incompatible()==10;
        #ifdef AUDITALL
        if (true) {
        #else
        if (kept++<100) {
        #endif
        #else
        if (i<100) {
        #endif
            for(int z:pl.k) putchar(z);
            fwrite(base,1,83,stdout);
            fwrite(u,1,A,stdout);
            fwrite(v,1,A,stdout);
            for (int p=0;p<9;p++) fwrite(tx[p]+1,1,len[p],stdout);
            fwrite(&r,sizeof r,1,stdout);
        }
        if (fwrite(&r,sizeof r,1,target)!=1) return 5;
    }
    if (fclose(target)) return 6;
    cout <<panel_fail<<" "<<full_fail<<" "<<rejects<<"\n";
    return 0;
}
