#include "common.hpp"
using B=unsigned char;
struct Grid{
    V x,y;
    int L,n,N;
    vector<B> costs,clean;
    Grid(V a,V b):x(move(a)),y(move(b)),L(x.size()),n(y.size()),N(n+1),costs((L+1)*N),clean(costs.size()){}
    // First phase is computed on the fly, starting either plain or marked.
    template<bool letters> int stretch(int i,int j,int flip){
        int l=min(L-i,n-j),prev=-1;
        B a[128]={},b[83]={};
        if(flip)prev=x[i];
        for(int k=0;k<l;k++){
            int t=x[i+k],g=y[j+k];
            if(letters&&t<8&&prev==t)t+=60;
            prev=t;
            if(b[g]&&b[g]!=t+1)return k;
            b[g]=t+1;
            if(!letters||x[i+k]<8){
                if(a[t]&&a[t]!=g+1)return k;
                a[t]=g+1;
            }
        }
        return l;
    }
    template<bool letters> int backward(){
        // cost at i,j if the next step must be an edit, free source suffix.
        int best=n;
        for(int i=L;i>=0;i--){
            for(int j=n;j>=0;j--){
                int t=i*N+j;
                int e=j==n?0:n-j;
                if(i<L&&j<n)e=1+min({int(clean[t+N]),int(clean[t+1]),int(clean[t+N+1])});
                costs[t]=e;
                int l=stretch<letters>(i,j,0);
                if(letters&&i<L&&x[i]<8)l=max(l,stretch<letters>(i,j,1));
                // Minimum over all possible first-edit vertices.
                for(int k=1;k<=l;k++)e=min(e,int(costs[t+k*(N+1)]));
                clean[t]=e;
            }
            best=min(best,int(clean[i*N]));
        }
        return best;
    }
    // Alternate route. Keep global run parity, toggle only the initial run.
    V normal,runEnd;
    template<bool letters> bool valid(int i,int j,int length){
        int allowed=3;
        for(int a=length-1;a>0;a--)for(int b=a-1;b>=0;b--){
            bool same=y[j+a]==y[j+b];
            int u=x[i+a],v=x[i+b];
            if(!letters||u!=v||u<8){
                bool eq=normal[i+a]==normal[i+b];
                if(letters&&u==v&&u<8&&i+b<runEnd[i]&&i+a>=runEnd[i])
                    allowed&=same==eq?1:2;
                else if(eq!=same)return false;
                if(!allowed)return false;
            }
        }
        return true;
    }
    template<bool letters> int forward(bool exhaustive){
        normal=x;runEnd.resize(L);
        for(int i=L-1;i>=0;i--)runEnd[i]=i+1<L&&x[i]==x[i+1]?runEnd[i+1]:i+1;
        if(letters)for(int i=1;i<L;i++)if(x[i]<8&&x[i]==normal[i-1])normal[i]+=60;
        vector<B> last(N),curr(N);
        int best=n;
        for(int i=0;i<=L;i++){
            int row=i*N;
            clean[row]=costs[row]=0;
            for(int j=1;j<=n;j++){
                int t=row+j;
                costs[t]=i?1+min({clean[t-1],clean[t-N],clean[t-N-1]}):j;
                int v=costs[t];
                if(exhaustive){
                    for(int k=1;k<=min(i,j);k++)if(valid<letters>(i-k,j-k,k))
                        v=min(v,int(costs[t-k*(N+1)]));
                }else if(i){
                    int k=last[j-1]+1;
                    while(k>1&&!valid<letters>(i-k,j-k,k))k--;
                    curr[j]=k;
                    // Removing a last aligned pair cannot increase edit cost.
                    assert(costs[t]>=costs[t-N-1]);
                    v=costs[t-k*(N+1)];
                }
                clean[t]=v;
            }
            swap(curr,last);best=min(best,int(clean[row+n]));
        }
        return best;
    }
};
template<bool letters> int solve(const V&z,const V&y,bool tiny=false){
    Grid a(z,y);
    int d=a.backward<letters>();
    assert(a.forward<letters>(false)==d);
    if(tiny)assert(a.forward<letters>(true)==d);
    return d;
}
int main(){
    load();
    for(int a=2;a<128;a++)for(int b=2;b<128;b++){
        V x,y;
        for(int i=a;i>1;i>>=1)x.push_back((i&1)*8);
        for(int i=b;i>1;i>>=1)y.push_back(i&1);
        solve<true>(x,y,true);solve<false>(x,y,true);
    }
    ifstream f(D+"plants");
    for(int t=0;t<48;t++){
        int m,r,a,l,j;f>>m>>r>>a>>l>>j;
        V y(l),d(l),z=encode(book[r],nullptr,m);
        for(int &x:y)f>>x;
        for(int &x:d)f>>x;
        V u(z.begin()+a,z.begin()+a+l);
        assert(!solve<false>(u,y)&&solve<false>(u,d)<=1);
        for(int &x:u)x%=20;
        assert(!solve<true>(u,y)&&solve<true>(u,d)<=1);
    }
    cout<<"tiny/plant checks "<<elapsed()<<endl;
    ofstream out(O+"gaps.tsv");
    out<<"panel runo harmony letters\n";
    for(int p=0;p<9;p++){
        auto &y=wire[0][p];int h=999,b=999;
        for(int r=0;r<50;r++){
            V z=encode(book[r]);int u=solve<false>(z,y);
            for(int &x:z)x%=20;
            int v=solve<true>(z,y);
            out<<p<<' '<<r+1<<' '<<u<<' '<<v<<endl;
            h=min(h,u);b=min(b,v);
        }
        cout<<p<<" "<<h<<" "<<b<<" "<<elapsed()<<endl;
    }
}
