// Reverse path completion. Test Hall inequalities over all subsets of
// the intervening singleton intervals instead of constructing a matching.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
using namespace std;
using Mask=__uint128_t;
struct Run {
    int a,n,m,w[161],p[31],ids[31],order[31],weak,exact;
    string s;
    unsigned f;
    Mask used;
    bool ok;
    bool flag(int k) const {return (f>>k)&1;}
    bool hall(int start) {
        Mask sets[16];int demand[16],h=0,prev=-1;
        for(int i=0;i<n;++i) if(p[ids[i]]) {
            if(i-prev>1) {
                int lo=prev<0?start:p[ids[prev]]+1;
                Mask avail=0;
                for(int j=lo;j<p[ids[i]];++j) avail|=Mask(1)<<w[j];
                sets[h]=avail&~used;
                demand[h++]=i-prev-1;
            }
            prev=i;
        }
        assert(prev==n-1);
        for(int k=1;k<(1<<h);++k) {
            Mask x=0;int d=0;
            for(int j=k;j;j&=j-1) {
                int i=__builtin_ctz(j);
                x|=sets[i];d+=demand[i];
            }
            if(__builtin_popcountll(x)+__builtin_popcountll(x>>64)<d) return false;
        }
        return true;
    }
    void visit(int i,int j,int right,int prev,int rank) {
        int h=i+j;
        if(!h) {
            if(flag(prev)) return;
            weak=max(weak,right);
            if(ok) for(int start=right;start>exact;--start)
                if(hall(start)) {exact=start;break;}
            return;
        }
        for(int l=1;l>=0;--l) {
            if(l?j==0:i==0) continue;
            int k=l?a+j-1:i-1;
            if(prev>=0 && flag(prev)!=(s[prev]==s[k] && !flag(k))) continue;
            int pos=p[k]?p[k]:right-1;
            if(pos<h || pos>=right) continue;
            if(p[k] && order[rank]!=k) continue;
            if(!p[k] && rank>=0 && pos<=p[order[rank]]) continue;
            ids[h-1]=k;
            visit(i-1+l,j-l,pos,k,rank-(p[k]!=0));
        }
    }
    void run() {
        int k=0;
        used=0;ok=true;weak=exact=0;
        for(int i=0;i<n;++i) {
            cin>>p[i];
            if(p[i]) {
                order[k++]=i;
                used|=Mask(1)<<w[p[i]];
                for(int j=0;j<i;++j) if(p[j]) {
                    bool eq=s[i]==s[j] && flag(i)==flag(j);
                    if(eq!=(w[p[i]]==w[p[j]])) ok=false;
                }
            }
        }
        sort(order,order+k,[&](int i,int j){return p[i]<p[j];});
        visit(a,n-a,m+1,-1,k-1);
        assert(weak);
        cout<<weak<<' '<<exact<<'\n';
    }
};
#ifndef W664_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x,y;int m,num;
    while(cin>>x>>y>>m>>num) {
        Run r;r.s=x+y;r.a=x.size();r.n=r.s.size();r.m=m;
        for(int i=1;i<=m;++i) cin>>r.w[i];
        while(num--) {
            cin>>r.f;
            r.run();
        }
    }
}
#endif
