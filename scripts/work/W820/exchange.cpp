#include <cstring>
#include "graphs.hpp"
#include <random>

// Positive-only test. Keep group sizes fixed. Move one previous card to
// a class, or exchange two ranks. No names or language quantities enter.
struct Exchange {
    static constexpr int maxq=32;
    int byrank[maxq][82]{}, byslot[maxq][82][57]{}, joint[maxq][82][57]{};
    int q,n,mode,cap,audit,score=0,steps=0;
    List group,col,size,rx[82],cx[83];
    struct Event {
        int y,x,s;
        unsigned char digit[57]{};
    };
    vector<Event> ev;
    mt19937 gen;
    int random(int n){return int(gen()%n);}
    bool read(){
        unsigned seed;
        if(!(cin>>q>>n>>mode>>cap>>audit>>seed))return false;
        assert(q<=maxq && q>1);
        gen.seed(seed);
        size.assign(82,0);
        group.resize(82);col.resize(83);
        for(int& v:group){cin>>v;++size[v];}
        for(int& v:col){cin>>v;assert(v>=0 && v<q);}
        assert(*max_element(size.begin(),size.end())<=56);
        ev.resize(n);
        for(int i=0;i<n;i++){
            auto &v=ev[i];
            cin>>v.y>>v.x>>v.s;
            for(int m=1;m<=56;m++)v.digit[m]=bin(v.s,m,2147483647,mode);
            rx[v.y].push_back(i);cx[v.x].push_back(i);
            change(i,1);
        }
        assert(cin);
        return true;
    }
    int direct()const{
        int total=0;
        for(int i=0;i<n;i++){
            auto &v=ev[i];
            for(int j=0;j<i;j++){
                auto &w=ev[j];
                if(col[v.x]!=col[w.x] || group[v.y]!=group[w.y])continue;
                int m=size[group[v.y]];
                auto digit=[&](int t){return (2*U(t)*(m-mode)+U(mode)*2147483647)/4294967294u;};
                total+=(v.y==w.y)!=(digit(v.s)==digit(w.s));
            }
        }
        return total;
    }
    int impact(int i,int h)const{
        auto &v=ev[i];
        int y=v.y,g=group[y],o=v.digit[size[g]];
        return byrank[h][y]+byslot[h][g][o]-2*joint[h][y][o];
    }
    void change(int i,int delta){
        auto &v=ev[i];int h=col[v.x],y=v.y,g=group[y],o=v.digit[size[g]];
        score+=delta*(byrank[h][y]+byslot[h][g][o]-2*joint[h][y][o]);
        byrank[h][y]+=delta;
        byslot[h][g][o]+=delta;
        joint[h][y][o]+=delta;
    }
    void exchange(int y,int z){
        for(int j:rx[y])change(j,-1);
        for(int j:rx[z])change(j,-1);
        swap(group[y],group[z]);
        for(int j:rx[y])change(j,1);
        for(int j:rx[z])change(j,1);
    }
    int find_bad(){
        int i=random(n);
        for(int k=0;k<n;k++){
            if(impact(i,col[ev[i].x]))return i;
            if(++i==n)i=0;
        }
        assert(false);return -1;
    }
    void run(){
        int best=score,last=0;
        List bestgroup=group,bestcol=col;
        int hold[83][maxq]{},block[82]{};
        assert(direct()==score);
        for(steps=1;steps<=cap && score;steps++){
            if(steps-last>=1200){
                group=bestgroup;col=bestcol;
                for(int t=0;t<3;t++)col[random(83)]=random(q);
                memset(byrank,0,sizeof(byrank));memset(byslot,0,sizeof(byslot));memset(joint,0,sizeof(joint));
                score=0;
                for(int j=0;j<n;j++)change(j,1);
                last=steps;
            }
            int i=find_bad();
            int x=ev[i].x,y=ev[i].y;
            if(random(100)<65){
                int old=col[x];
                for(int j:cx[x])change(j,-1);
                int opt=100000,h0=old,ties=0;
                for(int h=0;h<q;h++){
                    if(h==old || hold[x][h]>steps)continue;
                    int cost=0;
                    for(int j:cx[x])cost+=impact(j,h);
                    if(cost<opt){opt=cost;ties=0;}
                    if(cost==opt && !random(++ties))h0=h;
                }
                hold[x][old]=steps+3+random(13);
                col[x]=h0;
                for(int j:cx[x])change(j,1);
            }else{
                int opt=100000,z0=-1,ties=0;
                for(int z=0;z<82;z++){
                    if(group[y]==group[z] || (size[group[y]]==1 && size[group[z]]==1))continue;
                    if(block[z]>steps)continue;
                    exchange(y,z);
                    if(score<opt){opt=score;ties=0;}
                    if(score==opt && !random(++ties))z0=z;
                    exchange(y,z);
                }
                if(z0>=0){
                    exchange(y,z0);
                    block[y]=block[z0]=steps+4+random(12);
                }
            }
            assert(score>=0);
            if(audit && (steps<4 || steps%100==0))assert(score==direct());
            if(score<best){
                best=score;bestgroup=group;bestcol=col;last=steps;
            }
        }
        assert(score==direct());
        cout<<steps-1<<' '<<best;
        if(!best){
            for(int v:group)cout<<' '<<v;
            for(int v:col)cout<<' '<<v;
        }
        cout<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        auto w=new Exchange;
        if(!w->read()){delete w;break;}
        w->run();
        delete w;
    }
}
