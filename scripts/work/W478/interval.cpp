// Each input triple contributes to one bucket per schedule. Only loss minima leave the program.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <chrono>
using namespace std;
using Row = array<int,3>;
using Loss = array<int,2>;
using Scores = array<Loss,7>;
constexpr int P=83;
struct Triple { int panel,t; Row c; };
vector<Triple> data3;
vector<vector<int>> buckets[7];
int widths[2]={30,45};
constexpr int F[3][3]={{1,0,82},{82,1,1},{0,82,1}};
constexpr int R[3][3]={{0,1,82},{82,1,0},{1,82,1}};
constexpr int I[3][3]={{1,0,0},{0,1,0},{0,0,1}};
int bucket(int k,int panel,int t){
    if(k==6) return t;
    int p=5+k%3;
    return (k<3 ? 0 : panel*p)+t%p;
}

Loss histogram(const vector<int>& group, const vector<int>& y){
    int h[83]={};
    for(int i:group) h[y[i]]++;
    int a=0,b=0;
    for(int i=0;i<30;i++) a+=h[i];
    b=a;
    for(int i=30;i<45;i++) b+=h[i];
    int ma=a,mb=b;
    for(int i=0;i<82;i++){
        a+=h[(i+30)%83]-h[i];
        b+=h[(i+45)%83]-h[i];
        ma=max(ma,a);
        mb=max(mb,b);
    }
    return {int(group.size())-ma,int(group.size())-mb};
}
Loss sweep(vector<int>& v){
    sort(v.begin(),v.end());
    int n=v.size();
    for(int i=0;i<n;i++) v.push_back(v[i]+P);
    Loss loss{};
    for(int w=0;w<2;w++){
        int most=0;
        for(int start=0,end=0;start<n;start++){
            while(v[end]<v[start]+widths[w]) end++;
            most=max(most,end-start);
        }
        loss[w]=n-most;
    }
    return loss;
}

Scores measure(Row r,bool alternate){
    Scores result{};
    if(!alternate){
        vector<int> y;
        for(auto& d:data3)
            y.push_back((r[0]*d.c[0]+r[1]*d.c[1]+r[2]*d.c[2])%P);
        for(int k=0;k<7;k++)
            for(auto& group:buckets[k]){
                auto loss=histogram(group,y);
                for(int w=0;w<2;w++) result[k][w]+=loss[w];
            }
    }else{
        // Rebuild residue classes from successive panels' lengths.
        static vector<int> bins[7][64];
        int prev=-1,pos=0;
        for(auto& d:data3){
            if(prev!=d.panel){ pos=0;prev=d.panel; }
            int u=0;
            for(int j=2;j>=0;j--) u+=r[j]*d.c[j];
            u%=83;
            for(int p=5;p<=7;p++){
                bins[p-5][pos%p].push_back(u);
                bins[p-2][9*(pos%p)+prev].push_back(u);
            }
            bins[6][pos++].push_back(u);
        }
        for(int k=0;k<7;k++)
            for(auto& v:bins[k]) if(!v.empty()){
                auto loss=sweep(v);
                v.clear();
                for(int w=0;w<2;w++) result[k][w]+=loss[w];
            }
    }
    return result;
}
void show(Scores s){
    for(auto g:s) for(auto x:g) cout<<x<<" ";
    cout<<"\n";
}
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    bool alt=argc>1;
    Triple d;
    while(cin>>d.panel>>d.t>>d.c[0]>>d.c[1]>>d.c[2]){
        assert(d.panel>=0 && d.panel<9 && d.t>=0 && d.t<64);
        for(int v:d.c) assert(v>=0 && v<83);
        for(int k=0;k<7;k++){
            int b=bucket(k,d.panel,d.t);
            if(int(buckets[k].size())<=b) buckets[k].resize(b+1);
            buckets[k][b].push_back(data3.size());
        }
        data3.push_back(d);
    }
    assert(!data3.empty());
    for(auto m:{F,R,I}) for(int i=0;i<3;i++) show(measure({m[i][0],m[i][1],m[i][2]},alt));
    if(argc>2) return 0;
    Scores best;
    for(auto& s:best) s.fill(data3.size());
    for(int a=1;a<P*P*P;a++){
        Row r={a/(P*P),a/P%P,a%P};
        if(alt) swap(r[0],r[2]);
        auto s=measure(r,alt);
        for(int k=0;k<7;k++) for(int w=0;w<2;w++) best[k][w]=min(best[k][w],s[k][w]);
    }
    show(best);
    cout<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
