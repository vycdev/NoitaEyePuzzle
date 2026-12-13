#include <cstdio>
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <vector>
using namespace std;
// Missing-ticket multisets are ternary digit vectors. Precompute every
// completion which can precede a given partial word.
using U=__uint128_t;
struct Set{U a=0,b=0;};
Set compatible[6][11][243];
int power3[6]={1,3,9,27,81,243};
int loc[9][83][140],num[9][83];
void prepare(){
    for(int k=1;k<=5;k++)for(int before=0;before<power3[k];before++){
        int skip=0;
        for(int i=0;i<k;i++)skip+=before/power3[i]%3;
        for(int first=0;first<power3[k];first++){
            bool ok=true;
            for(int i=0;i<k;i++)if(first/power3[i]%3+before/power3[i]%3>2)ok=false;
            if(ok){
                auto &m=compatible[k][skip][first];
                if(before<128)m.a|=U(1)<<before;
                else m.b|=U(1)<<(before-128);
            }
        }
    }
}
int check(int* pool,int k,int panels=511){
    int L=k*2,word[9][140],n[9]={},valid=(1<<L)-1;
    Set viable[10];
    for(int s=0;s<L;s++)viable[s]={~U(0),~U(0)};
    for(int b=0;b<9;b++){
        if(!(panels>>b&1))continue;
        for(int j=0;j<k;j++){
            int x=pool[j];
            for(int i=0;i<num[b][x];i++)word[b][n[b]++]=loc[b][x][i]*8+j;
        }
        sort(word[b],word[b]+n[b]);
        for(int s=0;s<L;s++)if((valid>>s)&1){
            int digit[5]={},v=0;
            for(int j=0;j<n[b];j++){
                if((j+s)%L==0)fill(digit,digit+k,0);
                int x=word[b][j]%8;
                if(++digit[x]>2){valid^=1<<s;break;}
                if(j+s<L)v+=power3[x];
            }
            if((valid>>s)&1){
                auto c=compatible[k][s][v];
                viable[s].a&=c.a;viable[s].b&=c.b;
            }
        }
        if(!valid)return 0;
    }
    for(int s=0;s<L;s++)if(((valid>>s)&1)&&(viable[s].a||viable[s].b))return 2;
    return 1;
}
void input_replay_shared(){
    prepare();
    for(int b=0;b<9;b++){
        int n;scanf("%d",&n);
        for(int j=0;j<n;j++){
            int a;scanf("%d",&a);loc[b][a][num[b][a]++]=j;
        }
    }
}
#ifndef STOCKS
int main(int argc,char **argv){
    input_replay_shared();
    FILE* f=fopen(argv[1],"rb");assert(f);
    uint64_t code;
    while(fread(&code,8,1,f)){
        int pool[5],k=0;
        while(code){pool[k++]=(code&127)-1;code>>=7;}
        putchar(check(pool,k));
    }
}
#endif
