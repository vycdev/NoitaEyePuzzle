#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Row=array<int,9>;
using Matrix=vector<Row>;
using V=vector<int>;
using Clock=chrono::steady_clock;
using Key=unsigned long long;
bool allowed[83];
Key pack(const Row &x){
    Key v=0;
    for(int i=8;i>=0;i--)v=v*128+x[i];
    return v;
}
V charges(const Matrix& data){
    V weights;
    set<Row> past;
    for(int s=0;s<83;s++){Row v;v.fill(s);past.insert(v);}
    for(auto &c:data){
        vector<Row> live;
        for(auto &p:past){
            Row q;
            bool fit=true;
            for(int j=0;j<9;j++){
                q[j]=(c[j]-p[j]+83)%83;
                fit&=allowed[q[j]];
            }
            if(fit)live.push_back(q);
        }
        weights.push_back(live.empty());
        past.insert(c);past.insert(live.begin(),live.end());
    }
    return weights;
}
V knapsack(const V& best){
    V v(best.size());
    assert(best[0]==0);
    for(int i=1;i<int(v.size());i++)for(int j=1;j<=i;j++)v[i]=max(v[i],v[i-j]+best[j]);
    return v;
}
// Retain all distinct possible outgoing vectors, maximizing unsupported
// count per (vector, cost) over every strictly earlier endpoint.
V scan(const Matrix& data,const V& weight,int B,Clock::time_point begin){
    using Dict=unordered_map<Key,unsigned char>;
    vector<Dict> states(B+1);
    for(int i=0;i<83;i++){Row v;v.fill(i);states[0][pack(v)]=0;}
    size_t size=83;
    V high(B+1);
    for(int t=0;t<int(data.size());t++){
        auto &c=data[t];
        vector<Dict> next(B+1);
        for(int cost=0;cost<=B;cost++){
            for(auto &item:states[cost]){
                int price=cost;
                Key x=item.first,y=0;
                for(int j=0;j<9;j++,x>>=7){
                    int rank=c[j]-int(x&127);
                    if(rank<0)rank+=83;
                    price+=!allowed[rank];
                    if(price>B)break;
                    y|=Key(rank)<<(j*7);
                }
                if(price<=B){
                    auto &s=next[price][y];
                    int val=int(item.second)+weight[t];
                    if(s<val)s=val;
                    high[price]=max(high[price],val);
                }
            }
        }
        // An earlier C can be reused as a fresh start in the relaxation.
        for(int cost=0;cost<=B;cost++)for(auto [y,v]:next[cost]){
            auto it=states[cost].insert({y,v});
            if(it.second)size++;
            else if(it.first->second<v)it.first->second=v;
        }
        size+=states[0].insert({pack(c),0}).second;
        if(size>4000000 || Clock::now()-begin>chrono::seconds(720)){
            cerr<<"incomplete "<<B<<" after "<<t+1<<" clocks "<<size<<" states\n";return {};
        }
    }
    cerr<<"complete "<<B<<" states "<<size<<endl;
    return high;
}
struct Brute{
    Matrix data;
    V w,best;
    Clock::time_point start;
    long long nodes=0;
    void visit(int t,const Row& prior,int cost,int coverage){
        if((++nodes%1000000)==0 && Clock::now()-start>chrono::seconds(720))throw 1;
        best[cost]=max(best[cost],coverage);
        for(int j=t;j<int(data.size());j++){
            Row now;
            int k=cost;
            for(int i=8;i>=0;i--){
                now[i]=(data[j][i]+83-prior[i])%83;
                k+=!allowed[now[i]];
                if(k>=int(best.size()))break;
            }
            if(k<int(best.size()))visit(j+1,now,k,coverage+w[j]);
        }
    }
    void check(const V& ref){
        best.assign(ref.size(),0);
        for(int i=0;i<83;i++){Row seed;seed.fill(i);visit(0,seed,0,0);}
        for(int j=0;j<int(data.size());j++)visit(j+1,data[j],0,0);
        assert(best==ref);
        cerr<<"checked "<<nodes<<" raw path nodes\n";
    }
};
int main(){
    auto start=Clock::now();
    for(int x=0;x<83;x++)allowed[x]=x<32 || (x>=36 && x<=38) || (x>=41 && x<=43) || x==55 || x==56 || x==60;
    string tag,d,f;
    int r,h;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix data(97);
        for(int j=0;j<r;j++){
            int n;cin>>n;
            for(int t=0,x;t<n;t++){cin>>x;if(t<97)data[t][j]=x;}
        }
        if(tag!="012345678")continue;
        V w=charges(data);
        assert(count(w.begin(),w.end(),1)==51);
        Matrix tiny(data.begin(),data.begin()+10);
        Brute{tiny,charges(tiny),{},start}.check(scan(tiny,charges(tiny),16,start));
        V ref;
        for(int b=1;b<=16;b++){
            auto high=scan(data,w,b,start);
            if(high.empty())break;
            assert(equal(ref.begin(),ref.end(),high.begin()));
            ref=high;
            cout<<b;
            for(int v:ref)cout<<" "<<v;
            cout<<" pack "<<knapsack(ref).back()<<endl;
        }
        Brute{data,w,{},start}.check(ref);
        cerr<<chrono::duration<double>(Clock::now()-start).count()<<endl;
        break;
    }
}
