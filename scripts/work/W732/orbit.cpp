// Consecutive candidate phases in lanes. The anchors name the DRAW
// at clock 0, a bijective shift of the pre-advance states.
#include "ordinal.hpp"
#include <ctime>
#include <string>
using namespace std;

using Bits = U __attribute__((vector_size(32)));
constexpr int width=sizeof(Bits)*8, W=width/64;
constexpr int page=65536;
constexpr int levels=7;
#ifdef REORDER
#include "permute.hpp"
using Schedule=View;
#else
using Schedule=Rows;
#endif
struct Trace {
    string name;
    Schedule times;
#ifdef REORDER
    View panels;
#endif
    array<U,83> hist{};
    U late[2][3][5]{};
};
struct Direct { Bits hi, outside; };
struct Reverse { Bits lo, q0, q3; };
struct Slice { Bits b[levels]; };

inline U power(U x,int e,U p){
    U r=1;
    for(;e;e>>=1,x=x*x%p) if(e&1) r=r*x%p;
    return r;
}

inline Bits forward_mask(const List &ts,const Direct *d) {
    Bits all=~Bits{}, any{}, ext{};
    for(int t:ts){
        all &= d[t].hi;
        any |= d[t].hi;
        ext |= d[t].outside;
    }
    return any & ~all & ext;
}
inline Bits reverse_mask(const List &ts,const Reverse *d){
    Bits low{}, high{}, left{}, right{};
    for(auto i=ts.rbegin();i!=ts.rend();++i){
        auto v=d[*i];
        low |= v.lo;
        high |= ~v.lo;
        left |= v.q0;
        right |= v.q3;
    }
    return (left & high) | (right & low);
}

#ifdef REORDER
inline Bits forward_mask(const Rows &panels,const Direct *d) {
    Bits forced{};
    for(auto &ts:panels) forced|=forward_mask(ts,d);
    return forced;
}
inline Bits reverse_mask(const Rows &panels,const Reverse *d) {
    Bits possible=~Bits{};
    for(auto &ts:panels) possible&=~reverse_mask(ts,d);
    return ~possible;
}
#endif
// Ripple counter. The separate replay reduces triples to carries and parity.
inline Slice forward_count(const Schedule &table,const Direct *d){
    Slice a{};
    for(const auto &row:table){
        Bits inc=forward_mask(row,d);
        for(int k=0;k<levels;++k){
            auto save=a.b[k];
            a.b[k]^=inc;
            inc &= save;
        }
    }
    return a;
}
inline Slice reverse_count(const Schedule &table,const Reverse *d){
    Bits q[83];
    int n=0;
    for(auto i=table.rbegin();i!=table.rend();++i) q[n++]=reverse_mask(*i,d);
    Slice a{};
    for(int k=0;n;++k){
        // Write carries into the already consumed prefix.
        Bits x=q[0];
        int j=1, c=0;
        for(;j+1<n;j+=2){
            auto y=q[j], z=q[j+1];
            auto h=y^z;
            q[c++]=(y&z)|(x&h);
            x^=h;
        }
        if(j<n){ q[c++]=x&q[j]; x^=q[j]; }
        a.b[k]=x;
        n=c;
    }
    return a;
}

inline Bits align_bits(const U *v, int t){
    Bits x{}, y{};
    int j=t/64, k=t%64;
    for(int i=0;i<W;i++) {
        x[i]=v[j+i];
        y[i]=v[j+i+1];
    }
    return k ? (x>>k)|(y<<(64-k)) : x;
}

