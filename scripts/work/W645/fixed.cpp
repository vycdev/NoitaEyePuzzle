#include <algorithm>
#include <vector>
#include <iostream>
#include <sstream>
#include <chrono>
#include <cassert>
using namespace std;
using Row=vector<int>;
using Book=vector<Row>;
struct Best{
    int length=0,runo=0,start=0,payload=0;
    long long ties=0,comparisons=0;
    void put(int k,int r,int s,int i){
        if(k<length) return;
        if(k>length){
            length=k;
            ties=0;
        }
        if(!ties || r<runo || (r==runo && make_pair(s,i)<make_pair(start,payload))){
            runo=r;
            start=s;
            payload=i;
        }
        ++ties;
    }
    void verify(const Best &b)const{
        assert(length==b.length && runo==b.runo && start==b.start && payload==b.payload && ties==b.ties);
    }
};
Best direct(const Book &book,const Row &y){
    Best b;
    int m=y.size();
    vector<Row> first(m,Row(m,-1));
    for(int i=0;i<m;++i){
        Row seen(83,-1);
        for(int j=i;j<m;++j){
            if(seen[y[j]]<0) seen[y[j]]=j-i;
            first[i][j-i]=seen[y[j]];
        }
    }
    for(int r=0;r<(int)book.size();++r){
        auto &x=book[r];
        int n=x.size();
        Row tag(n,-1),value(n);
        int step=0;
        for(int s=0;s<n;++s) for(int i=0;i<m;++i){
            ++step;
            int k=0;
            auto &pat=first[i];
            for(;k<min(m-i,n-s);++k){
                int u=x[s+k];
                if(tag[u]!=step){
                    tag[u]=step;
                    value[u]=k;
                }
                if(value[u]!=pat[k]) break;
            }
            b.put(k,r+1,s,i);
        }
        b.comparisons+=n*m;
    }
    return b;
}
Row distance_to_last(const Row &x){
    Row d,last(1+*max_element(x.begin(),x.end()),-100000);
    for(int i=0;i<(int)x.size();++i){
        d.push_back(i-last[x[i]]);
        last[x[i]]=i;
    }
    return d;
}
Best suffix(const Book &book,const Row &y){
    Best b;
    Row v=distance_to_last(y);
    for(int r=0;r<(int)book.size();++r){
        auto u=distance_to_last(book[r]);
        Row state(v.size()+1);
        // Unequal distances first matter when the nearer previous copy enters.
        for(int s=0;s<(int)u.size();++s) for(int i=(int)v.size()-1;i>=0;--i){
            int k=state[i]+1;
            if(u[s]!=v[i]) k=min(k,min(u[s],v[i]));
            state[i+1]=k;
            b.put(k,r+1,s-k+1,i-k+1);
        }
    }
    return b;
}
Best pairs(const Row &x,const Row &y){
    Best b;
    for(int s=0;s<(int)x.size();++s) for(int i=0;i<(int)y.size();++i){
        for(int k=0;i+k<(int)y.size() && s+k<(int)x.size();++k){
            bool ok=true;
            for(int j=0;j<k;++j) if((x[s+j]==x[s+k])!=(y[i+j]==y[i+k])) ok=false;
            if(!ok) break;
            b.put(k+1,1,s,i);
        }
    }
    return b;
}
int main(){
    int n,m;
    auto begin=chrono::steady_clock::now();
    for(int t=-96;t<4;++t){
        cin>>n>>m;
        string s;
        getline(cin,s);
        Book book(n),eyes(m);
        for(auto ptr:{&book,&eyes}) for(auto &row:*ptr){
            getline(cin,s);
            istringstream f(s);
            int k;
            while(f>>k) row.push_back(k);
        }
        int idx=0;
        for(auto &y:eyes){
            auto a=direct(book,y);
            a.verify(suffix(book,y));
            if(t<0) a.verify(pairs(book[0],y));
            else cout<<t<<" "<<idx++<<" "<<a.comparisons<<" "<<a.length<<" "<<a.ties<<" "
                <<a.runo<<" "<<a.start<<" "<<a.payload<<endl;
        }
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
