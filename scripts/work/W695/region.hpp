// Reporting for two independent parameter-region enumerators. No geometry here.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <vector>
namespace report {
using Num=unsigned long long;
using Card=unsigned char;
using Perm=std::array<Card,83>;
using Panel=std::vector<int>;
constexpr int P=2147483647;
constexpr int S=234899046;
int stride, horizon, samples;
Panel data[9];
std::map<int,std::map<int,Num>> depth;
std::set<Perm> decks;
std::map<int,Num> widths, cuts;
int cells=0,cap=0,maxrows=0;
Num packets=0,full=0,sig=0,failures=0,selected=0;
bool control=false;
std::vector<Num> hashes;
auto begin=std::chrono::steady_clock::now();
Num hash(Num x){
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;
    x^=x>>27;x*=0x94d049bb133111ebULL;
    return x^(x>>31);
}
void init(int argc,char**argv){
    assert(argc==4||argc==5);
    if(argc==5){control=true;selected=strtoull(argv[4],nullptr,10);}
    stride=atoi(argv[1]);horizon=atoi(argv[2]);samples=82*(1+horizon);
    assert(stride==82||stride==83);
    std::ifstream f(argv[3]);
    for(auto& d:data){
        int n;f>>n;assert(n>0&&n<256);
        d.resize(n);
        for(int& v:d){f>>v;assert(0<=v&&v<83);}
    }
    assert(f.good());
}
void enter(const Perm& d,Num h){
    cells++;
    for(int k=0;k<9;k++) assert(d[k+74]==data[k][0]);
    decks.insert(d);
    hashes.push_back(h);
}
void cut(int inv,int k,int a){
    ++widths[100*inv+a];
    ++cuts[1000000*inv+10000*a+k];
}
// Each trial reports the number of matched events and the missing reader.
void result(Num face,int inv,int k,int a,int dk,int frame,int m,int len,int missing,
            const int* tokens){
    const int code=1000*inv+10*a+dk*2+(frame==3);
    depth[code][len]++;
    packets+=m==0;
    Num id=hash(Num(code)*100000000+k*10+m);
    failures+=hash(face^id^((Num(len)<<8)+missing+1));
    if(missing<0){
        full++;
        std::cout<<"full "<<face<<" "<<inv<<" "<<k<<" "<<a<<" "<<dk<<" "<<frame<<" "<<m;
        for(int i=0;i<len;i++) std::cout<<" "<<tokens[i];
        std::cout<<"\n";
    }
}
void finish(){
    std::sort(hashes.begin(),hashes.end());
    assert(std::adjacent_find(hashes.begin(),hashes.end())==hashes.end());
    for(Num h:hashes) sig=hash(sig^h);
    std::cout<<"totals "<<cells<<" "<<decks.size()<<" "<<maxrows<<" "<<cap<<" "
             <<packets<<" "<<full<<" "<<sig<<" "<<failures<<"\n";
    for(auto& [key,v]:widths) std::cout<<"width "<<key<<" "<<v<<"\n";
    for(auto& [key,v]:cuts) std::cout<<"cut "<<key<<" "<<v<<"\n";
    for(auto& [key,v]:depth) for(auto& [d,value]:v)
        std::cout<<"depth "<<key<<" "<<d<<" "<<value<<"\n";
    std::cerr<<std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count()<<"\n";
}
}