struct Scan {
    int p,g,inv,limit,n,length=1;
    List sizes;
    U anchor;
    vector<Trace> batch;
    vector<int> states;
    bool rev;
    void read() {
        int jobs,na;
        cin>>p>>g>>anchor>>limit>>n>>na>>jobs;
        assert(1<n && n<=82 && na<=3 && na>0 && limit<p);
        inv=power(g,p-2,p);
        assert(U(g)*inv%p==1);
        sizes.resize(na);
        for(int &a:sizes) cin>>a;
        batch.resize(jobs);
        for(auto &t:batch){
            cin>>t.name;
#ifdef REORDER
            t.times.resize(n);
            t.panels.resize(n);
            int k; cin>>k;
            assert(k<=9);
            for(int i=0;i<n;++i){
                t.panels[i]=read_rows(k);
                for(const auto &v:t.panels[i]) if(v.size()>1){
                    t.times[i].push_back(v);
                    length=max(length,v.back()+1);
                }
                for(auto &v:t.panels[i]) if(!v.empty()) length=max(length,v.back()+1);
            }
#else
            t.times=read_rows(n);
            for(auto &r:t.times){
                sort(r.begin(),r.end());
                r.erase(unique(r.begin(),r.end()),r.end());
                if(!r.empty()) length=max(length,r.back()+1);
            }
#endif
        }
        assert(length<=1024);
        states.resize(page+length+2*width);
    }
    inline U advance(U s) const {
        if(rev) return s*inv%p;
        if(p!=2147483647) return s*g%p;
        U u=s*g;
        U x=(u>>31)+(u&p);
        return x>=U(p) ? x-p : x;
    }
    void refine(Trace &tr,int i,int count){
#ifdef REORDER
        for(int mode=0;mode<2;mode++) for(int a=0;a<int(sizes.size());a++){
            if(count>=sizes[a]) continue;
            int stage=rev ? ::refine<true>(tr.panels,states,i+length-1,-1,p,sizes[a],mode) :
                            ::refine<false>(tr.panels,states,i,1,p,sizes[a],mode);
            ++tr.late[mode][a][stage];
        }
#else
        Rows r(n);
        for(int y=0;y<n;y++)
            for(int t:tr.times[y]) r[y].push_back(states[i+(rev ? length-1-t : t)]);
        for(int mode=0;mode<2;mode++) for(int a=0;a<int(sizes.size());a++){
            if(count>=sizes[a]) continue;
            Bound b=check(r,sizes[a],mode,p);
            assert(b.coarse==count);
            ++tr.late[mode][a][b.stage(n,sizes[a])];
        }
#endif
    }
    inline void tally(Trace &tr,const Slice &z,int base,int valid,int threshold){
        // Bit-matrix transpose, 8 simultaneous counts per word.
        constexpr U mask=0x0101010101010101ULL;
        for(int w=0;w<W;w++){
            U x[levels];
            for(int k=0;k<levels;k++) x[k]=z.b[k][w];
            for(int b=0;b<8;b++){
                U c=0;
                for(int k=0;k<levels;k++) c|=((x[k]>>b)&mask)<<k;
                for(int j=0;j<8;j++){
                    int i=w*64+j*8+b;
                    if(i>=valid) break;
                    int count=(c>>(j*8))&127;
                    assert(count<=n);
                    ++tr.hist[count];
                    if(count<threshold) refine(tr,base+i,count);
                }
            }
        }
    }
    int run(){
        U seed=anchor, total=0, ss=0, blocks=0;
        int offset=rev ? length-1 : 0;
        U pad=power(g,offset,p);
        const int cap=*max_element(sizes.begin(),sizes.end());
        vector<Direct> d(length);
        vector<Reverse> r(length);
        vector<U> a(states.size()/64), b(a.size()), c(a.size());
        for(int done=0;done<limit;done+=min(page,limit-done)){
            if(double(clock())/CLOCKS_PER_SEC>=1495) return 7;
            int m=min(page,limit-done);
            U s=anchor*pad%p;
            for(int i=0;i<int(a.size());i++){
                U x=0,y=0,z=0;
                for(int j=0;j<64;j++){
                    int k=64*i+j;
                    states[k]=int(s);
                    if(rev){
                        // Direct scalar R(2), R(3) bins, no fractional cutoffs.
                        U h=(s+p/2)/p, u=(2*s+p/2)/p;
                        x|=(1-h)<<j;
                        y|=U(u==0)<<j;
                        z|=U(u==2)<<j;
                    }else{
                        x|=U(2*s>U(p))<<j;
                        y|=U(4*min(s,p-s)<U(p))<<j;
                    }
                    s=advance(s);
                }
                a[i]=x; b[i]=y; c[i]=z;
            }
            assert(U(states[offset])==anchor);
            for(int i=offset;i<offset+m;i++){
                total+=states[i];
                ss+=U(states[i])*states[i];
            }
            anchor=states[offset+m];
            assert(anchor==U(states[offset])*power(rev ? inv : g,m,p)%p);
            for(int base=0;base<m;base+=width){
                for(int t=0;t<length;t++){
                    int j=base+(rev ? offset-t : t);
                    if(rev) r[t]={align_bits(a.data(),j),align_bits(b.data(),j),align_bits(c.data(),j)};
                    else d[t]={align_bits(a.data(),j),align_bits(b.data(),j)};
                }
                for(auto &tr:batch){
                    auto z=rev ? reverse_count(tr.times,r.data()) : forward_count(tr.times,d.data());
                    tally(tr,z,base,min(width,m-base),cap);
                }
            }
            ++blocks;
            if(blocks%4096==0) cerr<<(rev?"reverse ":"forward ")<<done+m<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
        if(limit==p-1) assert(seed==anchor);
        cout<<limit<<' '<<total<<' '<<ss<<' '<<blocks<<' '<<double(clock())/CLOCKS_PER_SEC<<'\n';
        for(const auto &tr:batch){
            cout<<tr.name;
            for(int i=0;i<=n;i++) cout<<' '<<tr.hist[i];
            assert(accumulate(tr.hist.begin(),tr.hist.end(),U(0))==U(limit));
            for(int mode=0;mode<2;mode++) for(int a=0;a<int(sizes.size());a++){
                U coarse=accumulate(tr.hist.begin()+sizes[a],tr.hist.end(),U(0)), sum=coarse;
                cout<<' '<<coarse;
                for(int k=1;k<=4;k++){
                    auto x=tr.late[mode][a][k];
                    sum+=x;
                    cout<<' '<<x;
                }
                assert(sum==U(limit));
            }
            cout<<'\n';
        }
        return 0;
    }
};

int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    string mode=argv[1];
    if(mode=="probe"){ probe(); return 0; }
    assert(mode=="forward" || mode=="reverse");
    Scan run;
    run.rev=mode=="reverse";
    run.read();
    return run.run();
}
