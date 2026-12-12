#include "common.hpp"
Data d;
// Compare at pre-emission states in either order. Reverse uses inclusive
// counts, an affine relabeling of forward pre-emission states.
int bound(const B* x,const B* y,int n,int step,const Book& k,char t,int m){
    B l[9][40]={},g[9][83]={};
    int q=0;
    for(int j=0;j<n;++j){
        auto a=x[step*j],b=y[step*j];
        if(step<0&&k.step(a,t)&&++q==m)q=0;
        if(l[q][a]!=g[q][b])return j;
        l[q][a]=g[q][b]=j+1;
        if(step>0&&k.step(a,t)&&++q==m)q=0;
    }
    return n;
}
int compare(const B* x,const B* y,int n,int step,const int* p,int m){
    int head[9]={},prev[136];
    for(int j=0;j<n;++j){
        auto& h=head[p[j*step]%m];
        for(int i=h;i;i=prev[i-1])
            if((x[j*step]==x[(i-1)*step])!=(y[j*step]==y[(i-1)*step]))return j;
        prev[j]=h;h=j+1;
    }
    return n;
}
bool verify(const B* x,const B* y,int n,int j,int u,int v,int code,const Book& k,char t,int m){
    Wire w;
    int p[137]={};
    for(int i=0;i<n;++i){
        w[i]=i<j?x[i]:(i<j+v?code:x[i+u-v]);
        p[i+1]=p[i]+k.step(w[i],t);
    }
    int a=bound(w.data(),y,n,1,k,t,m);
    assert(a==compare(w.data(),y,n,1,p,m));
    return a==n;
}
void plants(){
    ifstream f(dir+"plants");
    string lang;
    char t;
    int m,n,j,i,num=0;
    while(f>>lang>>t>>m>>n>>j>>i){
        auto& k=d.books[lang=="FI"];
        Wire x,y;
        Data::read(f,x.data(),n); Data::read(f,y.data(),n);
        if(j!=n)continue;
        for(int op=0;op<3;++op){
            int u=op!=0,v=op!=2;
            for(int s:{0,n/2,n-v}){
                B z[137];
                for(int h=0;h<n+u-v;++h)
                    z[h]=h<s?x[h]:(h<s+u?k.size:x[h+v-u]);
                int L=bound(z,y.data(),min(n,n+u-v),1,k,t,m);
                int R=bound(z+n+u-v-1,y.data()+n-1,min(n,n+u-v),-1,k,t,m);
                assert(s<=L&&s>=n-v-R);
                assert(verify(z,y.data(),n,s,u,v,v?x[s]:-1,k,t,m));
                ++num;
            }
        }
    }
    assert(num==432);
}
int main(){
    elapsed();
    for(auto& k:d.books){
        k.vowel[k.size]=1;k.vowel[k.size+1]=0;
    }
    plants();
    ofstream s(out+"one.csv"),w(out+"one-hits.csv");
    s<<"lang,t,m,panel,op,starts,splits,possible,checked,exact,first_possible_runo\n";
    w<<"lang,t,m,panel,op,runo,start,position,code\n";
    for(auto& k:d.books)for(char t:string("VCA"))for(int m=2;m<=9;++m){
        for(int b=0;b<9;++b){
            auto y=d.wire[0][b].data();
            int n=d.len[b];
            long long starts[3]={},possible[3]={},checked[3]={},found[3]={};
            int first[3]={};
            for(int r=0;r<50;++r){
                auto& z=k.runs[r];
                int L=int(z.size());
                vector<int> p(L+1),left(L+1),right(L+1);
                for(int i=0;i<L;++i)p[i+1]=p[i]+k.step(z[i],t);
                for(int i=0;i<=L-n+1;++i){
                    int len=min(n,L-i);
                    left[i]=bound(z.data()+i,y,len,1,k,t,m);
                    assert(left[i]==compare(z.data()+i,y,len,1,p.data()+i,m));
                }
                for(int i=n-1;i<=L;++i){
                    int len=min(n,i);
                    right[i]=bound(z.data()+i-1,y+n-1,len,-1,k,t,m);
                    assert(right[i]==compare(z.data()+i-1,y+n-1,len,-1,p.data()+i-1,m));
                }
                for(int op=0;op<3;++op){
                    int u=op!=0,v=op!=2,len=n+u-v;
                    starts[op]+=L-len+1;
                    for(int i=0;i+len<=L;++i){
                        int lo=max(0,n-v-right[i+len]),hi=min(n-v,left[i]);
                        for(int j=lo;j<=hi;++j){
                            ++possible[op];
                            if(!first[op])first[op]=r+1;
                            for(int c=v?0:-1;c<(v?k.size+2:0);++c){
                                if(op==1&&c==z[i+j])continue;
                                ++checked[op];
                                if(verify(z.data()+i,y,n,j,u,v,c,k,t,m)){
                                    ++found[op];
                                    w<<k.lang<<","<<t<<","<<m<<","<<b<<","<<"ISD"[op]<<","<<r+1<<","<<i<<","<<j<<","<<c<<"\n";
                                }
                            }
                        }
                    }
                }
            }
            for(int h=0;h<3;++h)
                s<<k.lang<<","<<t<<","<<m<<","<<b<<","<<"ISD"[h]<<","<<starts[h]<<","<<starts[h]*(n+(h==2))<<","<<possible[h]<<","<<checked[h]<<","<<found[h]<<","<<first[h]<<endl;
        }
        cout<<k.lang<<" "<<t<<" "<<m<<" "<<elapsed()<<endl;
    }
}
