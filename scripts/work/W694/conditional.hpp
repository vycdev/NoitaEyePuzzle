#pragma once
// W694 fixed per-panel margins and fixed cross-panel digrams.
// One hub and conditionally independent endpoints. No burn-in assumption.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
using namespace std;

using Wire = array<vector<int>,9>;
const int K=83*83;
int code(const vector<int>& row,int x){return 83*row[x]+row[x+1];}
Wire mobile;

struct State {
    Wire w;
    // Number of digrams per panel, and mask of panels having each digram.
    array<array<uint16_t,K>,9> freq{};
    array<int,K> mask{};
    void update(int i,int h,int delta) {
        if(delta==1){
            if(!freq[i][h]++) mask[h]|=1<<i;
        }else{
            assert(freq[i][h]>0);
            if(!--freq[i][h]) mask[h]&=~(1<<i);
        }
    }
    explicit State(const Wire& input):w(input){
        for(int i=0;i<9;++i) for(int x=1;x<(int)w[i].size();++x)
            update(i,code(w[i],x-1),1);
    }
    bool attempt(int i,int x,int y){
        auto& row=w[i];
        if(row[x]==row[y]) return false;
        if(x>y) swap(x,y);
        int pos[4],m=0;
        if(x) pos[m++]=x-1;
        pos[m++]=x;
        if(y>x+1) pos[m++]=y-1;
        if(y+1<(int)row.size()) pos[m++]=y;
        int prior[4];
        for(int k=0;k<m;++k) prior[k]=code(row,pos[k]);
        swap(row[x],row[y]);
        for(int k=0;k<m;++k){
            int p=pos[k];
            if(row[p]==row[p+1] || (mask[code(row,p)]&~(1<<i))){
                swap(row[x],row[y]);
                return false;
            }
        }
        for(int k=0;k<m;++k){
            update(i,prior[k],-1);
            update(i,code(row,pos[k]),1);
        }
        return true;
    }
    bool slow(int i,int x,int y) const {
        auto row=w[i];
        if(row[x]==row[y]) return false;
        swap(row[x],row[y]);
        if(adjacent_find(row.begin(),row.end())!=row.end()) return false;
        for(int a=0;a<9;++a) if(a!=i){
            for(int t=1;t<(int)w[a].size();t++){
                for(int p:{x-1,x,y-1,y}) if(p>=0 && p+1<(int)row.size())
                    if(w[a][t-1]==row[p] && w[a][t]==row[p+1]) return false;
            }
        }
        return true;
    }
};
