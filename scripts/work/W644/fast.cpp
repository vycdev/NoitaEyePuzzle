#define AS_LIBRARY
#include "bound.cpp"
#include "audit.cpp"
struct Search {
    Audit back{};
    Graph f{};
    int s,n,nodes;
    bool touched[136]{};
    int dfs(U *init,bool reverse){
        if(++nodes>100000)return -1;
        U d[N];
        if(reverse){
            copy(init,init+n,back.sets);
            back.left=0;back.right=n-1;back.top=0;
            fill(back.dirty,back.dirty+n,false);
            for(int t=0;t<n;t++)back.put(t);
            while(back.top){
                int t=back.tasks[--back.top];back.dirty[t]=false;
                if(!back.check(t))return 0;
            }
            copy(back.sets,back.sets+n,d);
        }else{
            Solver st(f,s);
            st.first=0;st.last=n-1;st.size=0;
            fill(st.queued,st.queued+n,false);
            copy(init,init+n,st.d);
            for(int t=n-1;t>=0;t--)if(f.edges[t].lo>=0)st.push(t);
            while(st.size){
                int t=st.stack[--st.size];st.queued[t]=false;
                if(!st.revise(t))return 0;
            }
            copy(st.d,st.d+n,d);
        }
        int best=31,index=-1;
        for(int k=0;k<n;k++){
            int i=reverse?n-1-k:k;
            int size=__builtin_popcount(d[i]);
            if(touched[i] && size>1 && size<best){best=size;index=i;}
        }
        if(index<0)return 1;
        for(U m=d[index];m;){
            int k=reverse?31-__builtin_clz(m):__builtin_ctz(m);
            d[index]=1u<<k;m^=d[index];
            int result=dfs(d,reverse);
            if(result!=0)return result;
        }
        return 0;
    }
    void run(){
        Rule r; r.sign=s;
        for(int& v:r.a)cin>>v;
        for(int& v:r.b)cin>>v;
        back.n=f.n=n;back.s=s;
        for(int t=0;t<n;t++){
            cin>>f.y[t];
            int p=t-r.a[t%5]-1,q=t-r.b[t%5]-1;
            back.eq[t]={p,q,f.y[t]};
            if(min(p,q)<0)continue;
            for(int j:{p,q,t}){
                if(j==t || p!=q || s>0)touched[j]=true;
                back.events[j][back.cnt[j]++]=t;
            }
        }
        f.make(r);
        U seed[N];fill(seed,seed+n,full);
        for(bool reverse:{false,true}){
            nodes=0;
            int ans=dfs(seed,reverse);
            cout<<ans<<" "<<nodes<<" ";
        }
        cout<<"\n";
    }
};
int main(){
    for(;;){
        Search search{};
        if(!(cin>>search.n>>search.s))break;
        search.run();
    }
}
