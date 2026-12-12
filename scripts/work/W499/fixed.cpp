// Width-24 fixed-phase confirmation. Two exact scores on every draw.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using namespace std;

using Word=array<uint8_t,24>;
constexpr int gear[]={7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9};
mt19937_64 gen;
int uniform_index(uint64_t n) {
    uint64_t x;
    do { x=gen(); } while(x < (-n)%n);
    return x%n;
}

bool bijection(const Word &a,const Word &b) {
    uint8_t f[83]={},g[83]={};
    for(int i=0;i<24;i++) {
        int x=a[i],y=b[i];
        if(f[x] && f[x]!=y+1) return false;
        if(g[y] && g[y]!=x+1) return false;
        f[x]=y+1;
        g[y]=x+1;
    }
    return true;
}

void emit(ostream &out,const Word &w) {
    for(auto x:w) out<<int(x)<<' ';
}

int main(int argc,char **argv) {
    assert(argc==4);
    string name=argv[1];
    ifstream input(name+".txt");
    vector<int> text;
    int x;
    while(input>>x) {assert(x>=0 && x<83); text.push_back(x);}
    assert(text.size()>=24);
    gen.seed(stoull(argv[2]));
    int stride=stoi(argv[3]);
    int size=(text.size()-24)/stride+1;
    ofstream test(name+".sample");
    int counts[17][17][2]={};
    for(int draw=0;draw<(1<<22);draw++) {
        int start=stride*uniform_index(size);
        uint8_t table[83]={};
        bool assigned[83]={};
        Word plain;
        int n=0;
        for(int i=0;i<24;i++) {
            int c=text[start+i];
            if(!table[c]) {
                int v;
                do { v=uniform_index(83); } while(assigned[v]);
                assigned[v]=true;
                table[c]=v+1;
                ++n;
            }
            plain[i]=table[c]-1;
        }
        assert(n<=20);
        Word output[17],pattern[17];
        bool ok[17];
        if(draw<512) { test<<start<<' '; emit(test,plain); }
        for(int p=0;p<17;p++) {
            int g=0,phase=p;
            uint8_t previous[83]={};
            ok[p]=true;
            for(int i=0;i<24;i++) {
                int v=(plain[i]+g)%83;
                output[p][i]=v;
                pattern[p][i]=previous[v]?i+1-previous[v]:0;
                previous[v]=i+1;
                if(pattern[p][i]==1) ok[p]=false;
                g+=gear[phase];
                if(++phase==17) phase=0;
            }
            assert(ok[p]==(adjacent_find(output[p].begin(),output[p].end())==output[p].end()));
            if(draw<512) emit(test,output[p]);
        }
        for(int p=0;p<17;p++) for(int q=p+1;q<17;q++) {
            int result=0;
            if(ok[p] && ok[q]) {
                bool same=pattern[p]==pattern[q];
                assert(same==bijection(output[p],output[q]));
                ++counts[p][q][same];
                result=1+int(same);
            }
            if(draw<512) test<<result<<' ';
        }
        if(draw<512) test<<'\n';
    }
    ofstream out(name+".counts");
    for(int p=0;p<17;p++) for(int q=p+1;q<17;q++)
        out<<p<<' '<<q<<' '<<counts[p][q][0]<<' '<<counts[p][q][1]<<'\n';
}
