// Integrated subset likelihood. No optimized subset is produced.
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
using namespace std;
using P=array<int,9>;
using Partition=array<int,5>;
using Menu=array<Partition,3>;
static vector<Menu> orbit;
static vector<int> side;
static vector<int> masks;

static double logmean(const double *weights, int n, int k){
    double c[84]={1};
    double norm=1;
    for(int i=0;i<n;++i){
        for(int j=min(i+1,k);j>=1;--j) c[j]+=weights[i]*c[j-1];
        if(i<k) norm*=(n-i)/double(i+1);
    }
    return log(c[k]/norm);
}
extern "C" double coefficient(const double *weights, int n, int k){
    return logmean(weights,n,k);
}
extern "C" int init(const int *frames){
    P p{0,1,2,3,4,5,6,7,8};
    array<bool,512> needed{};
    do{
        Menu m{};
        bool same=true;
        for(int i=0;i<9;i++){
            same&=(i%2==p[i]%2);
            for(int d=0;d<3;d++) m[d][frames[3*p[i]+d]]|=1<<i;
        }
        for(const auto& part:m) for(auto g:part) needed[g]=true;
        if(same) side.push_back(orbit.size());
        orbit.push_back(m);
    }while(next_permutation(p.begin(),p.end()));
    for(int g=1;g<512;g++) if(needed[g]) masks.push_back(g);
    return masks.size();
}
static double group(const double* ratios,int mask){
    double a[83];
    fill(a,a+83,1.);
    for(int i=0;i<9;i++) if(mask&(1<<i)){
        for(int j=0;j<83;j++) a[j]*=ratios[i*83+j];
    }
    return logmean(a,83,41);
}
static double value(const double* table,const Partition& part){
    double v=0;
    for(auto g:part) v+=table[g];
    return v;
}
extern "C" void evaluate_lr(const double* ratios,int mode,double* out,int* tails){
    double table[512]={};
    double alone=0;
    for(int i=0;i<9;i++){
        table[1<<i]=group(ratios,1<<i);
        alone+=table[1<<i];
    }
    if(mode<0){
        for(int g:masks) if((g&(g-1))!=0) table[g]=group(ratios,g);
    }else{
        for(int d=0;d<3;d++) if(mode==3||mode==d){
            for(int g:orbit.front()[d]) if(g && !table[g]) table[g]=group(ratios,g);
        }
    }
    for(int d=0;d<3;d++) out[d]=value(table,orbit.front()[d])-alone;
    if(mode>=0) return;
    double threshold=max({out[0],out[1],out[2]})+alone-1e-12;
    auto hit=[&](const Menu& m){
        return max({value(table,m[0]),value(table,m[1]),value(table,m[2])})>=threshold;
    };
    tails[0]=tails[1]=0;
    for(const Menu& m:orbit) tails[0]+=hit(m);
    for(int i:side) tails[1]+=hit(orbit[i]);
}
