#include "graphs.hpp"
#include <random>

// All colors are unnamed. The input is a conflict graph on predecessor
// cards. Neither the predecessor map nor any partition is stored on disk.
struct Coloring {
    int n;
    Mask full;
    Mask adj[83]{};
    List neighbors[83];
    mt19937 gen{820};
    U steps=0,limit;
    List best;
    int chi;
    Mask clique=0;
    int random(int k){return int(gen()%k);}
    int pick(Mask v){
        int i=random(countbits(v));
        while(i--)v&=v-1;
        return first(v);
    }
    void read(int size,U cap){
        n=size;full=bit(n)-1;limit=cap;chi=n+1;
        for(int i=0;i<n;i++){
            U lo,hi;
            cin>>lo>>hi;
            adj[i]=Mask(hi)<<64|lo;
            assert(!(adj[i]&~full) && !(adj[i]&bit(i)));
            for(Mask f=adj[i];f;f&=f-1)neighbors[i].push_back(first(f));
        }
        for(int i=0;i<n;i++)for(int j:neighbors[i])assert(adj[j]&bit(i));
    }
    void keep(const List& col){
        int k=*max_element(col.begin(),col.end())+1;
        for(int i=0;i<n;i++){
            assert(col[i]>=0);
            for(int j:neighbors[i])assert(col[j]!=col[i]);
        }
        if(k<chi){chi=k;best=col;}
    }
    // A verified clique suffices as a lower bound; no maximality claimed.
    void greedy_clique(){
        Mask rest=full,group=0;
        while(rest){
            int best=-1;
            Mask ties=0;
            for(Mask f=rest;f;f&=f-1){
                int y=first(f),score=countbits(adj[y]&rest)+random(6);
                if(score>best){ties=0;best=score;}
                if(score==best)ties|=bit(y);
            }
            int y=pick(ties);
            group|=bit(y);rest&=adj[y];
        }
        if(countbits(group)>countbits(clique))clique=group;
    }
    void greedy(int noise){
        List col(n,-1);
        Mask free=full,used[83]{};
        while(free){
            int best=-1;
            Mask ties=0;
            for(Mask f=free;f;f&=f-1){
                int x=first(f);
                int score=100*countbits(used[x])+countbits(free&adj[x])+random(noise);
                if(score>best){best=score;ties=0;}
                if(score==best)ties|=bit(x);
            }
            int x=pick(ties);
            int k=first(~used[x]);
            col[x]=k;free^=bit(x);
            for(int y:neighbors[x])used[y]|=bit(k);
        }
        keep(col);
    }
    // Exhaustive up to the cap. A clique is preassigned distinct colors.
    bool dfs(Mask left,int used,int k,List& col){
        if(!left){keep(col);return true;}
        if(++steps>limit)return false;
        int choice=-1,score=-1;
        Mask options=0;
        for(Mask f=left;f;f&=f-1){
            int y=first(f);
            Mask allow=bit(k)-1;
            for(int t:neighbors[y])if(col[t]>=0)allow&=~bit(col[t]);
            if(!allow)return false;
            int value=(k-countbits(allow))*100+countbits(left&adj[y]);
            if(value>score){score=value;choice=y;options=allow;}
        }
        options&=bit(min(used+1,k))-1;
        for(;options && steps<=limit;options&=options-1){
            int j=first(options);
            col[choice]=j;
            if(dfs(left^bit(choice),max(used,j+1),k,col))return true;
            col[choice]=-1;
        }
        return false;
    }
    void improve(int k,int iterations){
        if(k>=chi || k<countbits(clique))return;
        List col=best;
        int count[83][83]{},until[83][83]{};
        int clashes=0;
        for(int& v:col)if(v>=k)v=random(k);
        for(int i=0;i<n;i++){
            for(int j:neighbors[i])++count[i][col[j]];
            clashes+=count[i][col[i]];
        }
        clashes/=2;
        int record=clashes;
        for(int t=1;t<=iterations && clashes;t++){
            int least=1000,x=-1,y=-1,ties=0,bad=0;
            for(int i=0;i<n;i++){
                int old=count[i][col[i]];
                if(!old)continue;
                ++bad;
                for(int j=0;j<k;j++){
                    int change=count[i][j]-old;
                    if(col[i]==j || (until[i][j]>t && clashes+change>=record))continue;
                    if(change<least){least=change;ties=0;}
                    if(change==least && random(++ties)==0){x=i;y=j;}
                }
            }
            if(x<0)break;
            until[x][col[x]]=t+random(10)+1+bad/2;
            for(int i:neighbors[x]){--count[i][col[x]];++count[i][y];}
            col[x]=y;clashes+=least;
            record=min(record,clashes);
        }
        if(!clashes)keep(col);
    }
    void run(int effort){
        greedy(1);
        for(int i=0;i<200;i++){
            greedy_clique();
            if(countbits(clique)>=chi)break;
            greedy(20+i%100);
        }
        for(Mask f=clique;f;f&=f-1){
            int x=first(f);assert(!(clique&~(adj[x]|bit(x))));
        }
        int lo=countbits(clique);
        while(chi>lo){
            int k=chi-1;
            improve(k,effort);
            if(chi<=k)continue;
            int used=0;List temp(n,-1);
            for(Mask f=clique;f;f&=f-1)temp[first(f)]=used++;
            if(dfs(full^clique,used,k,temp))continue;
            if(steps<=limit)lo=k+1;
            break;
        }
        cout<<countbits(clique)<<' '<<lo<<' '<<chi<<' '<<steps;
        for(auto v:best)cout<<' '<<v;
        cout<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,effort;
    U limit;
    while(cin>>n>>limit>>effort){
        Coloring z;
        z.read(n,limit);
        z.run(effort);
    }
}
