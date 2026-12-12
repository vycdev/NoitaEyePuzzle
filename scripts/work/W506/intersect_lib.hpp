#pragma once
#include "columns.hpp"
#include <set>
struct Enumeration {
    int m,q,n;
    vector<Column> a;
    long long nodes=0;
    Clock::time_point deadline;
    set<Bits> found;
    void enter(){
        if(++nodes>1000000000 || (!(nodes%65536) && Clock::now()>deadline))throw 1;
    }
    void save(Bits b){
        if(!found.insert(b).second)assert(gcd(n,q)>1);
        if(found.size()>100000)throw 2;
    }
    // Minimum of cumulative excess as in D.
    void forward(int first,int pos,int d,Bits used,Bits chosen){
        enter();
        if(d==q){save(chosen);return;}
        int last=first+d*n/q;
        if(d>=4){
            int have=d;
            for(int j=pos;j<=first+(q-1)*n/q;++j){
                if(j>first+have*n/q)return;
                have+=width(used|a[j].b)<=m;
                if(have>=q)break;
            }
            if(have<q)return;
        }
        for(int j=pos;j<=last;++j){
            Bits next=used|a[j].b;
            if(width(next)<=m)forward(first,j+1,d+1,next,chosen|(Bits(1)<<a[j].id));
        }
    }
    // Maximum of excess, work backwards. Filter all the remaining
    // positions at once; the jth nearest legal site must meet its quota.
    void backward(int need,const int *available,int count,int anchor,Bits used,Bits chosen){
        enter();
        if(!need){save(chosen);return;}
        int legal[83],len=0;
        for(int k=0;k<count;++k){
            int pos=available[k];
            if((anchor-pos)*q>(q-need+len)*n)return;
            if(width(used|a[pos].b)<=m)legal[len++]=pos;
            if(len+count-k-1<need)return;
        }
        for(int i=0;i<=len-need;++i){
            int pos=legal[i];
            if((anchor-pos)*q>(q-need)*n)break;
            backward(need-1,legal+i+1,len-i-1,anchor,used|a[pos].b,chosen|(Bits(1)<<a[pos].id));
        }
    }
    void run(vector<Column> input,int size,int limit,int method){
        n=input.size();q=size;m=limit;
        deadline=Clock::now()+chrono::seconds(600);
        if(method)stable_sort(input.begin(),input.end(),[](Column x,Column y){return width(x.b)<width(y.b);});
        a=input;
        a.insert(a.end(),input.begin(),input.end());
        for(int j=0;j<n;++j)if(width(a[j].b)<=m){
            if(!method)forward(j,j+1,1,a[j].b,Bits(1)<<a[j].id);
            else{
                int candidates[83];
                for(int t=1;t<n;++t)candidates[t-1]=j+n-t;
                backward(q-1,candidates,n-1,j+n,a[j].b,Bits(1)<<a[j].id);
            }
        }
    }
};
void check_small(){
    mt19937 gen(1506);
    for(int rep=0;rep<100;++rep){
        vector<Column> a;
        int n=6+gen()%7, q=1+gen()%n,m=5+gen()%8;
        for(int i=0;i<n;++i)a.push_back({gen()%4096,i});
        set<Bits> truth;
        for(int mask=1;mask<(1<<n);++mask)if(width(mask)==q){
            Bits b=0;
            for(int i=0;i<n;++i)if(mask>>i&1)b|=a[i].b;
            if(width(b)<=m)truth.insert(mask);
        }
        for(int method:{0,1}){
            Enumeration e;
            e.run(a,q,m,method);
            assert(e.found==truth);
        }
    }
}
