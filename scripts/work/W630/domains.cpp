#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using M=unsigned __int128;
const M all=(M(1)<<83)-1;
using Options=set<pair<int,int>>;
using Board=vector<vector<int>>;
int card(M m){
    return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));
}
vector<Options> possibilities(int n,int width){
    int q=n/width,r=n%width;
    vector<Options> a(n),b(n);
    for(int l=0;l<=r;++l) for(int s=0;s<=width-r;++s){
        int start=q*(l+s)+l;
        for(int z=0;z<=1;++z){
            if(z ? l==r : s==width-r) continue;
            int stop=start+q+z;
            for(int t=start;t<stop;++t) a[t].emplace(q+z,stop);
        }
    }
    set<int> ends={n};
    for(int left=width-1;left>=0;--left){
        set<int> next;
        for(int stop:ends) for(int h:{q,q+1}){
            int p=stop-h;
            if(q*left<=p && p<=(q+1)*left){
                next.insert(p);
                for(int t=p;t<stop;++t) b[t].emplace(h,stop);
            }
        }
        ends=next;
    }
    assert(a==b);
    return a;
}
int check(array<M,83> d){
    M u=0;
    for(auto x:d){
        if(!x) return 0;
        u|=x;
    }
    if(u!=all) return 1;
    // Hall's inequality for every subfamily of domains contained in
    // one domain, plus every prefix sorted by cardinality.
    sort(d.begin(),d.end(),[](M a,M b){return card(a)<card(b);});
    M pre=0;
    for(int i=0;i<83;++i){
        pre|=d[i];
        if(card(pre)<i+1) return 2;
        int k=card(d[i]), inside=0;
        if(k==83) continue;
        for(int j=0;j<83;++j) inside+=((d[i]&d[j])==d[j]);
        if(inside>k) return 2;
    }
    return 3;
}
int main(){
    auto start=chrono::steady_clock::now();
    Board rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    M arc[2][83];
    for(int i=0;i<2;++i)for(int z=0;z<83;++z){
        int k=30+15*i;
        M base=(M(1)<<k)-1;
        arc[i][z]=((base<<z)|(base>>(83-z)))&all;
        for(int j=0;j<83;++j) assert(bool(arc[i][z]>>j&1)==((j+83-z)%83<k));
    }
    for(int w=1;w<=135;++w){
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>900) break;
        array<vector<int>,83> cells;
        map<Options,int> ids;
        vector<Options> labels;
        for(auto& row:rows){
            auto opts=possibilities(row.size(),w);
            for(int t=0;t<(int)row.size();++t){
                auto item=ids.emplace(opts[t],ids.size());
                if(item.second) labels.push_back(opts[t]);
                auto index=item.first->second;
                cells[row[t]].push_back(index);
            }
        }
        int stats[2][4]={};
        for(int a=0;a<83;++a)for(int b=0;b<83;++b){
            vector<array<M,2>> allow(labels.size());
            for(int j=0;j<(int)labels.size();++j){
                for(auto [h,t]:labels[j]){
                    int z=(a*h+b*t)%83;
                    allow[j][0]|=arc[0][z];
                    allow[j][1]|=arc[1][z];
                }
            }
            for(int m=0;m<2;++m){
                array<M,83> d;
                d.fill(all);
                for(int g=0;g<83;++g){
                    for(int i:cells[g]) d[g]&=allow[i][m];
                    if(!d[g]) break;
                }
                stats[m][check(d)]++;
            }
            // Positive packet using index order, arbitrary affine wire
            // numbering. Its rank witnesses every individual domain.
            if(a==(w*17+b*23)%83){
                for(int m=0;m<2;++m){
                    array<M,83> d;
                    d.fill(all);
                    for(auto& row:rows){
                        int n=row.size(),p=0;
                        auto opts=possibilities(n,w);
                        for(int col=0;col<w;++col){
                            int h=n/w+(col<n%w),stop=p+h;
                            for(;p<stop;++p){
                                int rank=((p% (30+15*m))+a*h+b*stop)%83;
                                int g=(rank*17+2)%83;
                                d[g]&=allow[ids.at(opts[p])][m];
                                assert((d[g]>>rank)&1);
                            }
                        }
                    }
                    assert(check(d)==3);
                }
            }
        }
        cout<<w;
        for(auto& s:stats) for(int x:s) cout<<" "<<x;
        cout<<endl;
    }
    return 0;
}
