#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;

struct Body{
    vector<int> data,sites,initial;
    void read(){
        int n,k;
        cin>>n;
        data.resize(n);
        for(int& v:data)cin>>v;
        cin>>k;
        sites.resize(k);
        for(int& s:sites){cin>>s;initial.push_back(data[s]);}
    }
    void perm(mt19937_64& r){
        auto v=initial;
        for(int t=0;t<100000;++t){
            for(int i=int(v.size())-1;i>0;--i){
                int j=uniform_int_distribution<int>(0,i)(r);
                swap(v[j],v[i]);
            }
            bool valid=true;
            for(size_t i=0;i<sites.size();++i){
                int pos=sites[i];
                data[pos]=v[i];
                if(data[pos-1]==v[i]){valid=false;break;}
                if((i+1==sites.size()||sites[i+1]!=pos+1)&&pos+1<int(data.size())&&data[pos+1]==v[i]){
                    valid=false;break;
                }
            }
            if(valid)return;
        }
        throw runtime_error("proposal cap");
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    array<Body,9> bodies;
    for(auto& b:bodies)b.read();
    int start,n;
    cin>>start>>n;
    cin.get();
    vector<array<uint32_t,8>> seeds(n);
    if(!cin.read(reinterpret_cast<char*>(seeds.data()),n*32))return 1;
    array<int,430> x,y;
    for(int q=0;q<n;q++){
        auto& s=seeds[q];
        seed_seq seed(s.begin(),s.end());
        mt19937_64 r(seed);
        array<bitset<83>,83> in{},out{};
        int k=0;
        for(auto& b:bodies){
            b.perm(r);
            for(size_t t=1;t<b.sites.size();t++){
                int i=b.sites[t-1],j=b.sites[t];
                if(i+1!=j)continue;
                int a=b.data[i],c=b.data[j];
                if(a==c)throw runtime_error("double");
                if(!in[c][a]){
                    in[c].set(a);out[a].set(c);
                    x[k]=a;y[k]=c;++k;
                }
            }
        }
        int trace=0;
        for(int t=0;t<k;++t)trace+=(in[x[t]]&out[y[t]]).count();
        if(trace%3)throw runtime_error("trace");
        if(trace==132){
            cout<<start+q;
            for(const auto& b:bodies)for(int a:b.data)cout<<' '<<a;
            cout<<'\n';
        }
    }
}
