// Anonymous simultaneous decisions. Never retain a permutation or parent pointers.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;

using Bits=bitset<136>;
using Nine=array<Bits,9>;
int m,full,k,dir;
vector<pair<int,int>> keys;
vector<int> w[9],rotation;
bool valid[83];
int options[15];
Nine precise[15][15][15][16];
Nine allow[15][15][16]; // ordered stage, physical column, previous tall count
vector<Nine> extendable;
int rems[9];
uint64_t nodes;
constexpr uint64_t CAP=500000000;

void prepare(){
    for(int p=0;p<9;++p){
        int n=w[p].size(),q=n/m,r=n%m;
        rems[p]=(1<<r)-1;
        for(int i=0;i<m;++i){
            for(int choices=options[i];choices;choices&=choices-1){
                int f=__builtin_ctz(choices),value=rotation[f],len=keys[f].second;
                for(int j=0;j<m;++j)for(int y=0;y<=r;++y){
                    int h=q+(j<r);
                    int start=(dir==1?i*q+y:n-i*q-y-h);
                    auto& b=precise[i][f][j][y][p];
                    b.reset();
                    if(start<0 || start+h>n)continue;
                    if(dir==1){
                        for(int s=0;s+k<=n;++s)b.set(s);
                        for(int u=0;u<h;++u){
                            int a=(w[p][start+u]-len+83)%83;
                            if(!valid[a]){
                                int pos=m*((u+value)%h)+j;
                                for(int s=max(0,pos-k+1);s<=pos;++s)b.reset(s);
                            }
                        }
                    }else{
                        // Match each required plaintext cell backwards by row.
                        for(int s=0;s+k<=n;++s){
                            bool good=true;
                            for(int cell=s+(j+m-s%m)%m;cell<s+k;cell+=m){
                                int u=(cell/m+h-value%h)%h;
                                int x=w[p][start+u];
                                if(!valid[(x+83-len)%83]){good=false;break;}
                            }
                            if(good)b.set(s);
                        }
                    }
                    allow[i][j][y][p]|=b;
                }
            }
        }
    }
}

int id(int mask,int limit){return mask*(m+1)+limit;}
int nextlim(int i,int j){
    if(i+1==m || keys[i].first!=keys[i+1].first)return 0;
    return (dir==1?j+1:m-j);
}

// Relaxed starts (may reuse a tied rotation in the suffix only) on each panel independently for each remaining suffix.
void build(){
    extendable.assign((full+1)*(m+1),Nine{});
    for(auto& x:extendable[id(full,0)])x.set();
    for(int mask=full-1;mask>=0;--mask){
        int i=__builtin_popcount(mask);
        bool in_tie=i && keys[i-1].first==keys[i].first;
        Nine acc{};
        for(int a=m-1;a>=0;--a){
            int j=dir==1?a:m-1-a;
            if(!(mask>>j&1)){
                auto &tail=extendable[id(mask|(1<<j),nextlim(i,j))];
                for(int p=0;p<9;++p)
                    acc[p]|=tail[p]&allow[i][j][__builtin_popcount(mask&rems[p])][p];
            }
            if(in_tie || !a)extendable[id(mask,a)]=acc;
        }
    }
}

int visit(int mask,int limit,const Nine& starts,int used=0){
    if(++nodes>CAP)return -1;
    if(mask==full)return 1;
    int i=__builtin_popcount(mask);
    for(int a=limit;a<m;++a){
        int j=dir==1?a:m-1-a;
        if(mask>>j&1)continue;
        int nxt=mask|(1<<j),b=nextlim(i,j);
        for(int choices=options[i]&~used;choices;choices&=choices-1){
            int f=__builtin_ctz(choices);
            if(f && ((options[i]&~used)&(1<<(f-1))) && rotation[f-1]==rotation[f])continue;
            Nine still{};
            int count=0;
            auto& tail=extendable[id(nxt,b)];
            for(int p=0;p<9;++p)if(starts[p].any()){
                still[p]=starts[p]&tail[p]&precise[i][f][j][__builtin_popcount(mask&rems[p])][p];
                count+=still[p].any();
            }
            if(count>=3){
                int rc=visit(nxt,b,still,used|(1<<f));
                if(rc)return rc;
            }
        }
    }
    return 0;
}
int main(){
    while(cin>>m>>k>>dir){
        full=(1<<m)-1;
        string alphabet;
        cin>>alphabet;
        for(int i=0;i<83;++i)valid[i]=alphabet[i]=='1';
        keys.resize(m);rotation.resize(m);
        // Caller gives sorted entries including individual rotation values.
        for(int i=0;i<m;++i)cin>>keys[i].first>>keys[i].second>>rotation[i];
        if(dir<0){reverse(keys.begin(),keys.end());reverse(rotation.begin(),rotation.end());}
        for(int i=0;i<m;++i){
            options[i]=0;
            for(int j=0;j<m;++j)if(keys[i].first==keys[j].first)options[i]|=1<<j;
            for(auto& col:allow[i])for(auto& x:col)x=Nine{};
        }
        for(auto& row:w){
            int n;cin>>n;
            row.resize(n);
            for(auto& x:row)cin>>x;
        }
        prepare();
        build();
        nodes=0;
        auto& root=extendable[0];
        int rc=visit(0,0,root);
        cout<<rc<<" "<<nodes;
        for(auto& x:root)cout<<" "<<x.count();
        cout<<endl;
    }
}
