// Check every full 135-cell window of a runo in two directions.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main(){
    string key;
    int sign;
    while(cin>>key>>sign){
        int n=key.size(), full=(1<<n)-1;
        // Two subset images suffice for every set of possible readers.
        int next[83][19], lo[83][1024]={}, hi[83][512]={};
        for(int z=0;z<83;z++){
            for(int i=0;i<n;i++){
                int x=(z-sign*(key[i]-64)+83)%83;
                next[z][i]=(i+1+x)%n;
            }
            for(int bits=1;bits<1024;bits++)
                lo[z][bits]=lo[z][bits&(bits-1)]|(1<<next[z][__builtin_ctz(bits)]);
            for(int bits=1;bits<(1<<(n-10));bits++)
                hi[z][bits]=hi[z][bits&(bits-1)]|(1<<next[z][10+__builtin_ctz(bits)]);
        }
        // Pair kernel from the true letter alone, with diagonal absorbing.
        vector<vector<int>> edge(30,vector<int>(n*n));
        for(int x=0;x<30;x++) for(int a=0;a<n;a++) for(int b=0;b<n;b++){
            int other=x+sign*(key[a]-key[b]);
            if(other<0) other+=83;
            if(other>=83) other-=83;
            edge[x][a*n+b]=((a+x+1)%n)*n+(b+other+1)%n;
        }
        for(int runo=0;runo<50;runo++){
            string src;
            cin>>src;
            int len=src.size();
            vector<int> later(n*n), dist(n*n), hist(137);
            int best=136, witness=-1;
            for(int i=0;i<n*n;i++) later[i]=(i%n==i/n)?0:136;
            for(int start=len-1;start>=0;start--){
                auto& map=edge[src[start]-'A'];
                for(int pair=0;pair<n*n;pair++)
                    dist[pair]=min(136,1+later[map[pair]]);
                for(int i=0;i<n;i++) dist[i*n+i]=0;
                later.swap(dist);
                if(len-start<135) continue;
                int expected=*max_element(later.begin(),later.begin()+n);
                int slot=0, set=full, t=0;
                while(t<135 && (set&(set-1))){
                    int x=src[start+t]-'A';
                    int z=(x+sign*(key[slot]-64)+83)%83;
                    slot=(slot+1+x)%n;
                    set=lo[z][set&1023]|hi[z][set>>10];
                    assert(set&(1<<slot));
                    t++;
                }
                if(set&(set-1)) t=136;
                assert(t==expected);
                hist[t]++;
                if(t<=best && t<136) {best=t; witness=start;}
            }
            cout<<witness;
            for(int c:hist) cout<<' '<<c;
            cout<<'\n';
        }
    }
}
