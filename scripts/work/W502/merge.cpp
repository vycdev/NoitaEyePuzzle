#include <tuple>
// One line per packet. Rank bytes 0..82, 253 = hole, 254 = panel boundary.
// Input is binary, framed with 255. Output is S U D and a trace for each merge.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int K=100;
using Panel=array<vector<int>,9>;
using Hist=array<int,9>;

struct Count {
    int sum=0, mask=0, last=-2;
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string line, word[K];
    for(int i=0;i<83;i++) word[i]=string(1,char(i));
    static Count table[K*K];
    while(getline(cin,line,char(255))){
        Panel p;
        int b=0;
        for(unsigned char c:line){
            if(c==254){++b; continue;}
            assert(b<9 && (c<83 || c==253));
            p[b].push_back(c);
        }
        assert(b==8);
        const Panel initial=p;
        array<int,K> left{},right{};
        array<Hist,K> trace{};
        vector<int> used;
        int id=83, S=0,U=0,D=0;
        for(;id<99;++id){
            int pos=0;
            for(int j=0;j<6;++j){
                int prev=253;
                for(int v:p[j]){
                    ++pos;
                    if(prev!=253 && v!=253){
                        int idx=K*prev+v;
                        Count& c=table[idx];
                        if(!c.sum) used.push_back(idx);
                        if(c.last!=pos-1){
                            c.sum++; c.mask|=1<<j; c.last=pos;
                        }
                    }
                    prev=v;
                }
                ++pos;
            }
            int pick=-1, best=0;
            auto key=[&](int a){
                return make_tuple(word[a/K]+word[a%K],word[a/K],word[a%K],a);
            };
            for(int a:used){
                Count c=table[a];
                table[a]=Count();
                if((c.mask&(c.mask-1)) && (c.sum>best || (c.sum==best && key(a)<key(pick)))){
                    best=c.sum; pick=a;
                }
            }
            used.clear();
            if(pick<0) break;
            int x=left[id]=pick/K,y=right[id]=pick%K;
            word[id]=word[x]+word[y];
            int train=0,support=0,test=0;
            for(int j=0;j<9;j++){
                auto& v=p[j];
                int& n=trace[id][j];
                // Independently count disjoint intervals ending in the target pair.
                int bound=0;
                for(int k=1;k<(int)v.size();++k)
                    if(k-1>=bound && v[k-1]==x && v[k]==y){
                        ++n; bound=k+1;
                    }
                int w=0;
                for(int k=0;k<(int)v.size();++k){
                    if(v[k]==x && k+1<(int)v.size() && v[k+1]==y){
                        v[w++]=id; ++k;
                    }else v[w++]=v[k];
                }
                assert(w+n==(int)v.size()); v.resize(w);
                if(j<6){ train+=n; support+=(n>0); }
                else{ S+=n; test+=(n>0); }
            }
            assert(train==best && support>=2);
            U+=test>0; D+=test>=2;
        }
        int delta=0;
        for(int j=0;j<9;++j){
            if(j>=6) delta+=initial[j].size()-p[j].size();
            for(int i=id-1;i>=83;--i){
                if(!trace[i][j]) continue;
                vector<int> v;
                for(int t:p[j]){
                    if(t==i){v.push_back(left[i]);v.push_back(right[i]);}
                    else v.push_back(t);
                }
                assert(v.size()==p[j].size()+trace[i][j]);
                p[j].swap(v);
            }
            assert(initial[j]==p[j]);
        }
        assert(delta==S);
        cout<<S<<' '<<U<<' '<<D;
        for(int i=83;i<id;++i){
            cout<<' '<<left[i]<<' '<<right[i];
            for(int n:trace[i]) cout<<' '<<n;
        }
        cout<<'\n';
    }
}
