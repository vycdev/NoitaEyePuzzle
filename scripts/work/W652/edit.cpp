// For each excerpt use n+d letters. d=-1 inserts a wildcard, 0 erases a
// letter, +1 drops a source letter. In d=0 slot n denotes no edit.
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using B=bitset<160>;
B lt[161];
int main(){
    for(int i=1;i<=160;i++)(lt[i]=lt[i-1]).set(i-1);
    int panel,n,nr;
    while(cin>>panel>>n>>nr){
        assert(n<159);
        vector<int>x(n+1);
        for(int&u:x)cin>>u;
        vector<pair<int,int>> rules;
        for(int j=1;j<n;j++)for(int i=0;i<j;i++)
            if((x[i]==x[j])!=(x[i+1]==x[j+1]))rules.emplace_back(i,j);
        while(nr--){
            string s;int run;
            cin>>run>>s;
            for(int d=-1;d<=1;d++)for(int a=0;a+n+d<=(int)s.size();a++){
                const char* z=s.data()+a;
                const int end=n+(d>=0);
                B allowed=lt[end];
                // For edit q, source index i when i<q, i+d when
                // i>q or when i=q and d=1. Otherwise wildcard.
                for(auto [i,j]:rules){
                    if(j<n+d && z[i]==z[j])allowed&=lt[j+1];
                    if(i+d>=0 && z[i+d]==z[j+d])allowed&=~lt[i+(d==1)];
                    if(z[i]==z[j+d])allowed&=lt[i+1]|~lt[j+(d==1)];
                    if(allowed.none())break;
                }
                // Independent direct scan. A fixed conflicting pair persists
                // until q reaches its next endpoint. Skip only that interval.
                B replay;
                for(int q=0;q<end;){
                    int next=q;
                    for(auto [i,j]:rules){
                        if(d!=1 && (i==q||j==q))continue;
                        int left=i+(i<q?0:d),right=j+(j<q?0:d);
                        if(z[left]!=z[right])continue;
                        next=i>=q?i+(d==1):j>=q?j+(d==1):end;
                        assert(next>q);
                        break;
                    }
                    if(next==q)replay.set(q++);
                    else q=next;
                }
                if(replay!=allowed){cerr<<panel<<" "<<run<<" "<<a<<" "<<d<<" "<<n<<endl<<replay<<endl<<allowed<<endl;return 1;}
                for(int q=0;allowed.any();q++)if(allowed.test(q)){
                    cout<<panel<<" "<<run<<" "<<a<<" "<<d<<" "<<q<<"\n";
                    allowed.reset(q);
                }
            }
        }
    }
}
