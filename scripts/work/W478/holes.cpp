// Count omitted shapes up to translation. No shifts are selected or stored as keys.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using B=unsigned __int128;
using Clock=chrono::steady_clock;
constexpr B one=1;
int n,nb;
B mask;
int low(B a){return (uint64_t)a ? __builtin_ctzll(a) : 64+__builtin_ctzll(a>>64);}
int size_of(B a){return __builtin_popcountll(a)+__builtin_popcountll(a>>64);}
B rev(B a,int d){return (a>>d)|((a<<(n-d))&mask);}
B possible[85][32],accept[85][32];
long long levels[85];
long long visited;
Clock::time_point start;
double elapsed(){return chrono::duration<double>(Clock::now()-start).count();}
void tick(){
    if((++visited & 32767)==0 && elapsed()>119.95) throw 1;
}

// Primary DFS keeps translations for each phase consistent across additions.
// Choose the smallest integer rotation. Its closing gap is a largest gap.
// Removing its highest bit strictly increases this gap, so every prefix is canonical.
void dfs(B s,int k,int last,int gap){
    tick();
    levels[k]++;
    for(int y=last+1;y<=n-gap && y<=(n+last)/2;y++){
        int nextgap=max(gap,y-last);
        int b=0;
        for(;b<nb;b++){
            possible[k+1][b]=possible[k][b]&accept[y][b];
            if(!possible[k+1][b]) break;
        }
        if(b<nb) continue;
        B added=s|(one<<y);
        if(n-y==nextgap){
            bool smaller=false;
            for(B z=added-1;z;z&=z-1)
                if(rev(added,low(z))<added){smaller=true;break;}
            if(smaller) continue;
        }
        dfs(added,k+1,y,nextgap);
    }
}

// Second route enumerates next points inside translated copies of the
// smallest complement, then intersects the extension sets of the others.
// Compute each feasible anchor from scratch by testing membership of
// the whole subset. Canonicalization uses the sequence of cyclic gaps.
B copies[32][85],holes[32];
int pos[85];
bool canonical(int k){
    int gaps[85];
    gaps[0]=n-pos[k-1];
    for(int i=1;i<k;i++) gaps[i]=pos[k-i]-pos[k-i-1];
    for(int j=1;j<k;j++){
        for(int i=0;i<k;i++){
            int b=gaps[(i+j)%k];
            if(gaps[i]!=b){
                if(gaps[i]<b) return false;
                break;
            }
        }
    }
    return true;
}
void replay(B s,int k){
    tick();
    levels[k]++;
    B choices=mask&(~B(0)<<(pos[k-1]+1));
    int maxgap=1;
    for(int i=1;i<k;i++) maxgap=max(maxgap,pos[i]-pos[i-1]);
    choices&=(one<<(n-maxgap+1))-1;
    choices&=(one<<((n+pos[k-1])/2+1))-1;
    for(int b=0;b<nb && choices;b++){
        B ok=0;
        for(B z=holes[b];z;z&=z-1){
            B t=copies[b][low(z)];
            if(!(s&~t)){
                ok|=t;
                if(!(choices&~ok)) break;
            }
        }
        choices&=ok;
    }
    while(choices){
        int y=low(choices);
        choices&=choices-1;
        pos[k]=y;
        if(canonical(k+1)) replay(s|(one<<y),k+1);
    }
}
int main(int argc,char** argv){
    while(cin>>n>>nb){
        assert(n>1 && n<=83 && nb>0 && nb<=32);
        mask=(one<<n)-1;
        for(int b=0;b<nb;b++){
            string line; cin>>line;assert(line.size()==n);
            holes[b]=0;
            for(int j=0;j<n;j++) if(line[j]=='0') holes[b]|=one<<j;
        }
        stable_sort(holes,holes+nb,[](B a,B b){return size_of(a)<size_of(b);});
        for(int b=0;b<nb;b++){
            possible[1][b]=holes[b];
            for(int j=0;j<n;j++){
                accept[j][b]=rev(holes[b],j);
                B c=0;
                for(int d=0;d<n;d++) if(holes[b]&(one<<d)) c|=one<<((d+n-j)%n);
                copies[b][j]=c;
            }
        }
        visited=0; fill(levels,levels+85,0);start=Clock::now();
        try{
            if(holes[0]){
                if(argc>1) replay(1,1);
                else dfs(1,1,0,1);
            }
            int i=1;
            for(;levels[i];i++) cout<<levels[i]<<" ";
            cout<<0<<" ";
        }catch(int){ cout<<"-1 "; }
        cout<<elapsed()<<endl;
    }
}
