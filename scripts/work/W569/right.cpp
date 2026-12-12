// Index feasibility on the right half alone. No solution labels exported.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using Bits=__uint128_t;
struct Limit{};
struct Search{
    int rev,injective,m,n,k;
    vector<int> t,v,forced,need,have;
    vector<array<int,83>> after;
    vector<array<Bits,83>> mask;
    long long nodes=0;
    Clock::time_point start=Clock::now();
    bool forward(int h){
        int p=0;
        for(int i=0;i<m;i++){
            if(p>n-m+i)return false;
            p=(t[i]>=h?p:after[p][forced[t[i]]])+1;
        }
        return p<=n;
    }
    bool backwards(int h){
        // Reverse traversal, grouped into chunks of 128 rank indicators.
        int pos=0;
        for(int i=m-1;i>=0;--i){
            if(pos+i>=n)return false;
            if(t[i]<h){
                int c=forced[t[i]];
                Bits q=mask[pos/128][c]&(~Bits(0)<<(pos%128));
                while(!q){
                    pos=(pos/128+1)*128;
                    if(pos>=n)return false;
                    q=mask[pos/128][c];
                }
                int j=uint64_t(q)?__builtin_ctzll(uint64_t(q)):64+__builtin_ctzll(uint64_t(q>>64));
                pos=128*(pos/128)+j;
            }
            ++pos;
        }
        return pos<=n;
    }
    bool solve(int h,Bits used){
        if(++nodes>100000000 || (!(nodes%65536) && Clock::now()-start>chrono::seconds(300)))throw Limit();
        if(!(rev?backwards(h):forward(h)))return false;
        if(h==k || (!injective && need[h]==1))return true;
        for(int c=0;c<83;c++){
            Bits b=Bits(1)<<c;
            if((injective && (used&b)) || have[c]<need[h])continue;
            forced[h]=c;
            have[c]-=need[h];
            if(solve(h+1,used|b))return true;
            have[c]+=need[h];
        }
        return false;
    }
    void run(){
        need.resize(k);have.resize(83);forced.resize(k);
        t.resize(m);v.resize(n);
        for(int &x:t){cin>>x;++need[x];}
        assert(is_sorted(need.rbegin(),need.rend()));
        for(int &x:v){cin>>x;++have[x];}
        after.resize(n+1);after[n].fill(n);
        mask.resize((n+127)/128);
        for(int i=n-1;i>=0;--i){
            after[i]=after[i+1];after[i][v[i]]=i;
            int j=n-i-1;
            mask[j/128][v[i]]|=Bits(1)<<(j%128);
        }
        int result=-1;
        try{result=solve(0,0);}catch(Limit&){}
        cout<<result<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    }
};
int main(){
    while(true){
        Search s;
        if(!(cin>>s.rev>>s.injective>>s.m>>s.n>>s.k))break;
        s.run();
    }
}
