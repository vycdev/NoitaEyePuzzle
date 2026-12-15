#define W801_CLOCK_ONLY
#include "phase.cpp"
// Constructive only. The caller checks any example independently.
struct Finder {
    Matrix z,pos;
    U active=0;
    Wide near{},legal{};
    array<vector<U>,N> options;
    vector<U> answer;
    int nodes=0,groups=0;
    bool possible(U g){
        bool skip=true,ordinary=true;
        for(auto& row:z){
            int last=-1;
            for(int t=0;t<int(row.size());t++){
                int y=row[t];
                if(!(g>>y&1))continue;
                skip&=last!=y;
                for(U q=g;q;q&=q-1){
                    int x=low(q);
                    if(pos[t][x]<pos[t][y]){
                        if(x!=last)return false; // optional policy already impossible
                        ordinary=false;
                    }
                }
                last=y;
            }
        }
        if(skip || ordinary){
            groups++;
            for(U q=g;q;q&=q-1){
                int y=low(q);
                options[y].push_back(g);
                legal[y]|=g;
            }
        }
        return true;
    }
    void extend(U group,U free){
        for(;free;free&=free-1){
            int x=low(free);
            U next=group|(one<<x);
            if(possible(next))extend(next,free&near[x]);
        }
    }
    bool visit(U free,int k){
        if(++nodes>8000)throw 1;
        if(!free)return k==0;
        if(k<1 || countBits(free)<k)return false;
        U live=free;
        int need=0,pivot=-1;
        while(live){
            int degree=100,y=-1;
            for(U q=live;q;q&=q-1){
                int x=low(q),v=countBits(live&legal[x]);
                if(v<degree){degree=v;y=x;}
            }
            if(pivot<0)pivot=y;
            if(++need>k)return false;
            live&=~legal[y];
        }
        for(U g:options[pivot])if(!(g&~free)){
            if(visit(free^g,k-1)){answer.push_back(g);return true;}
        }
        return false;
    }
    void run(){
        int h;cin>>h;
        pos.resize(h,vector<int>(N));
        for(auto& q:pos)for(int& x:q)cin>>x;
        z.resize(2);
        for(auto& row:z){
            int l;cin>>l;row.resize(l);
            for(int& y:row){cin>>y;active|=one<<y;}
        }
        near.fill(active);
        for(int x=0;x<N;x++)near[x]&=~(one<<x);
        for(auto& row:z){
            Deck last;
            last.fill(-1);
            for(int t=0;t<int(row.size());t++){
                int y=row[t];
                for(int x=0;x<N;x++)if(pos[t][x]<pos[t][y] && last[x]<=last[y]){
                    near[x]&=~(one<<y);
                    near[y]&=~(one<<x);
                }
                last[y]=t;
            }
        }
        extend(0,active);
        for(auto& v:options)stable_sort(v.begin(),v.end(),[](U a,U b){return countBits(a)>countBits(b);});
        U silent=((one<<N)-1)^active;
        try{
            if(visit(active,37-int(bool(silent))) && silent)answer.push_back(silent);
        }catch(int){answer.clear();}
        cout<<nodes<<" "<<groups;
        for(U g:answer)cout<<" "<<uint64_t(g)<<" "<<uint64_t(g>>64);
        cout<<endl;
    }
};
int main(){
    int count;
    while(cin>>count)Finder().run();
}
