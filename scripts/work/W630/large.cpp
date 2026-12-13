#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Clock=chrono::steady_clock;
int count_bits(Mask m){
    return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));
}
bool distinct=false;
long long limit=2000000000;
struct Search{
    vector<vector<Mask>> groups;
    int k,depth=1;
    long long attempts=0;
    Clock::time_point start;
    bool reverse;
    int walk(Mask u,int i,Mask used=1){
        depth=max(depth,i);
        if(i==(int)groups.size()) return 1;
        if(attempts+groups[i].size()>limit ||
           chrono::duration<double>(Clock::now()-start).count()>=90) return -1;
        int target=count_bits(u)+count_bits(groups[i].front())-k;
        for(int j=0;j<(int)groups[i].size();++j){
            Mask g=groups[i][j];
            if(distinct && ((used>>j)&1)) continue;
            ++attempts;
            if(reverse ? count_bits(g&u)>=target : count_bits(g|u)<=k){
                int z=walk(u|g,i+1,used|(Mask(1)<<j));
                if(z) return z;
            }
        }
        return 0;
    }
    void run(vector<Mask> sets,int mod,int size,bool second){
        k=size;
        reverse=second;
        if(second) swap(sets[0],sets[1]);
        start=Clock::now();
        for(auto s:sets){
            vector<Mask> v;
            for(int j=0;j<mod;++j){
                Mask x=0;
                if(second){
                    for(int i=0;i<mod;++i) if((s>>i)&1) x|=Mask(1)<<((i+mod-j)%mod);
                }else x=((s<<j)|(s>>(mod-j)))&((Mask(1)<<mod)-1);
                v.push_back(x);
            }
            groups.push_back(v);
        }
        int status=count_bits(sets[0])>k?0:walk(sets[0],1);
        cout<<status<<" "<<attempts<<" "<<depth<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" ";
    }
};
int main(int argc,char** argv){
    distinct=argc>1;
    if(argc>2) limit=100000000;
    int mod,size,n;
    while(cin>>mod>>size>>n){
        vector<Mask> sets;
        for(int i=0;i<n;++i){
            string bits;cin>>bits;
            Mask s=0;
            for(char ch:bits) s=s*2+(ch=='1');
            sets.push_back(s);
        }
        Search().run(sets,mod,size,false);
        Search().run(sets,mod,size,true);
        cout<<endl;
    }
}
