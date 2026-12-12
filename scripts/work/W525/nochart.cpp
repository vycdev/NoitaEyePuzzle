// Final inference audit. Standalone reconstruction from labels and masks.
// Skip chart bytes entirely for both anonymous models. No evaluation targets.
#include <fstream>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
#include <algorithm>
#include <cmath>
#include <array>
#include <string>
#include <chrono>
using namespace std;
using Node=array<double,12>;
using W=array<double,1080>;
using Field=array<Node,83>;
using Z=array<double,3>;
struct Record{
    Field features={};
    vector<pair<int,int>> neighbors;
    int deg[2][83]={};
};
string path="generated/work_W525/";
vector<pair<int,int>> segments[9];
Record parse(istream& in,int mode){
    unsigned char mark[83]={},body[1027];
    if(mode<2)in.seekg(83,ios::cur);
    else in.read((char*)mark,83);
    in.read((char*)body,1027);assert(in);
    int panels[83]={},cnt[83][83]={},pan[83][83]={};
    bool returns[83][83]={};
    Record d;
    for(int j=0;j<9;j++)for(auto [l,h]:segments[j]){
        for(int i=l;i<h;i++){
            int u=body[i];
            panels[u]|=1<<j;
            d.features[u][0]++;
            if(mode && i>l){
                int v=body[i-1];
                d.neighbors.emplace_back(v,u);
                d.deg[0][u]++;d.deg[1][v]++;
                cnt[v][u]++;
                pan[v][u]|=1<<j;
                if(i>=l+2&&u==body[i-2])returns[u][v]=true;
            }
        }
    }
    for(int u=0;u<83;u++){
        Node& a=d.features[u];
        a[1]=__builtin_popcount(panels[u]);
        if(mode)for(int v=0;v<83;v++){
            if(!cnt[u][v])continue;
            auto& b=d.features[v];
            a[2]++;b[3]++;
            if(cnt[u][v]>1)a[4]++,b[5]++;
            if(cnt[v][u])a[6]++;
            if(returns[u][v])a[7]++;
            if((pan[u][v]&(pan[u][v]-1))!=0)a[8]++,b[9]++;
        }
        a[10]=mark[u]==28;a[11]=1;
    }
    for(auto& a:d.features)for(int j=0;j<10;j++)a[j]/=j<4?6:2;
    return d;
}
Z score(const Record& d,const W& w){
    Field h={};
    for(int i=0;i<83;i++)for(int k=0;k<12;k++){
        double x=0;
        for(int j=0;j<12;j++)x+=w[j*12+k]*d.features[i][j];
        h[i][k]=tanh(x);
    }
    for(int t=0;t<2;t++){
        Field prev={},next={},out={};
        for(auto [u,v]:d.neighbors)for(int j=0;j<12;j++){
            prev[v][j]+=h[u][j];next[u][j]+=h[v][j];
        }
        for(int i=0;i<83;i++){
            for(int j=0;j<12;j++){
                double a=h[i][j],b=prev[i][j]/max(1,d.deg[0][i]),c=next[i][j]/max(1,d.deg[1][i]);
                for(int k=0;k<12;k++){
                    int l=144+432*t+j*12+k;
                    out[i][k]+=a*w[l]+b*w[l+144]+c*w[l+288];
                }
            }
            for(double& x:out[i])x=tanh(x);
        }
        h=out;
    }
    Z z={};
    for(auto& row:h)for(int j=0;j<12;j++)
        for(int k=0;k<3;k++)z[k]+=row[j]*w[1044+j*3+k]/10;
    return z;
}
int main(){
    auto start=chrono::steady_clock::now();
    ifstream mask(path+"mask.txt");
    int base=0;
    for(int j=0;j<9;j++){
        string a;int n;mask>>n>>a;
        for(int i=0;i<n;){
            if(a[i]=='0'){i++;continue;}
            int l=i;
            do{i++;}while(i<n&&a[i]=='1');
            segments[j].push_back({base+l,base+i});
        }
        base+=n;
    }
    for(string lang:{"EN","FI"})for(bool direct:{false,true}){
        string tag=lang+(direct?"Direct":"");
        ifstream weights(path+tag+"Param.txt"),ref(path+tag+"Logit.txt");
        for(int mode=direct?1:0;mode<3;mode++){
            ifstream input(path+tag+".bin",ios::binary),test(path+lang+"Net.bin",ios::binary);
            input.seekg(28+4096*3*1110);
            vector<W> ensemble(direct?2:3);
            for(auto& w:ensemble)for(auto& x:w)assert(weights>>x);
            int n=3072+2048*(direct?12:9);
            vector<Z> z(n),old(n);
            double err=0;
            for(int i=0;i<n;i++){
                Record d=parse(direct||i<3072?input:test,mode);
                for(auto& w:ensemble){
                    auto v=score(d,w);
                    for(int j=0;j<3;j++)z[i][j]+=v[j]/ensemble.size();
                }
                for(int j=0;j<3;j++){
                    assert(ref>>old[i][j]);
                    err=max(err,abs(z[i][j]-old[i][j]));
                }
                string rest;getline(ref,rest);
            }
            assert(err<1e-8);
            int diff=0;
            for(int j=1;j<=2;j++){
                auto calls=[&](const vector<Z>& rows){
                    vector<double> u;
                    for(int i=j;i<3072;i+=3)u.push_back(rows[i][0]-rows[i][j]);
                    sort(u.begin(),u.end());
                    vector<bool> b;
                    for(int i=3072;i<n;i++)b.push_back(rows[i][0]-rows[i][j]>u[927]);
                    return b;
                };
                auto x=calls(z),y=calls(old);
                for(int i=0;i<int(x.size());i++)diff+=x[i]!=y[i];
            }
            cout<<tag<<" "<<mode<<" "<<n<<" "<<err<<" "<<diff<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
        }
    }
}
