// Exact distance from a one-coordinate error, fixed head and arbitrary remaining input.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=83*83, INF=9999;
int chart[83][82], lens[]={98,102,117,101,136,123,118,119,113};
vector<int> gaps[82][165];
vector<int> candidates[82];
struct Track {
    vector<int> on;
    int dist[N];
    Track(){fill_n(dist,N,INF);}
    void clear(){
        for(int p:on) dist[p]=INF;
        on.clear();
    }
    void add(int p,int cost){
        if(dist[p]==INF) on.push_back(p);
        if(dist[p]>cost) dist[p]=cost;
    }
};
void setup(){
    for(int p=0;p<83;p++) for(int y=0;y<83;y++) if(y!=p)
        chart[p][y-(y>p)]=y;
    for(int d=0;d<82;d++){
        bool possible[165][165]={};
        bool valid[N]={};
        for(int p=0;p<83;p++) for(int q=0;q<83;q++) for(int i=0;i<82;i++){
            int x=chart[p][i],y=chart[q][(i+d)%82];
            possible[q-p+82][y-x+82]=true;
            valid[83*x+y]=true;
        }
        for(int g=0;g<165;g++) for(int h=0;h<165;h++)
            if(possible[g][h]) gaps[d][g].push_back(h);
        for(int i=0;i<N;i++) if(valid[i]) candidates[d].push_back(i);
    }
}
int reverse_cost(const int* delta,int n){
    // Solve backward using a deletion list. Candidate states depend only on
    // the incoming delta, even when the previous pair is unreachable.
    array<int,N> a,b;
    a.fill(0);
    int *next=a.data(),*cur=b.data();
    for(int j=n-1;j>=1;j--){
        for(int v:(j==1?vector<int>{66*84}:candidates[delta[j-1]])){
            int best=INF;
            for(int t=0;t<82;t++){
                int x=chart[v/83][t],y=chart[v%83][(t+delta[j])%82];
                best=min(best,next[x*83+y]+(x!=y));
            }
            cur[v]=best;
        }
        swap(next,cur);
    }
    return next[66*84];
}
int main(){
    setup();
    int loose=0;
    Track tracks[2], relaxed[2];
    for(int a=1;a<=8;a++) for(int b=1;b<=8;b++)
    for(int coord=0;coord<2;coord++) for(int d=1;d<=41;d++){
        int r=coord?0:d, s=coord?d:0, dif[137], dif2[137];
        for(int i=1;i<=135;i+=2){
            r=(r+a*s)%82;
            s=(s+b*r)%82;
            dif[i]=r; dif[i+1]=s;
        }
        int x=coord?0:d,y=coord?d:0;
        for(int i=1;i<=135;i+=2){
            dif2[i]=(x+a*y)%82;
            dif2[i+1]=(b*x+(1+a*b)*y)%82;
            x=dif2[i]; y=dif2[i+1];
            assert(x==dif[i] && y==dif[i+1]);
        }
        tracks[0].clear(); relaxed[0].clear();
        tracks[0].add(66*84,0); relaxed[0].add(82,0);
        int cost[136],lower[136];
        for(int i=1;i<=135;i++){
            auto &old=tracks[1-i%2],&now=tracks[i%2];
            now.clear();
            int delta=dif[i];
            for(int v:old.on){
                int p=v/83,q=v%83;
                for(int t=0;t<82;t++){
                    int t2=t+delta;
                    t2-=82*(t2>=82);
                    int l=t+(t>=p),h=t2+(t2>=q);
                    now.add(l*83+h,old.dist[v]+(l!=h));
                }
            }
            auto &prev=relaxed[1-i%2],&next=relaxed[i%2];
            next.clear();
            for(int g:prev.on) for(int h:gaps[dif2[i]][g])
                next.add(h,prev.dist[g]+(h!=82));
            cost[i]=lower[i]=INF;
            for(int v:now.on) cost[i]=min(cost[i],now.dist[v]);
            for(int v:next.on) lower[i]=min(lower[i],next.dist[v]);
        }
        cout<<a<<" "<<b<<" "<<coord<<" "<<d;
        for(int n:lens){
            assert(lower[n-1]<=cost[n-1]);
            if(lower[n-1]<cost[n-1]){
                loose++;
                assert(reverse_cost(dif2,n)==cost[n-1]);
            }
            cout<<" "<<cost[n-1]<<" "<<lower[n-1];
        }
        cout<<"\n";
    }
    cerr<<"loose "<<loose<<" CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
