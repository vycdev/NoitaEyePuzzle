// Punctuation may consume cells without participating in the letter partition.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
U binom[40][40];
struct Problem {
    string track[2];
    int n,tag,interrupt,w[40],target[104],owner[83];
    int raw[40],finalized[40];
    U forward_mass=0,back_mass=0;
    vector<U> fw,bw;

    void forward(int a,int b,int prev,int bit,U path) {
        int p=a+b;
        if(p==n) { fw.push_back(path); ++forward_mass; return; }
        for(int l=0;l<=1;++l) {
            size_t k=l?b:a;
            if(k==track[l].size()) continue;
            int x=track[l][k]-65;
            int i=a+1-l,j=b+l;
            U q=path|(U(l)<<p);
            if(x<0) {
                forward(i,j,interrupt?-1:prev,bit,q);
                continue;
            }
            int flag=x==prev?1-bit:0;
            int t=(x+26*l*tag)*2+flag;
            int r=w[p];
            if(target[t]>=0 ? target[t]!=r : owner[r]>=0) {
                forward_mass+=binom[n-p-1][track[0].size()-i];
                continue;
            }
            bool fresh=target[t]<0;
            if(fresh) { target[t]=r;owner[r]=t; }
            forward(i,j,x,flag,q);
            if(fresh) target[t]=owner[r]=-1;
        }
    }

    // Finalize a contiguous run in the filtered letter stream. Its
    // pending positions need not be adjacent when punctuation is ignored.
    bool close(U pending) {
        int bit=0;
        while(pending) {
            int p=__builtin_ctzll(pending);
            finalized[p]=raw[p]+100*bit;
            bit^=1;
            pending&=pending-1;
        }
        return true;
    }
    bool check(U mask) {
        close(mask);
        while(mask) {
            int i=__builtin_ctzll(mask);
            for(int j=i+1;j<n;++j) if(raw[j]>=0 &&
                ((w[i]==w[j])!=(finalized[i]==finalized[j]))) return false;
            mask&=mask-1;
        }
        return true;
    }
    void back(int a,int b,U pending,int right,U path) {
        int p=a+b;
        if(!p) {
            ++back_mass;
            if(check(pending)) bw.push_back(path);
            return;
        }
        for(int l=1;l>=0;--l) {
            int k=l?b:a;
            if(k==0) continue;
            int x=track[l][k-1]-65;
            raw[p-1]=x<0?-1:x+tag*l*32;
            bool boundary=x<0?interrupt:x!=right;
            if(boundary && !check(pending)) {
                back_mass+=binom[p-1][a-1+l];
                continue;
            }
            U mask=boundary?0:pending;
            if(x>=0) mask|=U(1)<<(p-1);
            back(a-1+l,b-l,mask,x<0 && !interrupt?right:x,path|(U(l)<<(p-1)));
        }
    }
    void run() {
        n=track[0].size()+track[1].size();
        assert(n<40);
        for(int i=0;i<n;++i) cin>>w[i];
        fill(target,target+104,-1);fill(owner,owner+83,-1);
        forward(0,0,-1,0,0);
        back(track[0].size(),track[1].size(),0,-1,0);
        assert(forward_mass==binom[n][track[0].size()] && back_mass==forward_mass);
        sort(fw.begin(),fw.end());sort(bw.begin(),bw.end());
        assert(fw==bw);
        for(auto q:fw) cout<<q<<' ';
        cout<<'\n';
    }
};
int main(){
    for(int i=0;i<40;++i) {
        binom[i][0]=1;
        for(int j=1;j<=i;++j) binom[i][j]=binom[i-1][j-1]+binom[i-1][j];
    }
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Problem z;
        if(!(cin>>z.track[0]>>z.track[1]>>z.tag>>z.interrupt)) break;
        z.run();
    }
}
