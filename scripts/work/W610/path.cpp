#define W610_DISTANCE_LIBRARY
#include "distance.cpp"
#include <numeric>
// Prefix DP. Each diagonal retains the possible costs of its last edit
// in a sliding minimum queue. An uninterrupted segment ending at (i,j)
// must begin after the last internal rank contradiction on this diagonal.
struct Diagonal{
    int first,last,cut;
    uint8_t idx[144],price[144];
    void init(int j){
        first=last=0;cut=j;idx[0]=price[0]=j;
    }
    int step(int j,int c){
        while(first<=last && idx[first]<cut)++first;
        while(first<=last && price[last]>=c)--last;
        ++last;idx[last]=j;price[last]=c;
        return price[first];
    }
};
int path(const Sets& x,const V& y,uint8_t* costs=nullptr){
    int n=y.size();
    assert(n<140);
    int prev[144]={},rank[83]={};
    Diagonal q[144];
    int row[144];
    for(int j=0;j<=n;++j){
        row[j]=j;
        if(costs)*costs++=j;
        q[n-j].init(j);
        if(j){prev[j]=rank[y[j-1]];rank[y[j-1]]=j;}
    }
    int best=n,k=n;
    for(int i=1;i<=int(x.size());++i){
        if(++k>n)k=0;
        q[k].init(0);
        if(costs)*costs++=0;
        int h=k,diag=0;
        for(int j=1;j<=n;++j){
            if(--h<0)h=n;
            auto &u=q[h];
            int price=1+min({diag,row[j],row[j-1]});
            diag=row[j];
            Mask m=x[i-1];
            for(int t=prev[j];t>u.cut;t=prev[t]){
                m&=x[i-1+t-j];
                if(!m){u.cut=t;break;}
            }
            row[j]=u.step(j,price);
            if(costs)*costs++=row[j];
        }
        best=min(best,row[n]);
    }
    return best;
}
// Independently enumerate every possible last uninterrupted stretch.
int slow(const Sets& x,const V& y){
    int n=y.size(),b=n;
    vector<V> edited(x.size()+1,V(n+1)),dp=edited;
    iota(dp[0].begin(),dp[0].end(),0);
    edited[0]=dp[0];
    for(int i=1;i<=int(x.size());++i){
        for(int j=1;j<=n;++j){
            int d=1+min({dp[i-1][j-1],dp[i-1][j],dp[i][j-1]});
            edited[i][j]=d;
            map<int,Mask> seen;
            for(int z=1;z<=min(i,j);++z){
                int r=y[j-z];
                if(!seen.count(r))seen[r]=~Mask(0);
                if(!(seen[r]&=x[i-z]))break;
                d=min(d,edited[i-z][j-z]);
            }
            dp[i][j]=d;
        }
        b=min(b,dp[i][n]);
    }
    return b;
}
#ifndef W610_PATH_LIBRARY
int main(){
    auto start=chrono::steady_clock::now();
    mt19937 gen(610);
    for(int a=0;a<10000;++a){
        Sets x(1+gen()%20);V y(1+gen()%16);
        for(auto &m:x)m=1+gen()%15;
        for(auto &r:y)r=gen()%4;
        int v=path(x,y);
        assert(v==slow(x,y));
        reverse(x.begin(),x.end());reverse(y.begin(),y.end());
        assert(v==path(x,y));
    }
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    ofstream out("results/work/W610/path.tsv");
    out<<"lang\td\tpanel\tmin\truno\n";
    for(int h=0;h<2;++h){
        vector<Book> runs;
        for(int r=0;r<50;++r)runs.push_back(readrun(books));
        for(int d:{7,0,1,2,3,4,5,6}){
            Record rec[9];
            for(int r=0;r<50;++r){
                auto &b=runs[r];Sets x;
                if(d==7){
                    for(auto &l:b)for(auto &w:l)for(int j=0;j<int(w.size());++j)
                        x.push_back((1u<<(w[j]-65))|(1u<<(w[w.size()-1-j]-65)));
                }else{
                    Text t(b,d);
                    for(int c:t.v[2])x.push_back(1u<<c);
                }
                Sets rx(x.rbegin(),x.rend());
                for(int p=0;p<9;++p){
                    V y=queries[p].y;
                    int v=path(x,y);
                    if(!r)assert(v==slow(x,y));
                    reverse(y.begin(),y.end());
                    assert(v==path(rx,y));
                    rec[p].add(v,r+1,0);
                }
            }
            int sum=0;
            for(int p=0;p<9;++p){
                out<<h<<'\t'<<d<<'\t'<<p<<'\t'<<rec[p].best<<'\t'<<rec[p].r<<'\n';
                sum+=rec[p].best;
            }
            out.flush();
            cerr<<"path "<<h<<" "<<d<<" "<<sum<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
        }
    }
}

#endif
