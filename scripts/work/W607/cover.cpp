#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <string>
using namespace std;
using Mask=unsigned __int128;
Mask bit(int i){return Mask(1)<<i;}
int pop(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
struct Window{Mask mask;int j,p;};
using Counts=array<int,83>;
int main(){
    vector<vector<int>> runs(50);
    for(auto &s:runs){
        int l;cin>>l;s.resize(l);for(int &x:s)cin>>x;
    }
    array<int,9> lengths;for(auto &n:lengths)cin>>n;
    for(int rule=0;rule<6;rule++){
        array<vector<Window>,9> all;
        array<vector<int>,9> rare;
        int code[23][4];
        int rank=0;
        for(int i=0;i<80;i++){
            int x=(rule<3?i/4:i%20),v=(rule<3?i%4:i/20);
            code[x][v]=rank++;
        }
        for(int i=20;i<23;i++)for(int j=0;j<4;j++)code[i][j]=60+i;
        Mask possible=bit(66);
        for(int j=0;j<9;j++){
            int n=lengths[j];
            Counts raw{},ok{};
            int trials=0;
            for(int k=0;k<50;k++){
                const auto &s=runs[k];
                for(int p=0;p+n<=int(s.size());p++){
                    trials++;
                    int v=0,prev=66,count[20]={};
                    int sum=0,freq[20]={},last=66;
                    bool allowed=true,other=true,focus=false;
                    Mask mask=0;
                    for(int i=p;i<p+n;i++){
                        int x=s[i];
                        int w=x>=20?60+x:(rule<3?4*x+v:x+20*v);
                        if(rule%3==2&&x<20){
                            int h=(count[x]++)%4;
                            w=rule<3?4*x+h:x+20*h;
                        }
                        if(x<20)v=(v+1+(rule%3?prev:x))%4;
                        allowed&=w!=prev;
                        prev=w;
                        // Independent unbounded prefix sums; previous wire
                        // remains in the sequence even when punctuation.
                        int z;
                        if(x>=20)z=code[x][0];
                        else {
                            z=code[x][(rule%3==2?freq[x]++:sum)%4];
                            sum+=1+(rule%3==0?x:last);
                        }
                        assert(z==w);
                        other&=last!=z;
                        last=z;
                        mask|=bit(w);
                        focus|=x==2||x==19;
                        raw[w]++;
                    }
                    assert(allowed==other);
                    if(!allowed)continue;
                    if(focus)rare[j].push_back(all[j].size());
                    all[j].push_back({mask,k+1,p});
                    possible|=mask;
                    for(int r=0;r<83;r++)if(mask&bit(r))ok[r]++;
                }
            }
            assert(!all[j].empty());
            cout<<trials<<" "<<all[j].size()<<" "<<rare[j].size();
            for(int w:raw)cout<<" "<<w;
            for(int w:ok)cout<<" "<<w;
            cout<<endl;
        }
        for(int k=0;k<24;k++){
            unsigned long long seed;cin>>seed;mt19937_64 g(seed);
            int best=0,steps=0;
            array<Window,9> selection{};
            for(int h=0;h<512;h++){
                steps++;
                Mask seen=bit(66);
                array<int,9> order; iota(order.begin(),order.end(),0);
                shuffle(order.begin(),order.end(),g);
                array<Window,9> record;
                for(int j:order){
                    int top=-1,num=0;
                    for(int t=0;t<128;t++){
                        int id=t<64&&!rare[j].empty()?rare[j][g()%rare[j].size()]:g()%all[j].size();
                        Window z=all[j][id];
                        int v=pop(z.mask&~seen);
                        if(v>top){top=v;num=0;}
                        if(v==top&&g()%(++num)==0)record[j]=z;
                    }
                    seen|=record[j].mask;
                }
                if(pop(seen)>best){selection=record;best=pop(seen);}
                if(seen==possible)break;
            }
            cout<<steps<<" "<<best;
            for(auto w:selection)cout<<" "<<w.j<<" "<<w.p;
            cout<<endl;
        }
    }
}
