// Anonymous pooled motifs. Only optional marked/flank columns use the chart.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <chrono>
#include <fstream>
#include <random>
#include <iostream>
#include <iomanip>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Row=vector<unsigned char>;
using Packet=array<Row,9>;
using Key=array<unsigned char,83>;
using F=array<int,4>;
using Vec=vector<double>;
string path="generated/work_W525/";
array<vector<int>,9> ids;
array<vector<pair<int,int>>,9> runs;
mt19937_64 rnd;
int worst=0;
void shuffleN(Packet& p){
    for(int j=0;j<9;j++){
        Row& r=p[j];
        const auto& ix=ids[j];
        int t=0;
        do{
            t++;assert(t<=100000);
            for(int k=int(ix.size())-1;k>0;k--){
                // Rejection off the largest multiple for exact uniform draws.
                uint64_t m=k+1,cut=-m%m,z;
                do{z=rnd();}while(z<cut);
                swap(r[ix[k]],r[ix[z%m]]);
            }
        }while(adjacent_find(r.begin(),r.end())!=r.end());
        worst=max(worst,t);
    }
}
F counts(const Packet& p){
    uint8_t prior[83][83]={},twice[83][83]={},many[83][83]={},back[83][83]={};
    F f={};
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        auto& row=p[j];
        for(int i=l+1;i<h;i++){
            int u=row[i-1],v=row[i];
            if(!prior[u][v]){
                if(prior[v][u])f[1]++;
                prior[u][v]=j+1;
            }else{
                if(!twice[u][v]++)f[0]++;
                if(prior[u][v]!=j+1 && !many[u][v]++)f[3]++;
            }
            if(i+1<h && row[i+1]==u && !back[u][v]++)f[2]++;
        }
    }
    return f;
}
Packet mirror(Packet p){
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j])reverse(p[j].begin()+l,p[j].begin()+h);
    return p;
}
void summary(Vec& dst,Vec a){
    sort(a.begin(),a.end());
    dst.push_back(accumulate(a.begin(),a.end(),0.));
    dst.push_back(inner_product(a.begin(),a.end(),a.begin(),0.));
    dst.push_back(a.back());
    dst.push_back(a[a.size()/2]);
    dst.push_back(count(a.begin(),a.end(),0.));
}
struct Stats{
    Vec base,graph,marked;
    vector<int> pairs;
};
Stats stats(const Packet&p,Key key){
    Stats out;
    int a[83][83]={},b[83][83]={},r[83][83]={},freq[83]={},pn[83]={};
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        auto& v=p[j];
        for(int i=l;i<h;i++){
            int x=v[i];
            freq[x]++;pn[x]|=1<<j;
            if(key[x]==28)out.pairs.push_back((i==l?29:key[v[i-1]])*30+(i+1==h?29:key[v[i+1]]));
            if(i+1==h)continue;
            int y=v[i+1];
            a[x][y]++;b[x][y]|=1<<j;
            if(i+2<h && v[i+2]==x)r[x][y]++;
        }
    }
    sort(out.pairs.begin(),out.pairs.end());
    Vec v(freq,freq+83);
    summary(out.base,v);
    for(int i=1;i<=12;i++)out.base.push_back(count(v.begin(),v.end(),i));
    int indeg[83]={},outdeg[83]={};
    for(int x=0;x<83;x++)for(int y=0;y<83;y++)if(a[x][y])outdeg[x]++,indeg[y]++;
    vector<Vec> all(23),special(23);
    for(int x=0;x<83;x++){
        Vec t{double(freq[x]),double(__builtin_popcount(pn[x])),double(indeg[x]+outdeg[x]),
              double(abs(indeg[x]-outdeg[x])),double(indeg[x]*outdeg[x])};
        t.resize(all.size());
        for(int y=0;y<83;y++)if(a[x][y]||a[y][x]){
            int d=a[x][y],e=a[y][x],w=d+e;
            t[5]++;
            t[6]+=(d>1)+(e>1);
            t[7]+=(d>0 && e>0);
            t[8]+=r[x][y];
            t[9]+=(r[x][y]>0);
            t[10]+=(__builtin_popcount(b[x][y])>1)+(__builtin_popcount(b[y][x])>1);
            t[11]+=w*freq[y];
            t[12]+=w*(indeg[y]+outdeg[y]);
            t[13]+=w*(2*freq[y]-indeg[y]-outdeg[y]);
            t[14]+=d*outdeg[y]+e*indeg[y];
            t[15]+=d*indeg[y]+e*outdeg[y];
            t[16]+=w*w;
            t[17]+=d*e;
            t[18]=max(t[18],double(w));
            t[19]+=abs(freq[x]-freq[y]);
            for(int z=0;z<83;z++){
                t[20]+=d*a[y][z]*a[z][x];
                t[21]+=(a[x][z]+a[z][x])*(a[y][z]+a[z][y])*w;
            }
            t[22]+=w*(key[y]==28);
        }
        for(int j=0;j<int(t.size());j++){
            if(j<22)all[j].push_back(t[j]);
            if(key[x]==28)special[j].push_back(t[j]);
        }
    }
    for(auto& col:all)if(!col.empty())summary(out.graph,col);
    for(auto& col:special)summary(out.marked,col);
    return out;
}
int main(int argc,char** argv){
    assert(argc==2);
    auto start=chrono::steady_clock::now();
    string lang=argv[1];
    rnd.seed(lang=="EN"?52501:52502);
    ifstream in(path+lang+".bin",ios::binary),mask(path+"mask.txt");
    ofstream output(path+lang+".txt");
    output<<setprecision(17);
    char vowels[28];in.read(vowels,28);
    Packet p;
    for(int j=0;j<9;j++){
        int n;string bits;mask>>n>>bits;
        p[j].resize(n);
        for(int i=0;i<n;i++)if(bits[i]=='1'){
            ids[j].push_back(i);
            if(!i||bits[i-1]=='0')runs[j].push_back({i,i});
            runs[j].back().second++;
        }
    }
    for(int i=0;i<7168;i++){
        for(int j=0;j<(i<5120?3:4);j++){
            Key key;
            in.read((char*)key.data(),83);
            for(auto& row:p)in.read((char*)row.data(),row.size());
            assert(in);
            Stats st=stats(p,key);
            F f=counts(p),total={},ss={};
            if(i%128==0){
                auto rev=stats(mirror(p),key);
                assert(rev.base==st.base && rev.graph==st.graph && rev.marked==st.marked && counts(mirror(p))==f);
            }
            auto q=p;
            for(int z=0;z<99;z++){
                shuffleN(q);
                F h=counts(q);
                for(int l=0;l<4;l++){total[l]+=h[l];ss[l]+=h[l]*h[l];}
            }
            for(int x:f)output<<x<<" ";
            for(int l=0;l<4;l++){
                int v=99*ss[l]-total[l]*total[l];
                output<<(v?(99*f[l]-total[l])/sqrt(v):0)<<" ";
            }
            for(auto& a:{st.base,st.graph,st.marked})for(double x:a)output<<x<<" ";
            for(int x:st.pairs)output<<x<<" ";
            output<<"\n";
        }
        if(i%1024==0)cerr<<lang<<" "<<i<<endl;
    }
    assert(in.peek()==EOF);
    cout<<lang<<" "<<worst<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    return 0;
}
