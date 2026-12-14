#include "model.hpp"

namespace {
int jump(long long state,int m,int rounded){
    // Count thresholds already crossed, with no division.
    int result=0;
    for(int j=1;j<m;j++)result+=2*state*(m-rounded)>=1LL*(2*j-rounded)*P;
    return result;
}
struct Event {int panel,y,d;};
vector<Event> events(const Packet &p,int m){
    vector<Event> e;
    for(size_t j=0;j<p.rows.size();j++){
        long long s=p.origin;
        for(int y:p.rows[j]){
            // Schrage decomposition of the recurrence.
            s=16807*(s%127773)-2836*(s/127773);
            if(s<=0)s+=P;
            e.push_back({int(j),y,jump(s,m,p.mode)});
        }
    }
    return e;
}
// Represent each ordinal by rotating a list so the cursor is always first.
bool physical(const vector<Event>&e,Mask pool,int m,int local){
    int last=-1,book[N],pos[N];
    fill_n(book,N,-1);fill_n(pos,N,-1);
    vector<int> ring(m);
    for(auto a:e){
        if(a.panel!=last){
            iota(ring.begin(),ring.end(),0);
            if(local){fill_n(pos,N,-1);fill_n(book,N,-1);}
            last=a.panel;
        }
        if(!(pool&bit(a.y)))continue;
        rotate(ring.begin(),ring.begin()+a.d,ring.end());
        int j=ring.front();
        if((book[j]!=-1 && book[j]!=a.y)||(pos[a.y]!=-1 && pos[a.y]!=j))return false;
        book[j]=a.y;pos[a.y]=j;
    }
    return true;
}
struct Checker {
    int m,n,local;
    const vector<Proof>& log;
    vector<Event> e;
    size_t index=0;
    Answer a{};
    Mask choose[N+1][N+1]{};
    // -1 undecided, 0 out, 1 in
    int state[N];
    Checker(const Packet&p,int size,const vector<Proof>& l):m(size),n(p.n),local(p.local),log(l),e(events(p,size)){
        for(int i=0;i<=n;i++){
            choose[i][0]=choose[i][i]=1;
            for(int j=1;j<i;j++)choose[i][j]=choose[i-1][j]+choose[i-1][j-1];
        }
        fill_n(state,n,-1);
    }
    void obstruction(int i,int j,int k,int f){
        assert(i!=j && state[e.at(i).y]==1 && state[e.at(j).y]==1);
        assert(!local||e[i].panel==e[j].panel);
        // Reconstruct from the actual walks backwards from these two events.
        int coeff[N]={};
        for(int u=i;u>=0&&e[u].panel==e[i].panel;--u)coeff[e[u].y]+=e[u].d;
        for(int u=j;u>=0&&e[u].panel==e[j].panel;--u)coeff[e[u].y]-=e[u].d;
        int target=0;
        vector<int> optional;
        for(int y=0;y<n;y++){
            if(state[y]==1)target-=coeff[y];
            if(state[y]<0 && coeff[y]%m)optional.push_back((coeff[y]%m+m)%m);
        }
        target=(target%m+m)%m;
        if(e[i].y!=e[j].y){
            assert(!target && optional.empty());
            a.collisions++;
            return;
        }
        if(e[i].panel==e[j].panel)a.gaps++;
        else a.cross++;
        // Inverse DP: mask at residue r lists possible cardinalities.
        Word d[N]={1},t[N];
        for(int delta:optional){
            for(int r=0;r<m;r++)t[(r+delta)%m]=d[r]<<1;
            for(int r=0;r<m;r++)d[r]|=t[r];
        }
        for(int h=max(0,k-f+int(optional.size()));h<=k;h++)assert(!(d[target]&(Word(1)<<h)));
    }
    void walk(int f,int k){
        assert(k>=0&&k<=f);
        if(k==0||k==f){
            for(int y=0;y<n;y++)if(state[y]<0)state[y]=k?1:0;
        }
        auto record=log.at(index++);
        int i=record.i;
        if(record.kind==Proof::Split){
            assert(i>=0&&i<n&&state[i]<0);
            a.splits++;
            int saved[N];
            copy_n(state,n,saved);
            state[i]=1;walk(f-1,k-1);
            copy_n(saved,n,state);
            state[i]=0;walk(f-1,k);
            return;
        }
        if(record.kind==Proof::Legal){
            assert(k==0||k==f);
            Mask u=0;
            for(int y=0;y<n;y++)if(state[y]==1)u|=bit(y);
            assert(countbits(u)==m && physical(e,u,m,local));a.pools.push_back(u);
        }else{
            assert(record.kind==Proof::Conflict);
            bool full=k==0||k==f;
            obstruction(i,record.j,full?0:k,full?0:f);
        }
        a.volume+=choose[f][k];
    }
    Answer run(){
        int remaining=n;
        while(index<log.size()&&log[index].kind==Proof::Remove){
            auto r=log[index++];
            int y=e.at(r.i).y;
            assert(state[y]<0&&remaining>=m&&e.at(r.j).y==y);
            state[y]=1;
            obstruction(r.i,r.j,m-1,remaining-1);
            state[y]=0;
            a.volume+=choose[--remaining][m-1];a.removed++;
        }
        for(int y=0;y<n && remaining>=m;y++)if(state[y]<0){
            int saved[N];copy_n(state,n,saved);
            state[y]=1;
            walk(--remaining,m-1);
            copy_n(saved,n,state);state[y]=0;
        }
        assert(index==log.size()&&a.volume==choose[n][m]);
        return a;
    }
};
}
bool supplied(const Packet &p,Mask u){
    int m=countbits(u);
    return physical(events(p,m),u,m,p.local);
}
Answer verify(const Packet&p,int m,const vector<Proof>&log){
    return Checker(p,m,log).run();
}
