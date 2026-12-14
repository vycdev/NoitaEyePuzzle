// Enumerate complete shuffles. Derive all j using state increments across
// seeds, then shuffle the tags themselves. A low-bit filter has no false
// negatives. Reconstruct the deck on every tag hit and compare the cards.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using U=uint32_t;
using Wide=uint64_t;
constexpr U P=2147483647;
constexpr int MASK=8191;
using Tuple=array<int,9>;
using Deck=array<int,83>;
struct Target{int k;Tuple sorted;U hash;};
vector<Target> targets;
U lookup[MASK+1],tag[83],addend[83],curr[83];
Wide audit=0,collisions=0,windows=0;

Deck direct(U seed){
    Deck deck;
    iota(deck.begin(),deck.end(),0);
    Wide s=seed;
    for(int i=82;i>0;i--){
        s=s*16807%P;
        swap(deck[i],deck[(i*s+P/2)/P]);
    }
    return deck;
}
void setup(U start){
    mt19937 gen(67315);
    for(;;){
        fill_n(lookup,MASK+1,0);
        for(auto& x:tag)x=gen();
        bool good=true;
        for(auto& t:targets){
            U hash=0;
            for(int j:t.sorted)hash^=tag[j];
            if(hash==0||lookup[hash&MASK]!=0){good=false;break;}
            t.hash=lookup[hash&MASK]=hash;
        }
        if(good)break;
    }
    Wide step=1;
    for(int i=82;i>0;i--){
        step=step*16807%P;
        addend[i]=step;curr[i]=(start-1)*step%P;
    }
}
void candidate(U seed,int pos,U hash){
    auto d=direct(seed);
    Tuple v;
    copy_n(d.begin()+pos,9,v.begin());
    sort(v.begin(),v.end());
    for(const auto& t:targets)if(hash==t.hash){
        if(t.sorted!=v){collisions++;continue;}
        cout<<"hit "<<seed<<" "<<pos<<" "<<t.k;
        for(int i=0;i<9;i++)cout<<" "<<d[pos+i];
        cout<<endl;
    }
}
inline void make(U *d){
    U pick[83];
    for(U i=1;i<=82;i++){
        U z=curr[i]+addend[i];
        if(z>=P)z-=P;
        curr[i]=z;
        Wide v=Wide(z)*i+P/2;
        // Exact division by 2^31-1 in the bounded range v < 83*p.
        pick[i]=(v+(v>>31)+1)>>31;
    }
    memcpy(d,tag,sizeof(tag));
    for(int i=82;i>0;i--)swap(d[i],d[pick[i]]);
}
void checkdeck(U seed,const U *d){
    auto v=direct(seed);
    for(int j=0;j<83;j++)assert(d[j]==tag[v[j]]);
    U key=0;
    for(int i=0;i<9;i++)key^=d[i];
    for(int i=0;i<=74;i++){
        U val=0;
        for(int j=i;j<i+9;j++)val^=tag[v[j]];
        assert(val==key);
        if(i!=74)key^=d[i]^d[i+9];
    }
    audit++;
}
void run(U first,U last){
    auto t=chrono::steady_clock::now();
    for(U seed=first;seed<=last;seed++){
        U d[83];
        make(d);
        if((seed&0x3ffff)==0||seed==first||seed==last||seed==234899046)checkdeck(seed,d);
        U h=d[0]^d[1]^d[2]^d[3]^d[4]^d[5]^d[6]^d[7]^d[8];
        if(h && lookup[h&MASK]==h)candidate(seed,0,h);
        for(int pos=1;pos<=74;pos++){
            h^=d[pos-1]^d[pos+8];
            if(h && lookup[h&MASK]==h)candidate(seed,pos,h);
        }
    }
    windows+=75*Wide(last-first+1);
    cerr<<"Seeds through "<<last<<" batch seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
}
int main(int argc,char **argv){
    U first=stoul(argv[1]),last=stoul(argv[2]);
    int k;
    while(cin>>k){
        Target t{};t.k=k;
        for(int &x:t.sorted)cin>>x;
        sort(t.sorted.begin(),t.sorted.end());
        assert(adjacent_find(t.sorted.begin(),t.sorted.end())==t.sorted.end());
        targets.push_back(t);
    }
    setup(first);
    for(U chunk=(1<<22);first<=last;chunk=min(chunk*2,1u<<26)){
        U finish=min(last,first+chunk-1);
        run(first,finish);
        first=finish+1;
    }
    cout<<"summary "<<windows<<" "<<audit<<" "<<collisions<<endl;
}
