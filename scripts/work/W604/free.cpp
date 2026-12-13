// Unlimited dedicated aliases. U,V are allowed opening/closing sets.
// A,B are required opening/closing sets. At a tight upper bound every
// still possible positive term must be used and no optional negative may be.
#include <cstdint>
#include <vector>
#include <array>
#include <iostream>
#include <cassert>
#include <algorithm>
#include <chrono>
using namespace std;
using Bits=__uint128_t;
inline int pc(Bits m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
inline int first(Bits m){return uint64_t(m)?__builtin_ctzll(m):64+__builtin_ctzll(m>>64);}
inline Bits bit(int x){return Bits(1)<<x;}
struct State {
    Bits U,V,A=0,B=0;
};
struct Row {
    Bits mask=0;
    vector<int> xs;
    Bits digit[5]={};
    int count(Bits s)const{
        int v=0;
        for(int i=0;i<5;i++)if(digit[i])v+=pc(digit[i]&s)<<i;
        return v;
    }
};
array<Row,18> rows;
int n,mode;
Bits ban[2][83];
long long nodes=0,solutions=0,rounds=0;
bool capped=false;
chrono::steady_clock::time_point begin_time;
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-begin_time).count();}

bool propagate(State &s) {
    Bits pastA=0,pastB=0;
    for(;;){
        rounds++;
        for(Bits m=s.A&~pastA;m;m&=m-1)s.V&=~ban[0][first(m)];
        for(Bits m=s.B&~pastB;m;m&=m-1)s.U&=~ban[1][first(m)];
        pastA=s.A;pastB=s.B;
        if((s.A&~s.U)||(s.B&~s.V)||!s.U||!s.V)return false;
        Bits oldU=s.U,oldV=s.V;
        int available=0;
        for(int i=0;i<18;i++){
            const Row &r=rows[i];
            Bits &possible=i&1?s.V:s.U, &fixed=i&1?s.B:s.A;
            Bits &opp=i&1?s.U:s.V, required=i&1?s.A:s.B;
            if(!(i&1) && (r.mask&s.U) && (r.mask&s.V))available++;
            if(mode==0){
                int slack=r.count(possible)-r.count(required);
                if(slack<0)return false;
                if(!slack){
                    fixed|=possible&r.mask;
                    opp&=~(r.mask&~required);
                }
            }
            // Scan only through last possible required negative, with
            // early exit once the remaining negative mass cannot bind.
            int remaining=r.count(required);
            int balance=0;
            Bits seen=0,tight=0;
            for(int x:r.xs){
                Bits b=bit(x);
                seen|=b;
                if(possible&b)balance++;
                if(required&b){balance--;remaining--;}
                if(balance<0)return false;
                if(!balance)tight=seen;
                if(balance>remaining)break;
            }
            fixed|=possible&tight;
            opp&=~(tight&~required);
            if((s.A&~s.U)||(s.B&~s.V))return false;
        }
        if(available<3)return false;
        if(pastA==s.A&&pastB==s.B&&oldU==s.U&&oldV==s.V)return true;
    }
}
void printset(Bits m){
    for(;m;m&=m-1)cout<<first(m)<<",";
    cout<<" ";
}
void visit(State s) {
    if(capped)return;
    nodes++;
    if(!(nodes%1000000)){
        double t=seconds();
        if(t>=1200){capped=true;return;}
        if(nodes==1000000||nodes%20000000==0)cerr<<"nodes "<<nodes<<" seconds "<<t<<" solutions "<<solutions<<"\n";
    }
    if(!propagate(s))return;
    if(s.U==s.A && s.V==s.B){
        solutions++;
        printset(s.A);printset(s.B);cout<<"\n";
        return;
    }
    int best=-1,x=-1;
    // Prefer a rank with many conflicts still active.
    for(Bits m=(s.U&~s.A)|(s.V&~s.B);m;m&=m-1){
        int y=first(m);
        int a=(s.U&bit(y))?pc(s.V&ban[0][y]):0;
        int b=(s.V&bit(y))?pc(s.U&ban[1][y]):0;
        int score=mode?max(a,b):a+b;
        if(score>best){best=score;x=y;}
    }
    Bits b=bit(x);
    if(s.U&b){State p=s;p.A|=b;visit(p);}
    if(s.V&b){State p=s;p.B|=b;visit(p);}
    s.U&=~b;s.V&=~b;visit(s);
}
int main(int argc,char **argv){
    mode=atoi(argv[1]);
    cin>>n;
    for(int x=0;x<n;x++)ban[0][x]=ban[1][x]=bit(x);
    for(int i=0;i<9;i++){
        Row &r=rows[2*i];
        int len;cin>>len;
        r.xs.resize(len);
        int prev=-1;
        for(int &x:r.xs){
            cin>>x;
            r.mask|=bit(x);
            if(prev!=-1){ban[0][prev]|=bit(x);ban[1][x]|=bit(prev);}
            prev=x;
        }
        for(int x=0;x<n;x++){
            int k=count(r.xs.begin(),r.xs.end(),x);assert(k<32);
            for(int t=0;t<5;t++)if(k>>t&1)r.digit[t]|=bit(x);
        }
        rows[2*i+1]=r;
        reverse(rows[2*i+1].xs.begin(),rows[2*i+1].xs.end());
    }
    begin_time=chrono::steady_clock::now();
    visit({bit(n)-1,bit(n)-1});
    cout<<"end "<<nodes<<" "<<rounds<<" "<<solutions<<" "<<seconds()<<" "<<capped<<"\n";
}
