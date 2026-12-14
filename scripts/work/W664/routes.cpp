// Count exact and equality-only interleavings. Mode 2 tests tagged runs.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
#include <cstdint>
using namespace std;
using Count = int64_t;
Count choose[32][32];
struct Test {
    string track[2];
    int mode, n, w[31], target[104], use[83]{}, label[31];
    Count f=0, b=0, exact=0, rexact=0, account=0, reverse_account=0;
    int longest=-1;
    unsigned witness=0;
    vector<pair<unsigned,bool>> fw,bw;

    void forward(int a,int c,int prev,int parity,bool ok,unsigned path) {
        int j=a+c;
        if(j>longest) { longest=j; witness=path; }
        if(j==n) {
            ++account; ++f; exact+=ok;
            fw.emplace_back(path,ok);
            return;
        }
        for(int l=0;l<=1;l++) {
            size_t k=l?c:a;
            if(k==track[l].size()) continue;
            int x=track[l][k]-'A';
            int run=x+(mode==2?26*l:0);
            int bit=run==prev?1-parity:0;
            int t=2*(x+(mode?26*l:0))+bit;
            int h=a+1-l;
            if(target[t]>=0 && target[t]!=w[j]) {
                account+=choose[n-j-1][track[0].size()-h];
                continue;
            }
            bool fresh=target[t]<0;
            bool next=ok && (!fresh || !use[w[j]]);
            if(fresh) { target[t]=w[j]; ++use[w[j]]; }
            forward(h,c+l,run,bit,next,path|(unsigned(l)<<j));
            if(fresh) { target[t]=-1; --use[w[j]]; }
        }
    }

    // Removing symbols at the right cannot determine their flags until
    // we see the left boundary of their whole run. Finalize only then.
    bool close_run(int start,int end,bool &ok) {
        for(int i=end-1;i>=start;--i) {
            label[i]=(label[i]%100)+100*((i-start)%2);
            for(int j=i+1;j<n;++j) {
                if(label[i]==label[j]) {
                    if(w[i]!=w[j]) return false;
                } else if(w[i]==w[j]) ok=false;
            }
        }
        return true;
    }
    void backward(int a,int c,int end,bool ok,unsigned path) {
        int j=a+c;
        if(!j) {
            ++reverse_account;
            if(close_run(0,end,ok)) { ++b; rexact+=ok; bw.emplace_back(path,ok); }
            return;
        }
        for(int l=1;l>=0;--l) {
            int k=l?c:a;
            if(!k) continue;
            int sym=track[l][k-1]-'A'+(mode?30*l:0);
            int next=end;
            bool exact_now=ok;
            if(j<n && sym%(mode==2?100:30)!=(label[j]%100)%(mode==2?100:30)) {
                if(!close_run(j,end,exact_now)) {
                    reverse_account+=choose[j-1][a-(l==0)];
                    continue;
                }
                next=j;
            }
            label[j-1]=sym;
            backward(a-(l==0),c-l,next,exact_now,path|(unsigned(l)<<(j-1)));
        }
    }
    void solve() {
        n=track[0].size()+track[1].size();
        for(int j=0;j<n;++j) cin>>w[j];
        fill(target,target+104,-1);
        forward(0,0,-1,0,true,0);
        backward(track[0].size(),track[1].size(),n,true,0);
        sort(fw.begin(),fw.end()); sort(bw.begin(),bw.end());
        assert(f==b && exact==rexact && fw==bw);
        assert(account==choose[n][track[0].size()] && reverse_account==account);
        cout<<longest<<' '<<witness<<' '<<f<<' '<<exact;
        for(auto hit:fw) cout<<' '<<hit.first<<' '<<hit.second;
        cout<<'\n';
    }
};
int main(){
    for(int i=0;i<32;++i) {
        choose[i][0]=1;
        for(int j=1;j<=i;++j) choose[i][j]=choose[i-1][j-1]+choose[i-1][j];
    }
    for(;;) {
        Test t;
        if(!(cin>>t.mode>>t.track[0]>>t.track[1])) break;
        t.solve();
    }
}
