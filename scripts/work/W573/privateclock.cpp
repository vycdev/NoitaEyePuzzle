#define CHECK_PARITY
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <iostream>
#include <vector>
#include <map>
using namespace std;
using M=uint64_t;
M bit(int i){return M(1)<<i;}
#include "parity.h"
struct Walk {int code;vector<array<int,5>> obs;};
struct Bank{array<vector<Walk>,9> options;};
map<M,Bank> banks;
int rev,order[]={4,5,7,2,6,8,1,0,3};
int mode;
long long counts[9];
Parity conditions;
int choices[9];
bool searchbank(Bank &b,int i){
    if(i==9)return true;
    int p=order[i];
    for(auto &walk:b.options[p]){
        counts[i]++;
        choices[p]=walk.code;
        auto n=conditions.edges.size();
        for(auto obs:walk.obs)conditions.edges.push_back({obs[0],obs[2+mode],obs[1]});
        if(conditions.solve(0,0,rev)&&searchbank(b,i+1))return true;
        conditions.edges.resize(n);
    }
    return false;
}
int main(int argc,char**argv){
    rev=atoi(argv[1]);
    if(rev){swap(order[0],order[1]);swap(order[2],order[3]);}
    M b;
    while(cin>>b && b)banks[b];
    for(int p=0;p<9;p++){
        int n;cin>>n;vector<int> row(n);
        for(int &g:row)cin>>g;
        int last[256];fill(last,last+256,-1);
        vector<vector<int>> mids(n);
        vector<int> prev;
        for(int t=0;t<n;t++){
            int a=last[row[t]];
            prev.push_back(a);
            for(int j:last)if(j>a)mids[t].push_back(j);
            last[row[t]]=t;
        }
        // Every private root can be named 0 independently.
        for(int code=0;code<46656;code++){
            int table[6],q=code,s=0,end[192];
            for(int &x:table){x=q%6;q/=6;}
            vector<int> piles[2];
            vector<M> gaps;
            M mask=0;
            Walk w{code,{}};
            for(int t=0;t<n;t++){
                int a=prev[t],g=row[t],u=table[2*s+(a>=0)],f=0,r=0,k=0;
                if(!rev){
                    for(int j:mids[t])r+=end[j];
                    f=int(mids[t].size())-r;
                    if(a>=0)k=end[a]?82-r:f;
                }else{
                    if(a>=0){
                        auto &pile=piles[end[a]];
                        auto it=find(pile.begin(),pile.end(),g);
                        int idx=it-pile.begin();
                        k=end[a]?82-idx:idx;
                        pile.erase(it);
                    }else{f=piles[0].size();r=piles[1].size();}
                    piles[u/3].insert(piles[u/3].begin(),g);
                }
                if(a>=0){
                    mask|=bit(min(k,82-k));
                    if(k!=41)w.obs.push_back({min(k,82-k),k>41,t,g,p*3+s});
                }else gaps.push_back(bit(1+min({41,82-f,82-r}))-bit(min(f,r)));
                end[t]=u/3;s=u%3;
            }
            for(auto &[bank,entry]:banks)if((mask&bank)==mask){
                if(all_of(gaps.begin(),gaps.end(),[bankMask=bank](M g){return (bankMask&g)!=0;}))
                    entry.options[p].push_back(w);
            }
        }
    }
    for(auto &[bank,entry]:banks){
        cout<<"B "<<bank;
        for(auto &v:entry.options){assert(!v.empty());cout<<" "<<v.size();}
        cout<<endl;
        for(mode=0;mode<3;mode++){
            fill(counts,counts+9,0);
            conditions.edges.clear();
            bool can=searchbank(entry,0);
            cout<<"T "<<can;
            for(auto x:counts)cout<<" "<<x;
            if(can)for(int c:choices)cout<<" "<<c;
            cout<<endl;
        }
    }
}
