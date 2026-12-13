#include "base.hpp"
using Pair=pair<int,int>;
int f(int n,int d){return min({4,n,2+d});}
Pair direct(const V &v){
    int c[32]={},d[32]={},u=0,w=0;
    for(int x:v)c[x]++;
    for(int i=1;i<int(v.size());i++)if(v[i-1]==v[i]){d[v[i]]++;i++;}
    for(int i=0;i<32;i++){u+=f(c[i],d[i]);w+=min(c[i],4);}
    return {u,w};
}
long tests=0;
void tiny(V &v){
    auto values=direct(v);int u=values.first,w=values.second;
    auto check=[&](V x,int gain){
        auto [a,b]=direct(x);
        assert(a<=u+1 && b<=w+gain);
        tests++;
    };
    for(int i=0;i<=int(v.size());i++){
        if(i<int(v.size())){
            V t=v;t.erase(t.begin()+i);check(t,0);
        }
        for(B x=0;x<4;x++){
            V t=v;t.insert(t.begin()+i,x);check(t,1);
            if(i<int(v.size())){t=v;t[i]=x;check(t,1);}
        }
    }
    if(v.size()<8)for(B x=0;x<3;x++){v.push_back(x);tiny(v);v.pop_back();}
}
constexpr int L=270;
int main(){
    V s;tiny(s);
    Book b(0);
    int U[L+1]={},W[L+1]={},replay[L+1]={},wide[L+1]={};
    for(auto &run:b.runs){
        V v=run[0];for(B &c:v)c%=32;
        int n=v.size();
        for(int p=0;p<n;p++){
            int c[20]={},d[20]={},u=0,w=0,len=0;
            for(int j=p;j<min(n,p+L);j++){
                B x=v[j];
                if(j==p || x!=v[j-1])len=0;
                u-=f(c[x],d[x]);
                d[x]+=(++len%2==0);
                w+=++c[x]<=4;
                u+=f(c[x],d[x]);
                int k=j-p+1;U[k]=max(U[k],u);W[k]=max(W[k],w);
            }
        }
        // Independent scan. For each start, at which endpoint is each
        // class attainable? First and second occurrences, then the later
        // of third occurrence and first pair, fourth and second pair.
        int next[20][4],pairs[20][2],skip[20];
        for(int x=0;x<20;x++){
            fill_n(next[x],4,n);
            fill_n(pairs[x],2,n);
            skip[x]=n;
        }
        for(int p=n-1;p>=0;p--){
            B x=v[p];
            for(int j=3;j>0;j--)next[x][j]=next[x][j-1];
            next[x][0]=p;
            int prev=pairs[x][0];
            if(p+1<n && v[p+1]==x){
                pairs[x][1]=skip[x];pairs[x][0]=p+1;
            }
            skip[x]=prev;
            int a[L+1]={},h[L+1]={},u=0,w=0;
            for(int z=0;z<20;z++)for(int j=0;j<4;j++){
                int t=next[z][j];
                if(t<p+L)h[t-p+1]++;
                if(j>=2)t=max(t,pairs[z][j-2]);
                if(t<p+L)a[t-p+1]++;
            }
            for(int k=1;k<=min(L,n-p);k++){
                u+=a[k];w+=h[k];
                replay[k]=max(replay[k],u);wide[k]=max(wide[k],w);
            }
        }
    }
    ofstream out(O+"widths.tsv");
    out<<"width\tcapacity\tcappedCount\n";
    for(int i=1;i<=L;i++){
        assert(U[i]==replay[i] && W[i]==wide[i]);
        out<<i<<'\t'<<U[i]<<'\t'<<W[i]<<'\n';
    }
    cout<<"singleEdits "<<tests<<endl;
    cout<<"length distinct lowerBound firstWidth lastWidth"<<endl;
    for(auto &x:eyes()){
        V z=x;sort(z.begin(),z.end());
        int D=unique(z.begin(),z.end())-z.begin(),k=x.size();
        int best=k,first=0,last=0;
        for(int m=1;m<=L;m++){
            // At least max(0,m-k) deletions, which cannot raise W.
            int e=max({abs(k-m),D-U[m]-1,D-W[m]+max(0,m-k)});
            if(e<best){best=e;first=m;}
            if(e==best)last=m;
        }
        assert(best<k && L+1-k>best);
        cout<<k<<" "<<D<<" "<<best<<" "<<first<<" "<<last<<endl;
    }
    cout<<"seconds "<<elapsed()<<endl;
}
