#include "common.hpp"
Data d;
Pair degree(const B* x,const B* y,int n){
    uint64_t left[40][2]={},right[83]={};
    for(int i=0;i<n;++i){
        left[x[i]][y[i]/64]|=1ULL<<(y[i]%64);
        right[y[i]]|=1ULL<<x[i];
    }
    int a=0,b=0;
    for(auto& row:left)a=max(a,__builtin_popcountll(row[0])+__builtin_popcountll(row[1]));
    for(auto z:right)b=max(b,__builtin_popcountll(z));
    return {a,b};
}
Pair audit(const B* x,const B* y,int n){
    int edges[136],a[40]={},b[83]={};
    for(int i=0;i<n;++i)edges[i]=83*x[i]+y[i];
    sort(edges,edges+n);
    for(int i=0;i<n;++i)if(!i||edges[i]!=edges[i-1]){
        ++a[edges[i]/83]; ++b[edges[i]%83];
    }
    return {*max_element(a,a+40),*max_element(b,b+83)};
}
bool color(int edges,int m,int a=0,int b=0,int c=0){
    if(edges==0)return true;
    int i=__builtin_ctz(edges);
    for(int q=0;q<m;++q){
        int l=1<<(3*q+i/3),r=1<<(3*q+i%3);
        if(!(l&a)&&!(r&b)&&color(edges^(1<<i),m,a|l,b|r,c+1))return true;
    }
    return false;
}
int main(){
    elapsed();
    for(int mask=0;mask<512;++mask){
        B x[9],y[9]; int n=0;
        for(int i=0;i<9;++i)if(mask>>i&1){x[n]=i/3;y[n++]=i%3;}
        auto p=degree(x,y,n);
        assert(audit(x,y,n)==p);
        for(int m=0;m<=3;++m)assert(color(mask,m)==(max(p.first,p.second)<=m));
    }
    ifstream f(dir+"plants");
    string lang;
    char t;
    int m,n,j,i,num=0;
    while(f>>lang>>t>>m>>n>>j>>i){
        Wire x,y;
        Data::read(f,x.data(),n); Data::read(f,y.data(),n);
        if(j!=n)continue;
        auto p=degree(x.data(),y.data(),n);
        assert(p==audit(x.data(),y.data(),n)&&max(p.first,p.second)<=m);
        ++num;
    }
    assert(num==48);
    ofstream s(out+"degree.csv");
    s<<"lang,panel,minimum,ties,runo,start,total";
    for(m=2;m<=9;++m)s<<",le"<<m;
    s<<"\n";
    for(auto& k:d.books)for(int b=0;b<9;++b){
        auto y=d.wire[0][b].data();
        n=d.len[b];
        int best=150,count=0,run=0,pos=0,total=0;
        int hist[136]={};
        for(int r=0;r<50;++r){
            auto& z=k.runs[r];
            for(int j=0;j+n<=int(z.size());++j){
                auto x=z.data()+j;
                auto p=degree(x,y,n);
                assert(audit(x,y,n)==p);
                int h=max(p.first,p.second);
                if(h<best){best=h;count=0;run=r+1;pos=j;}
                count+=best==h;
                ++hist[h]; ++total;
            }
        }
        s<<k.lang<<","<<b<<","<<best<<","<<count<<","<<run<<","<<pos<<","<<total;
        for(m=2;m<=9;++m)s<<","<<accumulate(hist,hist+m+1,0);
        s<<endl;
        cout<<k.lang<<" "<<b<<" "<<elapsed()<<endl;
    }
}
