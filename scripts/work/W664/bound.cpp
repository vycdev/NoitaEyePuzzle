// Independent lower bound. Form maximal runs from right to left, then
// count ALL shared pairs (including redundant pairs inside triples).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Reverse {
    string track[2];
    int m,mode,limit,n;
    vector<vector<int>> wire;
    vector<int> common[31][31];
    int distinct[800]{},score[800]{},sym[31],name[31],top[200],link[31];
    int64_t leaves=0,candidates=0,improve=0;
    int peak=0,types=0;

    // Max-weight matching by augmenting a maximum-gain alternating path.
    // Zero entries allow unused letters. Verify using a dual certificate.
    int loss(int z) {
        int f[31][31]{},u[31]{},v[31]{},right[31],code[200],rank[83];
        fill(code,code+200,-1);fill(rank,rank+83,-1);fill(right,right+n,-1);
        int a=0,b=0;
        for(int p=0;p<n;++p) {
            int &r=rank[wire[z][p]],&x=code[name[p]];
            if(r<0) r=b++;
            if(x<0) x=a++;
            ++f[x][r];
        }
        assert(a==types && b==distinct[z]);
        int size=max(a,b);
        for(int i=0;i<size;++i) u[i]=*max_element(f[i],f[i]+size);
        for(int i=0;i<size;++i) {
            int slack[31],from[31],back[31];
            bool marked[31]{},seen[31]{};
            fill(slack,slack+size,1000);
            back[i]=-1;
            int x=i;
            for(;;) {
                marked[x]=true;
                int y=-1;
                for(int j=0;j<size;++j) if(!seen[j]) {
                    int s=u[x]+v[j]-f[x][j];
                    if(slack[j]>s) { slack[j]=s; from[j]=x; }
                    if(y<0 || slack[j]<slack[y]) y=j;
                }
                int delta=slack[y];
                for(int j=0;j<size;++j) {
                    if(marked[j]) u[j]-=delta;
                    if(seen[j]) v[j]+=delta;
                    else slack[j]-=delta;
                }
                seen[y]=true;
                if(right[y]<0) {
                    while(y>=0) {
                        right[y]=from[y]; y=back[right[y]];
                    }
                    break;
                }
                x=right[y]; back[x]=y;
            }
        }
        int dual=0,gain=0;
        for(int i=0;i<size;++i) {
            for(int j=0;j<size;++j) assert(u[i]+v[j]>=f[i][j]);
            dual+=u[i]+v[i]; gain+=f[right[i]][i];
        }
        assert(dual==gain);
        return n-gain;
    }

    void push(int start,int end) {
        for(int i=start;i<end;++i) {
            int x=name[i]=sym[i]+((i-start)%2)*80;
            int j=link[i]=top[x];
            types+=(j<0);
            top[x]=i;
            for(;j>=0;j=link[j])
                for(int z:common[min(i,j)][max(i,j)]) peak=max(peak,++score[z]);
        }
    }
    void pop(int start,int end) {
        for(int i=end-1;i>=start;--i) {
            top[name[i]]=link[i]; types-=(link[i]<0);
            for(int j=link[i];j>=0;j=link[j])
                for(int z:common[min(i,j)][max(i,j)]) --score[z];
        }
    }
    void walk(int a,int b,int end) {
        int p=a+b;
        int old=peak;
        if(!p) {
            ++leaves;
            push(0,end);
            if(peak+types>n-limit)
                for(int z=0;z<m;++z) if(score[z]+min(types,distinct[z])>n-limit) {
                    ++candidates; improve+=loss(z)<limit;
                }
            pop(0,end);
            peak=old;
            return;
        }
        for(int l=1;l>=0;--l) {
            int k=l?b:a;
            if(!k) continue;
            sym[p-1]=track[l][k-1]-'A'+(mode?32*l:0);
            int mod=mode==2?80:32;
            bool flush=p<n && sym[p-1]%mod!=sym[p]%mod;
            if(flush) push(p,end);
            walk(a-1+l,b-l,flush?p:end);
            if(flush) pop(p,end);
            peak=old;
        }
    }
    void solve() {
        n=track[0].size()+track[1].size();
        assert(n<=31 && m<=800);
        fill(top,top+200,-1);
        for(int z=0;z<m;++z) {
            vector<int> w(n);
            for(int &x:w) cin>>x;
            for(int i=0;i<n;++i) {
                ++distinct[z];
                bool first=true;
                for(int j=i+1;j<n;++j) if(w[i]==w[j]) {
                    if(first) --distinct[z];
                    first=false;
                    common[i][j].push_back(z);
                }
            }
            wire.push_back(w);
        }
        walk(track[0].size(),track[1].size(),n);
        cout<<improve<<' '<<leaves<<' '<<candidates<<endl;
    }
};
int main(){
    for(;;) {
        Reverse r;
        if(!(cin>>r.m>>r.mode>>r.track[0]>>r.track[1]>>r.limit)) break;
        r.solve();
    }
}
