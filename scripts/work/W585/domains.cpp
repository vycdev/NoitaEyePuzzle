// Carry and label support propagation. A fixed point only passes a relaxation.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

using Wide=__uint128_t;
using Domains=array<Wide,83>;
using Order=array<int,6>;
constexpr Wide ALL=(Wide(1)<<83)-1;
Wide relation[135][9][10][10];
vector<vector<int>> wire;
int radix=83;

int low(Wide x){
    return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll(x>>64);
}

int card(Wide x){
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}

// Alternating reachability on the relaxed graph only. On failure check
// the cardinalities directly on the original rows. No matching exported.
bool hall(const Domains &u,int n=83){
    int parent[83];
    fill_n(parent,n,-1);
    Wide left,right;
    auto visit=[&](auto &&self,int i)->bool{
        left|=Wide(1)<<i;
        while(Wide r=u[i]&~right){
            int c=low(r);
            right|=Wide(1)<<c;
            if(parent[c]<0 || self(self,parent[c])){
                parent[c]=i;
                return true;
            }
        }
        return false;
    };
    for(int i=0;i<n;i++){
        left=right=0;
        if(!visit(visit,i)){
            Wide neighbors=0;
            for(int j=0;j<n;j++) if(left>>j&1) neighbors|=u[j];
            assert(card(neighbors)<card(left));
            return false;
        }
    }
    return true;
}

void toy(){
    for(int mask=0;mask<512;mask++){
        Domains u={};
        for(int i=0;i<3;i++) u[i]=mask>>(i*3)&7;
        bool possible=false;
        for(int x=0;x<3;x++) for(int y=0;y<3;y++) for(int z=0;z<3;z++)
            if(x!=y && y!=z && z!=x && (u[0]>>x&1) && (u[1]>>y&1) && (u[2]>>z&1))
                possible=true;
        assert(possible==hall(u,3));
    }
}

void build(int b,const vector<int>& bank){
    for(int t=0;t<135;t++) for(int d:{1,2,4,5,7,8}) for(int h=0;h<10;h++){
        auto &r=relation[t][d][h];
        fill_n(r,10,Wide(0));
        for(int p:bank){
            int z=p*d+h+b*t;
            r[z/83]|=Wide(1)<<(z%83);
        }
    }
}

// Forward, revise the three incident variable domains in place.
bool revise(const Order &order,int group,Domains &u){
    int state[9][136];
    for(auto &row:state){
        fill_n(row,136,1023);
        row[0]=1;
    }
    u.fill(ALL);
    bool changed;
    do{
        changed=false;
        for(int i=0;i<9;i++) if(group>>i&1){
            auto &s=state[i];
            for(int t=0;t<int(wire[i].size());t++){
                Wide &labels=u[wire[i][t]],keep=0;
                int a=0,b=0;
                auto &r=relation[t][order[t%6]];
                for(int x=s[t];x;x&=x-1){
                    int h=__builtin_ctz(x);
                    for(int y=s[t+1];y;y&=y-1){
                        int q=__builtin_ctz(y);
                        Wide z=labels&r[h][q];
                        if(z){
                            a|=1<<h; b|=1<<q;
                            keep|=z;
                        }
                    }
                }
                if(!keep) return false;
                changed|=keep!=labels || a!=s[t] || b!=s[t+1];
                labels=keep; s[t]=a; s[t+1]=b;
            }
        }
    }while(changed);
    return true;
}

// Rebuild whole-panel viable paths at every pass. Visit panels backwards,
// project rank support from paths reaching both endpoints.
bool paths(const Order &order,int group,Domains &u){
    u.fill(ALL);
    Domains before;
    do{
        before=u;
        for(int i=8;i>=0;i--) if(group>>i&1){
            int n=wire[i].size();
            int suffix[136]={};
            suffix[n]=1023;
            for(int t=n-1;t>=0;t--){
                const auto &r=relation[t][order[t%6]];
                Wide v=u[wire[i][t]];
                for(int q=0;q<10;q++) if(suffix[t+1]>>q&1)
                    for(int h=0;h<10;h++) if(r[h][q]&v) suffix[t]|=1<<h;
            }
            if(!(suffix[0]&1)) return false;
            int prefix=1;
            for(int t=0;t<n;t++){
                auto &v=u[wire[i][t]];
                Wide accepted=0;
                int next=0;
                for(int q=0;q<10;q++) if(suffix[t+1]>>q&1){
                    Wide match=0;
                    for(int h=0;h<10;h++) if(prefix>>h&1)
                        match|=relation[t][order[t%6]][h][q];
                    if(match&v) next|=1<<q;
                    accepted|=match;
                }
                v&=accepted;
                if(!v) return false;
                prefix=next;
            }
        }
    }while(before!=u);
    return true;
}

int test(const Order &order,int group){
    Domains a,z;
    bool ok=revise(order,group,a);
    assert(paths(order,group,z)==ok);
    if(!ok) return 1;
    assert(a==z);
    return hall(a)?0:2;
}

int main(){
    toy();
    vector<int> banks[3];
    for(auto &bank:banks) for(int i=0;i<83;i++){
        int flag; cin>>flag;
        if(flag) bank.push_back(i);
    }
    int control;
    while(cin>>control){
        wire.assign(9,{});
        for(auto &v:wire){
            int n; cin>>n;
            v.resize(n);
            for(int &x:v) cin>>x;
        }
        for(int b:{0,1}) if(control<0 || control==b) for(auto &bank:banks){
            build(b,bank);
            Order natural={1,4,2,8,5,7};
            if(control<0){
                Order d={1,2,4,5,7,8};
                do{cout<<test(d,511)<<' ';}while(next_permutation(d.begin(),d.end()));
                cout<<'\n';
                for(int group=1;group<=511;group++) cout<<test(natural,group)<<' ';
                cout<<'\n';
            }else cout<<test(natural,511)<<'\n';
        }
    }
}
