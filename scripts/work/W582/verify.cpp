// Independent computation of per-length maxima. Start at every character,
// extending to all lengths at once. No running deletion or price search.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
int main(){
    ios::sync_with_stdio(false);
    int m,n;
    cin>>m;
    vector<int> lengths(m);
    for(auto& d:lengths) cin>>d;
    int w[900],seen[900]={},epoch=0;
    for(int& v:w){cin>>v; assert(v>=0&&v<=10000);}
    vector<int> peak(m),types(m);
    cin>>n;
    for(int b=0;b<n;b++){
        int size;cin>>size;
        vector<int> x(size);
        for(int& v:x) cin>>v;
        for(int i=0;i+2*lengths.front()<=size;i++){
            int t=0,sum=0,num=0;
            ++epoch;
            for(int j=i;j+1<size && t<m;j+=2){
                int a=x[j],c=x[j+1];
                if(a<0||c<0) break;
                int id=30*a+c;
                if(seen[id]!=epoch){
                    seen[id]=epoch;
                    sum+=10000-w[id];
                    ++num;
                }
                if(j+2-i==2*lengths[t]){
                    peak[t]=max(peak[t],sum);
                    types[t]=max(types[t],num);
                    ++t;
                }
            }
        }
    }
    for(int v:peak) cout<<v<<' ';
    for(int v:types) cout<<v<<' ';
}
