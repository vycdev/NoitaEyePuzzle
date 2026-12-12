// Across-group extension. No fitted key, record only a uniform lower bound.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Row=array<int,3>;
using Values=array<int,14>;
struct Cell{int panel,t;Row prior;int value;};
vector<Cell> cells;
vector<vector<int>> classes[7];
int norm(int x){return (x%83+83)%83;}

Values hist(int a,int b,int c){
    Values v{};
    int ys[400];
    for(int i=0;i<cells.size();i++){
        auto& x=cells[i];
        ys[i]=(x.value+a*x.prior[0]+b*x.prior[1]+c*x.prior[2])%83;
    }
    for(int t=0;t<7;t++) for(auto& bin:classes[t]){
        if(bin.size()<2) continue;
        int freq[83]={},m=0,n=0;
        for(int i:bin) freq[ys[i]]++;
        for(int j=0;j<30;j++) m+=freq[j];
        n=m;
        for(int j=30;j<45;j++) n+=freq[j];
        int u=m,w=n;
        for(int j=0;j<82;j++){
            m+=freq[(j+30)%83]-freq[j];
            n+=freq[(j+45)%83]-freq[j];
            u=max(u,m); w=max(w,n);
        }
        v[t*2]+=int(bin.size())-u;
        v[t*2+1]+=int(bin.size())-w;
    }
    return v;
}

Values sweep(int a,int b,int c){
    // Separate binning, opposite sign and coefficient order.
    static int z[7][64][96];
    int len[7][64]={};
    for(auto& d:cells){
        int y=norm(d.value-d.prior[0]*c-d.prior[1]*b-d.prior[2]*a);
        for(int j=0;j<3;j++){
            int r=d.t%(j+5);
            z[j][r][len[j][r]++]=y;
            int local=9*r+d.panel;
            z[j+3][local][len[j+3][local]++]=y;
        }
        z[6][d.t][len[6][d.t]++]=y;
    }
    Values score{};
    for(int t=0;t<7;t++) for(int j=0;j<64;j++){
        int n=len[t][j];
        if(n<2) continue;
        int* y=z[t][j];
        if(n<=10){
            int best30=0,best45=0;
            for(int i=0;i<n;i++){
                int u=0,v=0;
                for(int l=0;l<n;l++){
                    int delta=(y[l]+83-y[i])%83;
                    u+=delta<30; v+=delta<45;
                }
                best30=max(u,best30);best45=max(v,best45);
            }
            score[t*2]+=n-best30;
            score[t*2+1]+=n-best45;
        }else{
            sort(y,y+n);
            for(int k=0;k<2;k++){
                int best=0;
                for(int i=0,end=0;i<n;i++){
                    while(end<i+n && y[end%n]+83*(end>=n)-y[i]<30+k*15) end++;
                    best=max(best,end-i);
                }
                score[2*t+k]+=n-best;
            }
        }
    }
    return score;
}

void emit(Values x){for(auto v:x) cout<<v<<" ";}
int main(int argc,char** argv){
    int n,protocol;
    while(cin>>n>>protocol){
        auto begin=chrono::steady_clock::now();
        cells.assign(n,Cell{});
        assert(n<=400);
        for(auto& g:classes) g.clear();
        for(int i=0;i<n;i++){
            auto& d=cells[i];
            cin>>d.panel>>d.t>>d.prior[0]>>d.prior[1]>>d.prior[2]>>d.value;
            assert(d.t>=1 && d.t<64 && d.panel>=0 && d.panel<9);
            for(int k=0;k<7;k++){
                int p=5+k%3;
                int id=(k<3?0:p*d.panel)+d.t%p;
                if(k==6) id=d.t;
                if(id>=classes[k].size()) classes[k].resize(id+1);
                classes[k][id].push_back(i);
                assert(classes[k][id].size()<=96);
            }
        }
        if(protocol){
            int a,b,c;cin>>a>>b>>c;
            auto check=hist(a,b,c);
            assert(check==sweep(norm(-c),norm(-b),norm(-a)));
            emit(check);
        }else{
            auto fn=argc>1?sweep:hist;
            Values base=fn(0,0,0),best=base;
            for(int a=0;a<83;a++) for(int b=0;b<83;b++) for(int c=0;c<83;c++){
                auto v=fn(a,b,c);
                for(int j=0;j<14;j++) best[j]=min(v[j],best[j]);
            }
            emit(base);emit(best);
        }
        cout<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
    }
}
