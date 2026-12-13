#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <set>
using namespace std;
using C=array<int,9>;

bool gap(C z,int w){
    sort(z.begin(),z.end());
    int largest=z[0]+83-z.back();
    for(int i=1;i<9;i++)largest=max(largest,z[i]-z[i-1]);
    return largest>=84-w;
}
bool fit(const C& z,int w){
    for(auto start:z){
        bool possible=true;
        for(auto v:z)if((v-start+83)%83>=w){possible=false;break;}
        if(possible)return true;
    }
    return false;
}
int main(){
    int n,a,w;
    while(cin>>n>>a>>w){
        set<C> parents{{}};
        int checks=0;
        cout<<a<<" "<<w;
        bool capped=false;
        for(int i=0;i<n;i++){
            C b;
            for(auto& x:b)cin>>x;
            if(capped)continue;
            C y{};
            for(int j=0;j<9;j++)y[j]=(83+b[j]-b[0])*a%83;
            set<C> good;
            for(auto& p:parents){
                if(++checks>200000000){capped=true;break;}
                C x;
                for(int j=0;j<9;j++)x[j]=(y[j]+83-p[j])%83;
                bool ok=gap(x,w);
                assert(ok==fit(x,w));
                if(ok)good.insert(x);
            }
            if(capped){cout<<" -1";continue;}
            cout<<" "<<good.size();
            if(good.empty()){capped=true;continue;}
            parents.insert(good.begin(),good.end());
            parents.insert(y);
            if(parents.size()>150000){capped=true;cout<<" -1";}
        }
        cout<<endl;
    }
}
