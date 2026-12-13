// Compare the full set of possible letter histograms without saving the texts.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;
using Hist=array<int,20>;
int main(){
    vector<vector<int>> runs(50);
    for(auto &r:runs) {
        int n; cin>>n;
        r.resize(n);
        for(int &x:r) cin>>x;
    }
    int mode;
    while(cin>>mode) {
        int n; cin>>n;
        Hist target{},best{},audit{};
        if(mode) for(int &x:target) cin>>x;
        int minimum=n+1,where=-1,offset=-1,total=0,ties=0;
        for(int j=0;j<50;j++) {
            const auto &r=runs[j];
            int L=r.size();
            assert(L>=n);
            vector<Hist> pre(L+1);
            for(int i=0;i<L;i++) {
                pre[i+1]=pre[i];
                pre[i+1][r[i]]++;
            }
            Hist h{};
            for(int i=0;i<L;i++) {
                h[r[i]]++;
                if(i>=n) h[r[i-n]]--;
                if(i+1<n) continue;
                total++;
                if(!mode){
                    int sum=0;
                    for(int t=0;t<20;t++) best[t]=max(best[t],sum+=h[t]);
                } else {
                    int diff=0,common=0;
                    for(int t=0;t<20;t++) {
                        diff+=abs(target[t]-h[t]);
                        common+=min(target[t],pre[i+1][t]-pre[i+1-n][t]);
                    }
                    assert(diff==2*(n-common));
                    if(diff/2<minimum) {
                        minimum=diff/2;
                        where=j+1; offset=i+1-n;
                        ties=0;
                        best=h;
                    }
                    ties+=diff/2==minimum;
                }
            }
            if(!mode){
                for(int t=0;t<20;t++) {
                    vector<int> pos;
                    int first=0;
                    for(int i=0;i<L;i++) if(r[i]<=t) {
                        pos.push_back(i);
                        while(i-pos[first]>=n) first++;
                        audit[t]=max(audit[t],int(pos.size())-first);
                    }
                }
            }
        }
        if(!mode) assert(best==audit);
        cout<<total<<" "<<minimum<<" "<<where<<" "<<offset<<" "<<ties;
        for(int x:best) cout<<" "<<x;
        cout<<"\n";
    }
}
