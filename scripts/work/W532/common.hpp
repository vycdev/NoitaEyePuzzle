#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using B=uint8_t;
using Wire=array<B,136>;
using Packet=array<Wire,9>;
using Pair=pair<int,int>;
const string dir="generated/work_W532/";
const string out="results/work/W532/";
struct Book {
    string lang;
    int size;
    int vowel[40];
    vector<vector<B>> runs;
    bool step(int c,char t)const{return t=='A'||(t=='V')==bool(vowel[c]);}
};
struct Data {
    int len[9];
    Book books[2];
    Packet wire[1000];
    static void read(istream& f,B* x,int n){
        for(int i=0,v;i<n;++i){f>>v; assert(f&&v>=0&&v<83); x[i]=v;}
    }
    Data(){
        ifstream f(dir+"input");
        for(int& n:len) f>>n;
        for(auto& k:books){
            f>>k.lang>>k.size;
            for(int i=0;i<k.size;++i) f>>k.vowel[i];
            k.runs.resize(50);
            for(auto& r:k.runs){
                int n; f>>n; r.resize(n); read(f,r.data(),n);
            }
        }
        for(auto& p:wire)for(int b=0;b<9;b++) read(f,p[b].data(),len[b]);
        int err; assert(!(f>>err));
    }
};
inline double elapsed(){
    using namespace chrono;
    static auto start=steady_clock::now();
    return duration<double>(steady_clock::now()-start).count();
}
