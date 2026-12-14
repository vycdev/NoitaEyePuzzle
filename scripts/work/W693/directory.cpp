// W693: all affine row numbering conventions. Ascending numerical labels,
// base-deck positions and positions after framing. No row or naming fit.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <string>
#include <vector>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
using namespace std;
using C = unsigned char;
using Deck = array<C,96>; // last 13 bytes are inert SIMD padding
using Wire = vector<C>;
using Clock = chrono::steady_clock;
using Hist = array<long long,84>;
const string OUT = "results/work/W693/";
const string names[]={"E1","W1","E2","W2","E3","W3","E4","W4","E5"};
const string order[]={"number","deck","framed"};
const string moves[]={"swap","extract","cut"};
Wire source[9], checkwire[9], plants[4];
Deck advance_slot[3][83];

Deck identity(){
    Deck d{};
    iota(d.begin(),d.begin()+83,0);
    return d;
}
int locate(const Deck& d, C g){
    auto p=(const C*)memchr(d.data(),g,83);
    assert(p);
    return int(p-d.data());
}
inline Deck lookup(const Deck& table, const Deck& codes) {
    Deck result{};
#if defined(__aarch64__)
    uint8x16x4_t low = vld1q_u8_x4(table.data());
    uint8x16x2_t high = vld1q_u8_x2(table.data()+64);
    for (int i=0;i<96;i+=16) {
        auto x=vld1q_u8(codes.data()+i);
        auto y=vqtbl4q_u8(low,x);
        auto z=vqtbx2q_u8(y,high,vsubq_u8(x,vdupq_n_u8(64)));
        vst1q_u8(result.data()+i,z);
    }
#else
    for(int i=0;i<83;++i)result[i]=table[codes[i]];
#endif
    return result;
}
C readcard(){
    int v; cin>>v;
    assert(cin && v>=0 && v<83);
    return C(v);
}
Deck readdeck(){
    Deck d{};
    for(int i=0;i<83;++i) d[i]=readcard();
    Deck s=d;
    sort(s.begin(),s.begin()+83);
    assert(s==identity());
    return d;
}
void readpacket(Wire* data) {
    for(int i=0;i<9;++i) {
        int n;cin>>n;
        assert(n>0 && n<=137);
        for(int j=0;j<n;++j)data[i].push_back(readcard());
    }
}
struct Stop {
    Deck base,pos;
    Deck gather[2][83][70],dest[2][83][70];
    void load(){
        base=readdeck();pos=readdeck();
        for(int i=0;i<83;++i)assert(base[pos[i]]==i);
        for(int i=0;i<9;++i)assert(base[74+i]==source[i][0]);
        for(int h=0;h<83;++h){
            Deck f=readdeck(),b=readdeck();
            assert(!f[0] && !b[0]);
            for(int inv=0;inv<2;inv++){
                auto& q=gather[inv][h];
                auto& s=dest[inv][h];
                q[0]=inv?b:f;
                for(int u=1;u<70;u++)for(int j=0;j<83;++j)
                    q[u][j]=q[u-1][q[u-1][j]];
                // Scatter permutations by cycling each starting slot's destination.
                for(int j=0;j<83;++j){
                    int len=0, x=j, cycle[83];
                    do {
                        cycle[len++]=x;
                        x=inv?f[x]:b[x];
                    }while(x!=j);
                    for(int e=1,u=0;u<70;u++,e=e*2%len)
                        s[u][j]=cycle[e%len];
                }
                for(int u=0;u<70;u++){
                    assert(lookup(q[u],s[u])==identity());
                    for(int j=0;j<83;j++)assert(s[u][q[u][j]]==j);
                }
            }
        }
    }
} stops[2];

struct Setting {
    int stop,orderid,start,frame,move,inv,square;
    string tag()const{
        return string("label-")+(stop?"82":"9")+"-"+order[orderid]+"-"+
              to_string(start)+(frame?"-frame-":"-reserved-")+moves[move]+
              (inv?"-inverse":"-direct")+(square?"-square":"-static");
    }
};
struct Start {
    Deck deck,pos,index,sequence;
    void init(Setting k, C prefix){
        auto& m=stops[k.stop];
        deck=m.base;
        pos=m.pos;
        if(k.frame){
            swap(deck[0],deck[locate(deck,prefix)]);
            swap(pos[m.base[0]],pos[prefix]);
        }
        index=k.orderid==0?identity():(k.orderid==1?m.pos:pos);
        sequence=k.orderid==0?identity():(k.orderid==1?m.base:deck);
        for(int i=0;i<83;++i)assert(index[sequence[i]]==i && deck[pos[i]]==i);
    }
};

