#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U = uint64_t;
using Key = array<int, 33>;
constexpr int P=2147483647;
struct Panel {
    int n, g[200], y[200], z[200], table[200][33];
};
struct Packet {
    int m, w, stop, mul, slot, prev, n;
    int deck[83], index[83];
    Panel p[9];
    void read() {
        cin >> m >> w >> stop >> mul >> slot >> prev >> n;
        assert(cin && m<=82 && w<=32 && n<=9);
        for(int i=0;i<=m;i++){
            cin >> deck[i]; index[deck[i]]=i;
        }
        for(int a=0;a<n;a++){
            auto &t=p[a]; cin >> t.n; assert(t.n<=200);
            int last=prev;
            for(int i=0;i<t.n;i++){
                cin >> t.g[i];
                int r=index[t.g[i]];
                assert(last!=t.g[i]);
                t.y[i]=r-(r>index[last]);
                t.z[i]=1+(slot?r:t.g[i]);
                last=t.g[i];
            }
            for(int i=0;i<t.n;i++)
                for(int j=0;j<=w && i+j<t.n;j++) cin >> t.table[i][j];
            assert(cin);
        }
    }
};
// Each code is 8 times the valid prefix length plus a fault number.
enum { PASS, EMPTY, LONGWORD, ZERO, EXCESS };
using Answer = array<int,3>;
static inline U mix(U x){
    x = (x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x = (x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
struct Summary {
    U count=0, reasons[5]={}, digest=0;
    int lo=2000, hi=-1;
    void put(U id, int code){
        count++;
        reasons[code%8]++;
        digest+=mix((id+1)*0x9e3779b97f4a7c15ULL+code);
        lo=min(lo,code/8); hi=max(hi,code/8);
    }
    void write(){
        cout << "[" << count;
        for(auto r:reasons) cout << "," << r;
        cout << "," << lo << "," << hi << "," << digest << "]";
    }
};
static double elapsed(){return double(clock())/CLOCKS_PER_SEC;}
static void budget(){
    if(elapsed()>=1499) {cerr<<"CPU cap. Unfinished groups UNKNOWN\n"; exit(2);}
}
struct Audit {
    Summary s[3];
    void record(U id, const Answer& ans){
        for(int a=0;a<3;a++)s[a].put(id,ans[a]);
        if(!(id&65535))budget();
    }
    void write(int ci, int family){
        cout << "[" << ci << "," << family;
        for(auto &v:s){ cout << ","; v.write(); }
        cout << "," << elapsed() << "]" << endl;
    }
};
