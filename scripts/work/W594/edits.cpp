// Decode every one-symbol edit on development wires, physically and by relative address.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Deck=array<unsigned char,82>;
struct Totals {
    long long cases=0,immediate=0,later=0,end=0,post=0,errors=0,any=0,alpha=0,near=0,control=0;
};
Totals stats[4][2][2][2][2];
int rankof(int a,int b,int t){return (b-(b>a)+82*30-17*t)%82;}
int emit(int v,int prev,int t){int s=(v+17*t)%82;return s+(s>=prev);}
int main(){
    clock_t start=clock();
    int c,a,b;
    Deck id;
    iota(id.begin(),id.end(),0);
    while(cin>>c>>a>>b){
        Deck f;
        for(int i=0;i<82;i++) f[i]=(a*i+b)%82;
        vector<int> x[9],w[9];
        int counts[83]={};
        for(int r=0;r<9;r++){
            int n;cin>>n;
            x[r].resize(n);w[r].resize(n);
            for(auto &v:x[r]) cin>>v;
            for(auto &v:w[r]) {cin>>v;++counts[v];}
        }
        assert(*min_element(counts,counts+83)>0);
        for(int r=0;r<9;r++){
            int n=x[r].size();
            Deck deck[137],inv[137];
            deck[1]=inv[1]=id;
            int z[137];
            for(int t=1;t<n;t++){
                int u=x[r][t];
                z[t]=deck[t][u];
                assert(z[t]==rankof(w[r][t-1],w[r][t],t));
                Deck d=deck[t];
                swap(d[u],d[f[u]]);
                deck[t+1]=d;
                for(int j=0;j<82;j++) inv[t+1][d[j]]=j;
            }
            for(int s=1;s<n;s++) for(int v=0;v<=82;v++){
                if(v==w[r][s-1] || v==w[r][s] || (s+1<n && v==w[r][s+1])) continue;
                int first=rankof(w[r][s-1],v,s);
                assert(first!=z[s]);
                bool changed=s+1<n && rankof(v,w[r][s+1],s+1)!=z[s+1];
                for(int arm:{0,1}){
                    int last=s+(arm && changed);
                    // Arm 0 keeps all later ranks. Its physical wire rejoins once predecessors agree.
                    bool full=counts[w[r][s]]>1;
                    if(!arm && changed){
                        int freq[83];copy(counts,counts+83,freq);
                        --freq[w[r][s]];++freq[v];
                        int prev=v;
                        for(int t=s+1;t<n && prev!=w[r][t-1];t++){
                            prev=emit(z[t],prev,t);
                            --freq[w[r][t]];++freq[prev];
                        }
                        full=*min_element(freq,freq+83)>0;
                    }
                    Totals &out=stats[c][a!=2][arm][full][changed];
                    ++out.cases;
                    Deck d=deck[s],h=inv[s],p=id,back=id;
                    int errors=0,post=0,meet=0;
                    bool letters=true;
                    for(int t=s;t<n;t++){
                        int l=t==s?first:(t<=last?rankof(v,w[r][t],t):z[t]);
                        int u=x[r][t],q=h[l],j=f[q];
                        int alt=inv[t][l];
                        assert(q==p[alt]);
                        if(q!=u){
                            ++errors;
                            post+=t>last;
                        }
                        letters&=q<29;
                        swap(h[l],h[d[j]]);
                        swap(d[q],d[j]);
                        // Compose on the right with true and on left with rival.
                        swap(back[p[u]],back[p[f[u]]]);
                        swap(p[u],p[f[u]]);
                        swap(p[back[q]],p[back[j]]);
                        swap(back[q],back[j]);
                        bool same=p==id;
                        assert(same==(d==deck[t+1]));
                        if(t>=last && same){
                            meet=t;
                            break;
                        }
                    }
                    assert(!meet || meet==last || a==2);
                    out.immediate+=meet==last;
                    out.later+=meet>last;
                    out.end+=!meet;
                    out.post+=n-last-1;
                    out.errors+=post;
                    out.any+=post>0;
                    out.alpha+=letters;
                    out.near+=errors<=20;
                    out.control+=1+(arm && changed);
                }
            }
        }
    }
    for(int i=0;i<4;i++) for(int j:{0,1}) for(int arm:{0,1}) for(int full:{0,1}) for(int ch:{0,1}){
        auto t=stats[i][j][arm][full][ch];
        cout<<i<<" "<<j<<" "<<arm<<" "<<full<<" "<<ch<<" "<<t.cases<<" "<<t.immediate<<" "
            <<t.later<<" "<<t.end<<" "<<t.post<<" "<<t.errors<<" "<<t.any<<" "<<t.alpha
            <<" "<<t.near<<" "<<t.control<<"\n";
    }
    cerr<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
