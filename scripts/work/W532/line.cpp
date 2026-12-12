#include "index.hpp"
#include "spots.hpp"
using Lines=vector<vector<int>>;
Lines lines[2];
// Rightmost printed break hitting the earliest conflict. If none,
// no amount of breaking outside the conflict can remove it.
int cuts(const B* x,const B* y,const int* id,int n,const Book& k,char t,int m){
    B lx[9][40]={},ly[9][83]={};
    int q=0,start=0,last=0,cost=0;
    for(int j=0;j<n;++j){
        if(j&&id[j]!=id[j-1])last=j;
        auto& i=lx[q][x[j]];
        auto& h=ly[q][y[j]];
        int a=max(i,h)-1;
        if(i!=h&&a>=start){
            if(last<=a)return -1;
            start=last;
            ++cost;
        }
        i=h=j+1;
        if(k.step(x[j],t)&&++q==m)q=0;
    }
    return cost;
}
// Verify a contiguous span by comparing canonical first occurrences.
bool clean(const B* x,const B* y,const int* p,int n,int m){
    B l[9][40]={},g[9][83]={};
    for(int i=0;i<n;++i){
        auto& a=l[p[i]%m][x[i]];
        auto& b=g[p[i]%m][y[i]];
        if(a!=b)return false;
        if(!a)a=b=i+1;
    }
    return true;
}
int replay(const B* x,const B* y,const int* id,const int* p,int n,int m){
    int offsets[136]={},cost[136]={},u=0;
    for(int j=1;j<=n;++j)if(j==n||id[j]!=id[j-1]){
        int i=offsets[u];
        if(!clean(x+i,y+i,p+i,j-i,m))return -1;
        offsets[++u]=j;
    }
    cost[0]=-1;
    for(int j=1;j<=u;++j){
        cost[j]=999;
        for(int i=0;i<j;++i){
            int a=offsets[i];
            if(clean(x+a,y+a,p+a,offsets[j]-a,m))
                cost[j]=min(cost[j],cost[i]+1);
        }
    }
    return cost[u];
}
void plants(){
    ifstream f(dir+"lineplants");
    string lang;
    int r,s,n,m,num=0;
    char t;
    while(f>>lang>>r>>s>>n>>t>>m){
        auto& k=d.books[lang=="FI"];
        auto x=k.runs[r].data()+s;
        auto id=lines[lang=="FI"][r].data()+s;
        int p[137]={};
        for(int j=0;j<n;++j)p[j+1]=p[j]+k.step(x[j],t);
        Wire y;
        for(int v:{0,-1}){
            Data::read(f,y.data(),n);
            assert(cuts(x,y.data(),id,n,k,t,m)==v);
            assert(replay(x,y.data(),id,p,n,m)==v);
        }
        ++num;
    }
    assert(num==48);
    // A cross-break conflict needs one cut, an internal one is fatal.
    B x[]={1,2,1,3},y[]={1,2,3,4};
    int id[]={0,0,1,1},p[]={0,1,2,3};
    for(int v:{1,-1}){
        assert(cuts(x,y,id,4,d.books[0],'A',2)==v);
        assert(replay(x,y,id,p,4,2)==v);
        id[2]=0;
    }
}
int main(){
    elapsed();
    ifstream f(dir+"lines");
    for(int a=0;a<2;++a){
        lines[a].resize(50);
        for(int r=0;r<50;++r){
            auto& v=lines[a][r];
            v.resize(d.books[a].runs[r].size());
            for(int& i:v)f>>i;
            assert(f&&v[0]==0&&is_sorted(v.begin(),v.end()));
        }
    }
    plants();
    Set all;
    for(int a=0;a<1000;++a)all.insert(a);
    for(int b=0;b<9;++b)index_by_panel[b].build(b);
    ofstream s(out+"line.csv"),u(out+"line-score.csv"),w(out+"line-joint.csv");
    s<<"lang,t,m,panel,hits,mincuts,runo,start\n";
    u<<"packet,max\n";
    w<<"lang,t,m,coverage,disjoint";
    for(int b=0;b<9;++b)w<<",runo"<<b<<",start"<<b;
    w<<"\n";
    int scores[1000]={};
    for(int l=0;l<2;++l)for(char t:string("VCA"))for(int m=2;m<=9;++m){
        auto& k=d.books[l];
        Census census;
        int cov[1000]={};
        string label=k.lang+","+t+","+to_string(m);
        for(int b=0;b<9;++b){
            auto y=d.wire[0][b].data();
            int n=d.len[b],best=999,run=0,pos=0;
            for(int r=0;r<50;++r){
                auto& z=k.runs[r];
                vector<int> p(z.size()+1);
                for(int j=0;j<int(z.size());++j)p[j+1]=p[j]+k.step(z[j],t);
                for(int a=0;a+n<=int(z.size());++a){
                    auto x=z.data()+a;
                    auto id=lines[l][r].data()+a;
                    int c=cuts(x,y,id,n,k,t,m);
                    assert(c==replay(x,y,id,p.data()+a,n,m));
                    if(c>=0){
                        census[b].add(r+1,a);
                        if(c<best){best=c;run=r+1;pos=a;}
                    }
                }
            }
            s<<label<<","<<b<<","<<census[b].count<<",";
            if(run)s<<best<<","<<run<<","<<pos;
            else s<<",,";
            s<<endl;
            auto success=hits(k,m,b,all,false,t,0,&lines[l]);
            assert(success==hits(k,m,b,all,true,t,0,&lines[l]));
            assert(success.has(0)==(census[b].count>0));
            for(int a=0;a<1000;++a)cov[a]+=success.has(a);
        }
        for(int a=0;a<1000;++a)scores[a]=max(scores[a],cov[a]);
        int order[9];
        iota(order,order+9,0);
        stable_sort(order,order+9,[&](int a,int b){return census[a].points.size()<census[b].points.size();});
        Pair sel[9];
        bool ok=cov[0]==9&&disjoint(census,order,sel);
        w<<label<<","<<cov[0]<<","<<ok;
        for(auto p:sel){
            if(ok)w<<","<<p.first<<","<<p.second;
            else w<<",,";
        }
        w<<endl;
        cout<<label<<" "<<windows<<" "<<candidates<<" "<<elapsed()<<endl;
    }
    for(int a=0;a<1000;++a)u<<a<<","<<scores[a]<<"\n";
}
