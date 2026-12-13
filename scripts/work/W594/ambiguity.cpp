#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using P=array<int,82>;
int main(){
    clock_t start=clock();
    int i,j,n;
    unsigned long long seed;
    P f[64];
    int k=0;
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        for(int x=0;x<82;x++) f[k][x]=(a*x+b)%82;
        ++k;
    }
    while(cin>>i>>j>>n>>seed){
        mt19937_64 rng(seed);
        int hit=0;
        vector<int> out;
        for(int t=1;t<=32;t++){
            bool support[83]={};
            int diff=0;
            out.clear();
            bool failed=false;
            for(int len:{98,102,117,101,136,123,118,119,113}){
                P p,deck;
                iota(p.begin(),p.end(),0);
                deck=p;
                int prev=66;
                support[66]=true;
                for(int pos=1;pos<len;pos++){
                    int best=-1,score=-100;
                    for(int x=0;x<n;x++) if(p[x]<n){
                        int k=find(p.begin(),p.end(),f[j][p[x]])-p.begin();
                        swap(p[x],p[k]);
                        swap(p[x],p[f[i][x]]);
                        int alive=count_if(p.begin(),p.begin()+n,[&](int y){return y<n;});
                        swap(p[x],p[f[i][x]]);
                        swap(p[x],p[k]);
                        if(!alive) continue;
                        int s=4*alive+3*(p[x]!=x)+int(rng()%(5+t%8));
                        if(s>score){best=x;score=s;}
                    }
                    if(best<0){failed=true;break;}
                    int x=best;
                    diff+=p[x]!=x;
                    int k=find(p.begin(),p.end(),f[j][p[x]])-p.begin();
                    swap(p[x],p[k]);
                    swap(p[x],p[f[i][x]]);
                    int r=(deck[x]+17*pos)%82;
                    prev=r+(r>=prev);
                    support[prev]=true;
                    swap(deck[x],deck[f[i][x]]);
                    out.push_back(x);
                }
                if(failed) break;
            }
            if(!failed && diff>20 && count(support,support+83,true)==83){
                hit=t;
                break;
            }
        }
        cout<<i<<" "<<j<<" "<<n<<" "<<hit;
        if(hit) for(int x:out) cout<<" "<<x;
        cout<<"\n";
    }
    cerr<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
