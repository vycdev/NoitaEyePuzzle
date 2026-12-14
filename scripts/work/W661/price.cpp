#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
using B=uint8_t;
using Ends=array<B,9>;
int dim(const Ends& e){
    int basis[8]={};
    int r=0;
    for(int j=1;j<=8;j++){
        int x=e[0]^e[j];
        while(x){
            int bit=__builtin_ctz(x);
            if(!basis[bit]){basis[bit]=x;r++;break;}
            x ^= basis[bit];
        }
    }
    return r;
}
int main(){
    int count;
    while(cin>>count){
        array<string,9> t;
        for(auto& row:t) cin>>row;
        for(int g=257;g<=511;g+=2){
            array<Ends,256> v{};
            for(int j=0;j<9;j++){
                unsigned a=0;
                B step[256];
                for(int s=0;s<256;s++) step[s]=(2*s)^((s&128)?g:0);
                for(char b:t[j]) a=step[a]^(b-'0');
                v[0][j]=a;
                int x=1;
                for(size_t h=0;h<t[j].size();h++) x=step[x];
                for(int i=1;i<256;i*=2){
                    for(int s=0;s<i;s++) v[s+i][j]=v[s][j]^x;
                    x=step[x];
                }
            }
            int best=9,winner=-1;
            for(int s=0;s<256;s++){
                int r=dim(v[s]);
                if(r<best){best=r;winner=s;}
            }
            cout.put(char(best));cout.put(char(winner));
        }
    }
}