// Physical move in the gather simulator. The scatter simulator uses
// precomputed old-slot -> new-slot maps instead.
inline void move_to_top(Deck& d,int r,int kind){
    if(!kind) swap(d[0],d[r]);
    else if(kind==1){
        C c=d[r];memmove(d.data()+1,d.data(),r);d[0]=c;
    }else{
        Deck old=d;
        memcpy(d.data(),old.data()+r,83-r);
        memcpy(d.data()+83-r,old.data(),r);
    }
}
struct Metrics {
    __uint128_t used=0;
    int width=0, overflow=-1, top=-1, prefix[2]{}, longest[2]{}, run[2]{};
    void add(int i, int start, int rank){
        if(!rank){top=i;return;}
        auto mask=__uint128_t(1)<<rank;
        if(!(used&mask)) {
            used|=mask;
            if(++width==38)overflow=i;
        }
        for(int j=0;j<2;++j){
            if(rank<=27+3*j){
                prefix[j]+=(prefix[j]==i-start);
                longest[j]=max(longest[j],++run[j]);
            }else run[j]=0;
        }
    }
};

Metrics trace(const Setting k, const Start& reset, const Wire& w,const Wire& check,
              int a, int b, const Wire* plant=nullptr, Wire* save=nullptr){
    auto& m=stops[k.stop];
    Deck d=reset.deck, p=reset.pos;
    Deck directory{},forward{};
    for(int j=0,x=b;j<83;++j){
        directory[j]=(a*int(reset.index[j])+b)%83;
        forward[reset.sequence[j]]=x;
        x+=a;if(x>=83)x-=83;
    }
    assert(directory==forward);
    C count[83]{}, seen[83]{};
    Metrics result;
    for(int i=0;i<k.start;++i)assert(w[i]==check[i]);
    int n=plant?int(plant->size()):int(w.size())-k.start;
    for(int j=0;j<n;++j){
        int i=k.start+j;
        int g=plant?d[(*plant)[j]]:w[i];
        int r=locate(d,g);
        result.add(i,k.start,r);
        if(!r){
            assert(!plant && p[check[i]]==0);
            break;
        }
        if(save)save->push_back(C(r));
        if(plant)assert((*plant)[j]==r);
        // Given just the rank, recover the emitted label in the second deck.
        int out=locate(p,r);
        assert(out==g && (plant || out==check[i]));
        auto h=directory[g];
        int visit=k.square?count[g]++:0;
       assert(visit<70);
        move_to_top(d,r,k.move);
        d=lookup(d,m.gather[k.inv][h][visit]);
        int row=forward[out];
        int exponent=k.square?seen[row]++:0;
        p=lookup(m.dest[k.inv][row][exponent],lookup(advance_slot[k.move][r],p));
        assert(d[0]==g && !p[g]);
    }
    for(int j=0;j<83;++j)assert(p[d[j]]==j);
    return result;
}
struct Summary {
    Hist panel[9]{},packet{};
    int prefix[2]{},longest[2]{},complete[2]{};
    int top=0,pass=0,panels=0,total=0,latest=-1,packpass=0;
    long long events=0;
    void include(const Metrics& z, int i,int n) {
        ++panels;
        if(z.top>=0){++top;return;}
        ++panel[i][z.width];
        events+=n;
        pass+=(z.width<=37);
        latest=max(latest,z.overflow);
        for(int j=0;j<2;++j){
            prefix[j]=max(prefix[j],z.prefix[j]);
            longest[j]=max(longest[j],z.longest[j]);
            complete[j]+=(z.prefix[j]==n);
        }
    }
    void emit(ostream& out,const string& name){
        out<<name<<","<<total<<","<<panels<<","<<events<<","<<top<<","<<pass<<","<<packpass
           <<","<<latest;
        for(int j=0;j<2;++j)out<<","<<prefix[j]<<","<<longest[j]<<","<<complete[j];
        out<<"\n";
    }
    void hist(ostream& out,const string& name){
        for(int i=0;i<10;++i){
            auto& arr=i==9?packet:panel[i];
            for(int j=0;j<=82;++j) if(arr[j])
                out<<name<<","<<(i==9?"all":names[i])<<","<<j<<","<<arr[j]<<"\n";
        }
    }
};

