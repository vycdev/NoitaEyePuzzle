// Fast control kernel. All polynomials are low degree first, coefficients 0..82.
#include <vector>
#include <cassert>
#include <algorithm>
#include <array>
using namespace std;
using P=vector<int>;
static const int p=83;
static const auto inv=[](){
    array<int,p> a{};
    a[1]=1;
    for(int i=2;i<p;i++) a[i]=p-p/i*a[p%i]%p;
    return a;
}();

void trim(P& a){while(!a.empty()&&!a.back()) a.pop_back();}
void add(P& a,const P& b,int k,int sign){
    if(a.size()<b.size()+k) a.resize(b.size()+k);
    for(int i=0;i<(int)b.size();i++) a[i+k]=(a[i+k]+p+sign*b[i])%p;
    trim(a);
}
P gcdpoly(P a,P b){
    while(!b.empty()){
        while(a.size()>=b.size()){
            int k=a.size()-b.size(), c=p-a.back()*inv[b.back()]%p;
            for(int i=0;i<(int)b.size();i++) a[k+i]=(a[k+i]+c*b[i])%p;
            trim(a);
        }
        a.swap(b);
    }
    if(!a.empty()){
        int u=inv[a.back()];
        for(auto& c:a)c=c*u%p;
    }
    return a;
}

int val(const P& a,int x){
    int z=0;
    for(auto i=a.rbegin();i!=a.rend();i++)z=(z*x+*i)%p;
    return z;
}
void remove_root(P& a,int x){
    assert(!a.empty());
    while(a.size()>1 && val(a,x)==0){
        for(int i=(int)a.size()-1;i>0;i--)a[i-1]=(a[i-1]+x*a[i])%p;
        a.erase(a.begin());
    }
}

// Return -1 to request Python factorization for unusual cases.
int primary(const vector<P>& a,const vector<int>& gaps,bool free_start){
    P h;
    if(free_start){
        // Common x^n0 is a unit at every admissible factor.
        for(int i=0;i<8;i++)for(int j=i+1;j<8;j++){
            P t;
            add(t,a[i],gaps[j],1);add(t,a[i],0,-1);
            add(t,a[j],gaps[i],-1);add(t,a[j],0,1);
            h=gcdpoly(h,t);
        }
    } else for(auto& t:a) h=gcdpoly(h,t);
    if(h.empty())return -1;
    remove_root(h,0);
    int count=0;
    for(int x=1;x<p && h.size()>1;x++){
        if(val(h,x))continue;
        remove_root(h,x);
        bool ok=true;
        int s=-1;
        for(int i=0;i<8;i++){
            int b=1;
            if(free_start)for(int j=0;j<gaps[i];j++) b=b*x%p;
            b=(b+p-1)%p;
            int y=val(a[i],x);
            if(!b){if(y)ok=false;}
            else if(s<0)s=(p-y)*inv[b]%p;
            else if((y+s*b)%p)ok=false;
        }
        count+=ok;
    }
    return h.size()==1?count:-1;
}

// Independent elimination using descending coefficients, pseudodivision.
// q=s*x^n0*(x-1)=x*A3-A4. R_i=A_i+(1+x+...+x^(gap_i-1))*q.
P reduce_desc(P a,P b){
    auto clean=[](P& t){t.erase(t.begin(),find_if(t.begin(),t.end(),[](int c){return c!=0;}));};
    clean(a);clean(b);
    while(!b.empty()){
        if(a.size()<b.size())a.swap(b);
        if(b.empty())break;
        int x=a[0],y=b[0];
        for(int j=0;j<(int)a.size();j++)
            a[j]=(y*a[j]+(j<(int)b.size()?(p-x)*b[j]:0))%p;
        clean(a);
    }
    return a;
}
int replay(const vector<P>& rows,bool free_start){
    const int n=rows[0].size();
    auto diff=[&](int i,int j){
        int l=(int)rows[i].size()-1-j;
        return ((l>=0?rows[i][l]:0)+p-(j<n?rows[0][n-1-j]:0))%p;
    };
    assert((int)rows[3].size()==n+3 && (int)rows[1].size()==n+4);
    P h;
    bool same=true;
    for(int i=8;i>=1;i--){
        int m=rows[i].size(),sum=0;
        P t(m+3);
        for(int j=0;j<=m+2;j++){
            int z=diff(i,j);
            sum+=z;
            if(free_start){
                for(int k=0;k<m-n && k<=j;k++){
                    if(j>k)z+=diff(3,j-k-1);
                    z-=diff(1,j-k);
                }
            }
            t[m+2-j]=(z%p+p)%p;
        }
        same &= sum%p==0;
        h=reduce_desc(h,t);
    }
    if(h.empty())return -1;
    while(!h.back())h.pop_back();
    int count=same;
    for(int x=1;x<p && h.size()>1;x++){
        bool hit=false;
        while(h.size()>1){
            auto t=h;
            for(size_t j=1;j<t.size();j++)t[j]=(t[j]+x*t[j-1])%p;
            if(t.back())break;
            hit=true;t.pop_back();h.swap(t);
        }
        if(x>1 && hit)count++;
    }
    return h.size()==1?count:-1;
}
extern "C" int screen(const unsigned char* input,int* out){
    vector<int> lengths={98,102,117,101,136,123,118,119,113};
    int j=0;
    for(int cut:{0,1})for(int rev:{0,1}){
        vector<P> rows,a;
        vector<int> gaps;
        auto at=input;
        for(int n:lengths){
            rows.emplace_back(at+cut,at+n);
            if(rev)reverse(rows.back().begin(),rows.back().end());
            at+=n;
        }
        for(int i=1;i<9;i++){
            gaps.push_back(lengths[i]-lengths[0]);
            P t(rows[i].rbegin(),rows[i].rend());
            add(t,P(rows[0].rbegin(),rows[0].rend()),0,-1);
            a.push_back(t);
        }
        for(bool free_start:{false,true}){
            int x=primary(a,gaps,free_start),y=replay(rows,free_start);
            if(x!=y)return j+1;
            out[j++]=x;
        }
    }
    return 0;
}
