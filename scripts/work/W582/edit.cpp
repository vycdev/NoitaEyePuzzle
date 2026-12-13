// Lagrangian upper bound on distinct source digraphs after edits.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int scale=10000;
using Row=vector<int>;
using Book=vector<Row>;

// Range add with parent lazy value left in place during descent.
// Node maxima include self bonus, exclude all ancestor bonuses.
struct Tree{
    Row v,bonus;
    int base;
    Tree(int size){
        base=1;while(base<size) base*=2;
        v.resize(2*base);bonus.resize(2*base);
    }
    void reset(){fill(v.begin(),v.end(),-1000000000);fill(bonus.begin(),bonus.end(),0);}
    void add(int i,int amount){v[i]+=amount;bonus[i]+=amount;}
    void up(int i){v[i]=max(v[2*i],v[2*i+1])+bonus[i];}
    void insert(int idx,int value){
        int j=base+idx;
        v[j]=value;
        while(j>1){j/=2;up(j);}
    }
    void increase(int lo,int hi,int amount){
        int a=base+lo,b=base+hi;
        while(a<b){
            if(a&1) add(a++,amount);
            if(b&1) add(--b,amount);
            a/=2;b/=2;
        }
        a=base+lo;b=base+hi-1;
        while(a>1){
            a/=2;b/=2;
            up(a);
            if(a!=b) up(b);
        }
    }
};

using Trace=void(*)(const Row&,const Row&,const Row&,const Row&,int,int);
int price(const Book& book,const Row& reward,int b,int h,Trace callback=nullptr){
    int bound=0,len=0;
    for(const Row& x:book) len=max(len,(int)x.size());
    assert((long long)len*b<1500000000);
    Tree even(len/2+2),odd(len/2+2);
    Row best(len+1),cut(len+1);
    for(const Row& x:book){
        even.reset();odd.reset();
        int last[2][900]={};
        cut[0]=best[0]=0;
        for(int i=1;i<=(int)x.size();i++){
            int parent=best[i-1];
            if(i>=2) parent=max(parent,best[i-2]);
            if(i>=3) parent=max(parent,best[i-3]);
            // Deleting one or consuming 1..3 ranks as a damaged pair.
            cut[i]=max({0,best[i-1]-h,parent+scale-b-h});
            best[i]=cut[i];
            if(i>=2){
                int m=i/2,bit=i&1,id=30*x[i-2]+x[i-1];
                Tree& t=bit ? odd:even;
                // Candidate starts have previous edit/reset credit + b*start.
                t.insert(m-1,cut[i-2]+b*(m-1));
                if(reward[id]) t.increase(last[bit][id],m,reward[id]);
                last[bit][id]=m;
                best[i]=max(best[i],t.v[1]-b*m);
            }
            bound=max(bound,best[i]);
            cut[i]=max(cut[i],best[i]+scale-b-2*h);
        }
        if(callback) callback(x,best,cut,reward,b,h);
    }
    return bound;
}

#ifndef AS_LIBRARY
int main(){
    ios::sync_with_stdio(false);
    int n,m;cin>>n;
    Book book(n);
    for(Row& x:book){
        int l;cin>>l;x.resize(l);
        for(int& v:x) cin>>v;
    }
    cin>>m;
    for(int k=0;k<m;++k){
        Row reward(900);
        for(int& v:reward){cin>>v;v=scale-v;}
        int count;cin>>count;
        while(count--){
            int b,h;cin>>b>>h;
            cout<<price(book,reward,b,h)<<'\n'<<flush;
        }
    }
}
#endif
