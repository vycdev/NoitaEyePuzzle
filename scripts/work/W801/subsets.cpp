#define W801_CLOCK_ONLY
#include "phase.cpp"

void test(const Matrix& z,const Matrix& pos,int h){
    int fail[N][N]={},at[N][N]={};
    array<Wide,9> per;
    const U full=(one<<N)-1;
    Wide all;
    Deck activity{};
    for(int x=0;x<N;x++)all[x]=full^(one<<x);
    per.fill(all);
    int edges=N*(N-1)/2,used=N;
    int first=h+1;
    for(int t=0;t<h;t++){
        for(int p=0;p<9;p++)if(t<int(z[p].size())){
            int y=z[p][t];
            activity[y]++;
            U candidates=per[p][y];
            for(int j=t-1;j>=0 && z[p][j]!=y;--j)candidates&=~(one<<z[p][j]);
            for(;candidates;candidates&=candidates-1){
                int x=low(candidates);
                if(pos[t][y]<pos[t][x])continue;
                per[p][x]^=one<<y;per[p][y]^=one<<x;
                if(all[x]>>y&1){
                    --edges;all[x]^=one<<y;all[y]^=one<<x;
                    used-=!all[x];used-=!all[y];
                }
            }
        }
        if(edges<45 || used<46)first=min(first,t+1);
    }
    for(int x=0;x<N;x++)for(int y=0;y<x;y++){
        int when=h+1;
        for(int p=0;p<9;p++){
            int last=-1;
            for(int t=0;t<int(z[p].size());t++){
                int v=z[p][t];
                if(v!=x && v!=y)continue;
                if((last<0 || last==v) && pos[t][v]>pos[t][x+y-v]){
                    fail[x][y]|=1<<p;when=min(when,t+1);break;
                }
                last=v;
            }
            assert(bool(fail[x][y]>>p&1)!=bool(per[p][x]>>y&1));
        }
        at[x][y]=when;
    }
    for(int t:{first-1,first})if(t<=h){
        int pairs=0;U touch=0;
        for(int x=1;x<N;x++)for(int y=0;y<x;y++)if(at[x][y]>t){
            pairs++;touch|=(one<<x)|(one<<y);
        }
        assert((pairs<45 || countBits(touch)<46)==(t==first));
    }
    cout<<first;
    for(int bits=1;bits<512;bits++){
        Wide graph;
        graph=all;
        for(int x=0;x<N;x++){
            graph[x]=full^(one<<x);
            for(int p=0;p<9;p++)if(bits>>p&1)graph[x]&=per[p][x];
        }
        U best=0;
        for(int tie=0;tie<3;tie++){
            U keep=0,left=full;
            while(left){
                int bestdeg=N,y=-1;
                for(U q=left;q;q&=q-1){
                    int x=low(q),d=countBits(graph[x]&left);
                    if(d<bestdeg || (d==bestdeg && (tie==1 || (tie==2 && activity[x]>activity[y])))){
                        bestdeg=d;y=x;
                    }
                    if(!d)break;
                }
                keep|=one<<y;
                left&=~(graph[y]|(one<<y));
            }
            if(countBits(keep)>countBits(best))best=keep;
        }
        for(U q=best;q;q&=q-1){
            int y=low(q);
            for(U p=q&(q-1);p;p&=p-1)assert(fail[low(p)][y]&bits);
        }
        cout<<" "<<countBits(best);
    }
    cout<<endl;
}
int main(){
    int h;
    while(cin>>h){
        Matrix pos(h,vector<int>(N)),z(9);
        for(auto& q:pos)for(int &x:q)cin>>x;
        for(auto& row:z){
            int l;cin>>l;
            row.resize(l);
            for(int& y:row)cin>>y;
        }
        assert(cin);
        test(z,pos,h);
    }
}
