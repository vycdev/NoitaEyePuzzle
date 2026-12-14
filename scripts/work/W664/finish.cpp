// Complete a repeated-cell projection. Unknown cells are all singletons,
// and their positions must use distinct ranks absent from the projection.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
struct Completion {
    int a,n,m,w[161],fixed[31],ids[31],ix[31],next[32],first,last,best[2];
    bool disjoint,blocked[83],seen[83];
    int lo[31],hi[31],owner[83];
    string text;
    unsigned flags;
    struct Example {unsigned path;int pos[31];} ex[2];
    bool flag(int h) const {return (flags>>h)&1;}
    bool augment(int j) {
        for(int p=lo[j];p<hi[j];++p) {
            int r=w[p];
            if(blocked[r] || seen[r]) continue;
            seen[r]=true;
            if(owner[r]<0 || augment(owner[r])) {
                owner[r]=j;ix[j]=p;
                return true;
            }
        }
        return false;
    }
    void save(int t,unsigned path){
        if(ix[0]>best[t]) {
            best[t]=ix[0];ex[t].path=path;
            copy(ix,ix+n,ex[t].pos);
        }
    }
    void check(unsigned path) {
        // Unflagged H occurs >=2 times. Thus the leading run of
        // singleton tokens, if present, consists only of English T.
        assert(fixed[ids[n-1]]==last);
        assert(fixed[ids[0]] || fixed[ids[1]]);
        for(int j=0;j<n;++j) ix[j]=fixed[ids[j]];
        for(int j=n-2;j>=0;--j) if(!ix[j]) ix[j]=ix[j+1]-1;
        save(0,path);
        if(!disjoint || ix[0]<=best[1]) return;
        fill(owner,owner+83,-1);
        for(int i=0;i<n;++i) if(!fixed[ids[i]]) {
            int j=i+1;
            while(!fixed[ids[j]]) ++j;
            for(int k=i;k<j;++k) {
                lo[k]=i?ix[i-1]+1:1;
                hi[k]=ix[j];
                if(k) {
                    fill(seen,seen+83,false);
                    if(!augment(k)) return;
                }
            }
            i=j-1;
        }
        if(!fixed[ids[0]]) {
            // Reserve the largest extendible starting position.
            for(ix[0]=first-1;ix[0]>best[1];--ix[0]) {
                int r=w[ix[0]];
                if(blocked[r]) continue;
                fill(seen,seen+83,false);
                seen[r]=true;
                if(owner[r]<0 || augment(owner[r])) break;
            }
            if(ix[0]<=best[1]) return;
        }
        for(int i=0;i<n;++i) if(!fixed[ids[i]]) {
            int j=i+1;
            while(!fixed[ids[j]]) ++j;
            sort(ix+i,ix+j);i=j-1;
        }
        save(1,path);
    }
    void visit(int i,int j,int h,int pos,int left,unsigned path) {
        int p=i+j;
        if(best[0]==first && (!disjoint || best[1]==first)) return;
        if(p==n) {check(path);return;}
        for(int l=0;l<=1;++l) {
            if(l?j==n-a:i==a) continue;
            int k=l?a+j:i;
            if(flag(k)!=(p>0 && text[k]==text[h] && !flag(h))) continue;
            int z=fixed[k],b=left;
            if(z) {
                if(z!=next[left] || z<=pos) continue;
                ++b;
            } else {
                z=pos+1;
                if(z>=next[left]) continue;
            }
            ids[p]=k;
            visit(i+1-l,j+l,k,z,b,path|(unsigned(l)<<p));
        }
    }
    void run() {
        fill(blocked,blocked+83,false);
        int group[83];fill(group,group+83,-1);
        int k=0;
        disjoint=true;
        for(int j=0;j<n;++j) {
            int p;cin>>p;fixed[j]=p;
            if(p) {
                next[k++]=p;blocked[w[p]]=true;
                int t=text[j]+100*flag(j);
                if(group[w[p]]>=0 && group[w[p]]!=t) disjoint=false;
                group[w[p]]=t;
            }
        }
        assert(k);
        sort(next,next+k);
        first=next[0];last=next[k-1];next[k]=m+1;
        best[0]=best[1]=0;
        visit(0,0,-1,0,0,0);
        assert(best[0]);
        for(int t=0;t<2;++t) {
            cout<<best[t]<<' ';
            if(best[t]) {
                cout<<ex[t].path<<' ';
                for(int j=0;j<n;++j) cout<<ex[t].pos[j]<<' ';
            }
        }
        cout<<'\n';
    }
};
#ifndef W664_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x,y;int m,num;
    while(cin>>x>>y>>m>>num) {
        Completion c;c.a=x.size();c.n=x.size()+y.size();c.m=m;c.text=x+y;
        for(int i=1;i<=m;++i) cin>>c.w[i];
        while(num--) {
            cin>>c.flags;
            c.run();
        }
    }
}
#endif
