#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <map>
#include <set>
using namespace std;
using M=__uint128_t;
M bit(int i){return M(1)<<i;}
int pc(M x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
using Gap=pair<int,int>;
struct Option{
    M mask=0;
    vector<Gap> gaps;
    int n,s;
};
struct Best {
    int forced=100,cost=100,table=-1;
    array<int,9> sizes{},roots{};
};
vector<int> packet[9];
int rev,tab,order[]={4,5,7,2,6,8,1,0,3};
Option build(int p,int n,int s){
    Option out;
    out.s=s;out.n=n;
    int last[256],ends[192]={};
    fill(last,last+256,-1);
    vector<int> piles[2];
    int t=0;
    for(int g:packet[p]){
        int a=last[g],e=0,k=0,f=0,b=0;
        if(!rev){
            for(int j:last)if(j>a)(ends[j]?b:f)++;
            if(a>=0)k=ends[a]?b:f;
        }else{
            if(a<0){f=piles[0].size();b=piles[1].size();}
            else{
                auto &pile=piles[ends[a]];
                auto it=find(pile.begin(),pile.end(),g);
                assert(it!=pile.end());
                k=it-pile.begin();
                pile.erase(it);
            }
        }
        if(a>=0)out.mask|=bit(min(k,n-1-k));
        else{
            int lo=min(f,b),hi=min({(n-1)/2,n-1-b,n-1-f});
            if(rev){
                lo=n;hi=-1;
                for(int j=f;j<n-b;j++){
                    int d=min(j,n-1-j);
                    lo=min(lo,d);hi=max(hi,d);
                }
            }
            assert(lo<=hi);
            out.gaps.push_back({hi,lo});
        }
        int move=(tab>>(2*(3-(2*s+(a>=0)))))&3;
        e=move>>1;s=move&1;
        if(rev)piles[e].insert(piles[e].begin(),g);
        last[g]=t;ends[t++]=e;
    }
    vector<Gap> keep;
    for(auto [h,l]:out.gaps)if(!(out.mask&(bit(h+1)-bit(l))))keep.push_back({h,l});
    out.gaps=keep;
    return out;
}
vector<Option> options[9];
const Option* selected[9];
long long branches[10]={};
void search(int i,M bank,Best &best,bool mixed){
    if(i==9){
        best.forced=min(best.forced,pc(bank));
        vector<Gap> gaps;
        for(auto x:selected)for(auto [h,l]:x->gaps)
            if(!(bank&(bit(h+1)-bit(l))))gaps.push_back(rev?Gap(-l,-h):Gap(h,l));
        sort(gaps.begin(),gaps.end());
        for(auto [a,b]:gaps){
            int h=rev?-b:a,l=rev?-a:b;
            if(!(bank&(bit(h+1)-bit(l))))bank|=bit(rev?l:h);
        }
        if(pc(bank)<best.cost){
            best.cost=pc(bank);best.table=tab;
            for(int p=0;p<9;p++){
                best.sizes[p]=selected[p]->n;
                best.roots[p]=selected[p]->s;
            }
        }
        return;
    }
    int p=order[i];
    for(auto &opt:options[p]){
        M x=bank|opt.mask;
        if(mixed)branches[i]++;
        if(pc(x)>=best.cost && pc(x)>=best.forced)continue;
        selected[p]=&opt;
        search(i+1,x,best,mixed);
    }
}
void print(int n,Best &b){
    cout<<n<<" "<<b.forced<<" "<<b.cost<<" "<<b.table;
    for(int x:b.sizes)cout<<" "<<x;
    for(int x:b.roots)cout<<" "<<x;
    cout<<endl;
}
int main(int argc,char**argv){
    rev=atoi(argv[1]);
    if(rev){swap(order[0],order[1]);swap(order[2],order[3]);}
    int q=0;
    for(auto &v:packet){
        int n;cin>>n;
        v.resize(n);for(int &x:v)cin>>x;
        q=max(q,int(set<int>(v.begin(),v.end()).size()));
    }
    map<int,Best> scores;
    Best mixed;
    mixed.cost=mixed.forced=31;
    for(tab=0;tab<256;tab++){
        vector<Option> varied[9];
        for(int n=q;n<=2*q+1;n++){
            for(int p=0;p<9;p++){
                options[p].clear();
                for(int s=0;s<2;s++){
                    auto x=build(p,n,s);
                    options[p].push_back(x);
                    if(n>=83 && pc(x.mask)<=30)varied[p].push_back(x);
                }
            }
            search(0,0,scores[n],false);
        }
        for(int p=0;p<9;p++){
            set<pair<M,vector<Gap>>> seen;
            options[p].clear();
            for(auto &v:varied[p])if(seen.emplace(v.mask,v.gaps).second)options[p].push_back(v);
        }
        search(0,0,mixed,true);
    }
    for(auto &[n,b]:scores)print(n,b);
    print(-1,mixed);
    for(auto x:branches)cout<<x<<" ";
    cout<<endl;
}
