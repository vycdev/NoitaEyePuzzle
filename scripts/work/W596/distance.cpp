// Contiguous placement bounds, exact matching with dual certificates.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Metrics=array<int,3>;
constexpr int M=84;
struct Graph {
    int w[27][M]{},rm[27]{},cm[M]{};
    int n=0,m=0;
    int a[51],b[51],len;
    Graph(const string& s,const V& x) {
        len=s.size();
        assert(len==int(x.size()) && len<=50);
        int ri[128]{},ci[M]{};
        for(int i=0;i<len;i++){
            int u=s[i],v=x[i];
            if(!ri[u])ri[u]=++n;
            if(!ci[v])ci[v]=++m;
            a[i]=ri[u]; b[i]=ci[v];
            int t=++w[a[i]][b[i]];
            rm[a[i]]=max(rm[a[i]],t);
            cm[b[i]]=max(cm[b[i]],t);
        }
        m=max(m,n);
    }

    Metrics solve(array<string,3>& kept) {
        int f=0,r=0;
        for(int i=1;i<=n;i++) f+=rm[i];
        for(int j=1;j<=m;j++) r+=cm[j];
        int u[27]{},v[M]{},match[M]{},back[M]{};
        // Maximal nonnegative dual labels. New rows begin at their maximum.
        for(int i=1;i<=n;i++){
            u[i]=rm[i];
            int j=0,slack[M]; fill_n(slack,m+1,999);
            bool seen[M]{};
            match[0]=i;
            do {
                seen[j]=true;
                int h=match[j],step=999,next=0;
                for(int k=1;k<=m;k++) if(!seen[k]){
                    int z=u[h]+v[k]-w[h][k];
                    if(z<slack[k])slack[k]=z,back[k]=j;
                    if(slack[k]<step)step=slack[k],next=k;
                }
                for(int k=0;k<=m;k++){
                    if(seen[k]) u[match[k]]-=step, v[k]+=step;
                    else slack[k]-=step;
                }
                j=next;
            } while(match[j]);
            do {
                int k=back[j];
                match[j]=match[k];
                j=k;
            } while(j);
        }
        int dual=0,primal=0;
        bool used[27]{};
        for(int i=1;i<=n;i++) { assert(u[i]>=0); dual+=u[i]; }
        for(int j=1;j<=m;j++){
            assert(v[j]>=0); dual+=v[j];
            if(match[j]){
                assert(!used[match[j]]);
                used[match[j]]=true;
                primal+=w[match[j]][j];
            }
        }
        for(int k=0;k<len;k++) assert(u[a[k]]+v[b[k]]>=w[a[k]][b[k]]);
        assert(primal==dual && primal<=min(f,r));
        bool seenA[27]{},seenB[M]{};
        int chosenA[27]{},chosenB[M]{};
        for(int k=0;k<len;k++){
            int i=a[k],j=b[k],z=w[i][j];
            if(z==rm[i] && !seenA[i])seenA[i]=true,chosenA[i]=j;
            if(z==cm[j] && !seenB[j])seenB[j]=true,chosenB[j]=i;
            kept[0]+=match[j]==i?'1':'0';
            kept[1]+=chosenA[i]==j?'1':'0';
            kept[2]+=chosenB[j]==i?'1':'0';
        }
        Metrics d={len-primal,len-f,len-r};
        for(int i=0;i<3;i++)assert(count(kept[i].begin(),kept[i].end(),'0')==d[i]);
        return d;
    }
};
struct Totals {
    int hist[3][51]{},best[3]={100,100,100};
    string mask[3];
    array<int,4> coord[3];
    void add(const string& s,const V& x,int p,int i,int q,int j) {
        array<string,3> kept;
        Metrics d=Graph(s,x).solve(kept);
        for(int k=0;k<3;k++){
            hist[k][d[k]]++;
            if(d[k]<best[k]){
                best[k]=d[k]; mask[k]=kept[k];coord[k]={p,i,q,j};
            }
        }
    }
    void report(string key,string phase){
        for(int k=0;k<3;k++){
            cout<<key<<" "<<phase<<" "<<k<<" "<<best[k];
            for(int t:coord[k])cout<<" "<<t;
            cout<<" "<<mask[k];
            for(int i=0;i<=50;i++)if(hist[k][i])cout<<" "<<i<<":"<<hist[k][i];
            cout<<"\n";
        }
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    vector<V> x(9);
    for(auto& row:x) {
        int n;cin>>n;row.resize(n);for(int& c:row)cin>>c;
    }
    string key,a,b;
    int h;
    while(cin>>key>>a>>b>>h){
        Totals A,B,B0,full,train;
        int n=a.size(),m=b.size();
        string s=a+b.substr(h),t=s.substr(0,s.size()-7);
        for(int p=0;p<9;p++){
            auto& y=x[p];
            for(int i=1;i+n<=int(y.size());i++){
                V z(y.begin()+i,y.begin()+i+n);
                A.add(a,z,p,i,-1,-1);
                for(int q=0;q<9;q++){
                    if((p==q)!=(h!=0)) continue;
                    auto& r=x[q];
                    for(int j=h?i+n-h:1;j+m<=int(r.size());j++){
                        z.resize(n);
                        z.insert(z.end(),r.begin()+j+h,r.begin()+j+m);
                        full.add(s,z,p,i,q,j);
                        z.resize(s.size()-7);
                        train.add(t,z,p,i,q,j);
                        if(h)break;
                    }
                }
            }
            for(int i=1;i+m<=int(y.size());i++){
                V z(y.begin()+i,y.begin()+i+m);
                B.add(b,z,p,i,-1,-1);
                z.resize(m-7);
                B0.add(b.substr(0,m-7),z,p,i,-1,-1);
            }
        }
        A.report(key,"A"); B.report(key,"B"); B0.report(key,"B0");
        train.report(key,"train");full.report(key,"full");
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