int main(){
    auto t0=Clock::now();
    auto elapsed=[&](){return chrono::duration<double>(Clock::now()-t0).count();};
    readpacket(source);readpacket(checkwire);
    for(auto& m:stops)m.load();
    for(auto& w:plants)for(int j=0;j<136;++j)w.push_back(readcard());
    for(int r=1;r<83;++r) for(int j=0;j<83;++j){
        advance_slot[0][r][j]=(j==r?0:j==0?r:j);
        advance_slot[1][r][j]=(j==r?0:j+(j<r));
        advance_slot[2][r][j]=(83+j-r)%83;
    }
    vector<Setting> keys;
    int controls=0;
    for(int stop:{0,1})for(int start:{1,3})for(int frame:{0,1}){
        // No two row order conventions here differ by an affine map:
        // if they did, normalizing the first two labels to 0,1 would agree.
        set<Deck> distinct;
        for(int ord=0;ord<=1+frame;++ord){
            Start q;
            q.init({stop,ord,start,frame,0,0,0},source[0][start-1]);
            auto d=q.index;
            int slope=1;
            while((83+int(d[1])-d[0])*slope%83!=1)++slope;
            int b=d[0];
            for(int j=0;j<83;++j)d[j]=(83+int(d[j])-b)*slope%83;
            assert(distinct.insert(d).second);
            for(int mv:{0,1,2})for(int inv:{0,1})for(int sq:{0,1}){
                Setting k{stop,ord,start,frame,mv,inv,sq};
                keys.push_back(k);
                for(int l=0;l<4;++l){
                    auto z=trace(k,q,source[0],checkwire[0],l%2?82:37,63,&plants[l]);
                    assert(z.top<0 && z.prefix[l/2]==136 && z.width<=27+3*(l/2));
                    ++controls;
                }
            }
        }
    }
    assert(keys.size()==240);
    cout<<"passed "<<controls<<" controls at "<<elapsed()<<"s"<<endl;
    ofstream stats(OUT+"directory.csv"),hist(OUT+"widths.csv"),py(OUT+"original.csv");
    assert(stats && hist && py);
    stats<<"program,programs,panels,events,top,panel_pass37,packet_pass37,latest_overflow,"
           "prefix27,run27,full27,prefix30,run30,full30\n";
    hist<<"scope,panel,support,count\n";
    Summary all;
    int ix=0;
    for(auto k:keys){
        Start start[9];
        for(int i=0;i<9;++i)start[i].init(k,source[i][k.start-1]);
        Summary group;
        for(int a=1;a<83;++a)for(int b=0;b<83;++b){
            Metrics z[9];
            __uint128_t packet=0;
            bool valid=true;
            bool original=(a==1 && !b && k.orderid!=2);
            for(int i=0;i<9;++i){
                auto& w=source[i];
                auto& v=z[i];
                v=trace(k,start[i],w,checkwire[i],a,b);
                valid&=(v.top<0);
                packet|=v.used;
                int n=int(w.size())-k.start;
                if(v.longest[1]>=20 || v.prefix[1]==n){
                    Wire ranks;
                    trace(k,start[i],w,checkwire[i],a,b,nullptr,&ranks);
                    cout<<"REVIEW "<<k.tag()<<" "<<a<<" "<<b<<" "<<names[i];
                    for(int x:ranks)cout<<" "<<x;
                    cout<<endl;
                }
                if(!original){
                    group.include(v,i,n);
                    all.include(v,i,n);
                }
            }
            int width=__builtin_popcountll(uint64_t(packet))+__builtin_popcountll(uint64_t(packet>>64));
            if(original){
                for(int i=0;i<9;++i){
                    auto& v=z[i];
                    py<<k.tag()<<","<<names[i]<<","<<width<<","<<v.width<<","<<v.overflow<<","
                      <<v.prefix[0]<<","<<v.prefix[1]<<","<<v.longest[0]<<","<<v.longest[1]<<"\n";
                }
            }else{
                for(auto acc:{&group,&all}){
                    ++acc->total;
                    if(valid){++acc->packet[width];acc->packpass+=(width<=37);}
                }
            }
        }
        group.emit(stats,k.tag());

        if(++ix%10==0 || ix==1)cout<<ix<<" / "<<keys.size()<<" at "<<elapsed()<<"s"<<endl;
    }
    assert(all.total==240*6806-192);
    all.emit(stats,"all");
    all.hist(hist,"all");
    all.emit(cout,"all");
    assert(stats && hist && py);
}
