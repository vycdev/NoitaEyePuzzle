// Independent projected-support checker for disjoint incompatibility certificates.
// Uses per-panel bit sets of residues and computes successors on demand.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

using Bits=__uint128_t;
using State=array<unsigned short,9>;
constexpr Bits full=(Bits(1)<<83)-1;
Bits possible[9][1024]; // h + d*p modulo 83
int bank[41];
int wire[9][97];
int step_[9];

int low(Bits x){
    return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll(x>>64);
}

Bits translate(Bits x,int c){
    // h+d*p belongs to possible. Its residue is c - shift.
    return ((x<<(83-c))&full)|(x>>c);
}

void init(){
    for(int &x:bank) cin>>x;
    for(int d:{1,2,4,5,7,8}){
        for(int p=0;p<83;p++) if(p*d%83==1) step_[d]=p;
        for(int s=1;s<1024;s++){
            Bits v=0;
            for(int p:bank) for(int h=0;h<=9;h++) if(s>>h&1)
                v|=Bits(1)<<((p*d+h)%83);
            possible[d][s]=v;
        }
    }
}

int check(int n,int span,int first,int last,const string &order){
    vector<State> active(1);
    for(int i=0;i<n;i++) active[0][i]=(1<<(span+1))-1;
    for(int t=first;t<=last;t++){
        int d=order[t%6]-'0';
        vector<State> next;
        for(const auto &row:active){
            Bits shared=full;
            for(int i=0;i<n && shared;i++)
                shared&=translate(possible[d][row[i]],wire[i][t]);
            // The common value is minus the residue of the addition.
            for(;shared;shared&=shared-1){
                int residue=low(shared);
                int extra=residue?83-residue:0;
                State dst={};
                for(int i=0;i<n;i++){
                    int x=wire[i][t]-extra;
                    for(int hbits=row[i];hbits;hbits&=hbits-1){
                        int h=__builtin_ctz(hbits);
                        int p=((166+x-h)*step_[d])%83;
                        if(binary_search(bank,bank+41,p)){
                            int q=(d*p+h-x)/83;
                            assert(q>=0 && q<=9);
                            dst[i]|=1<<q;
                        }
                    }
                    assert(dst[i]);
                }
                next.push_back(dst);
            }
        }
        if(next.empty()) return t;
        sort(next.begin(),next.end());
        next.erase(unique(next.begin(),next.end()),next.end());
        active.swap(next);
    }
    return last+1;
}

int main(){
    init();
    int n,len,groups;
    while(cin>>n>>len>>groups){
        for(int i=0;i<n;i++) for(int t=0;t<len;t++) cin>>wire[i][t];
        for(int j=0;j<groups;j++){
            string order;
            int k;
            cin>>order>>k;
            for(int i=0;i<k;i++){
                int width,a,b;
                cin>>width>>a>>b;
                cout<<check(n,width,a,b,order)<<' ';
            }
            cout<<'\n';
        }
    }
}
