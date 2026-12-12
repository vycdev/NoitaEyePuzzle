// For each span start and flag convention compute how long any two-state table can survive.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
using M=__uint128_t;
M bit(int i){return M(1)<<i;}
int pc(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
int cover(M points,const vector<pair<int,int>>& intervals){
    for(auto [h,l]:intervals)if(!(points&(bit(h+1)-bit(l))))points|=bit(h);
    return pc(points);
}
int main(int argc,char**argv){
    assert(argc==2);
    int rev=atoi(argv[1]);
    int n;
    while(cin>>n){
        vector<int> row(n);
        for(int &g:row)cin>>g;
        for(int reset=0;reset<=1;++reset)for(int start=0;start<n;++start){
            int best[4]={},witness[4]={};
            for(int code=0;code<256;++code){
                int table[4];for(int j=0;j<4;++j)table[j]=code>>(2*(3-j))&3;
                // An arbitrary root can be called 0. Check both roots in replay.
                for(int seed=0;seed<=rev;++seed){
                    int state=seed,alive[4]={1,1,1,1};
                    M points=0;
                    vector<int> pile[2],ends(n),last(256,-1);
                    vector<pair<int,int>> gaps;
                    if(!reset)for(int j=0;j<start;++j)last[row[j]]=j;
                    for(int t=start;t<n;++t){
                        int g=row[t],a=last[g];
                        int v=table[2*state+(a>=0)],side=v>>1;
                        state=v&1;
                        int l=0,h=82;
                        if(!rev){
                            if(a>=start){
                                vector<int> &p=pile[ends[a]];
                                auto pos=find(p.begin(),p.end(),g);
                                assert(pos!=p.end());
                                int d=pos-p.begin();
                                points|=bit(ends[a]?82-d:d);
                                p.erase(pos);
                            }else{
                                l=pile[0].size();h-=pile[1].size();
                            }
                            pile[side].insert(pile[side].begin(),g);
                        }else{
                            // Count prior emitted cards by their last side. Reflect the full axis.
                            int f=0,b=0;
                            for(int j=max(start,a+1);j<t;++j)
                                if(last[row[j]]==j)(ends[j]?b:f)++;
                            if(a>=start)points|=bit(ends[a]?b:82-f);
                            else {l=b;h=82-f;}
                        }
                        if(a<start){
                            auto gap=make_pair(h,l);
                            gaps.insert(lower_bound(gaps.begin(),gaps.end(),gap),gap);
                        }
                        last[g]=t;ends[t]=side;
                        int r=pc(points);
                        if(r>30)break;
                        int c=cover(points,gaps);
                        for(int q=0;q<4;++q){
                            if((q%2?c:r)>(q<2?27:30))alive[q]=0;
                            if(alive[q]&&t-start+1>best[q]){best[q]=t-start+1;witness[q]=code;}
                        }
                    }
                }
            }
            cout<<reset<<" "<<start;
            for(int q=0;q<4;++q)cout<<" "<<best[q]<<" "<<witness[q];
            cout<<"\n";
        }
    }
}
