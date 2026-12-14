#include "fast.hpp"
// Each next request is distinct on this prefix. After the first output only
// the two still-pending positions matter, so independent second origins can
// be counted by multiplicity without searching for paths.
struct Hist {
    Count total=0;
    Count wins[3][84]{};
    void add(int x,int y,int z,Count mult=1){
        total+=mult;
        wins[0][x]+=mult;
        wins[1][max(x,y)]+=mult;
        wins[2][max({x,y,z})]+=mult;
    }
    void report(int h,int first,string policy) const {
        cout<<h<<' '<<first<<' '<<policy<<' '<<total;
        for(auto& row:wins){
            int least=0;
            while(!row[least]) least++;
            cout<<' '<<least;
            for(int q:{27,30,37}) cout<<' '<<accumulate(row,row+q+1,Count(0));
        }
        cout<<"\n";
    }
};
using Pair=pair<int,int>;
int main(){
    auto start=chrono::steady_clock::now();
    Record rec;
    Starts init(rec);
    for(int h:{0,1}) for(int first:{0,1}){
        auto pos=init.pos[1][h][3];
        int x=pos[rec.lines[3][3]], y=pos[rec.lines[3][4]],z=pos[rec.lines[3][5]];
        assert(x && y && z && x!=y && x!=z && y!=z);
        for(int m=3;m<9;m++) for(int k=3;k<=5;k++) assert(rec.lines[m][k]==rec.lines[3][k]);
        map<Pair,Count> pending;
        Hist carry,reset,free;
        // Audit the two queried card images using a separate deck with an
        // emitted marker, both before and after each elementary instruction.
        auto audit=[&](const Products& tx,int dir,int k,int r,int a,int b){
            Perm deck=identity();
            if(first) swap(deck[0],deck[r]);
            int t=dir==1?k:81-k;
            for(int n=0;n<=82;n++){
                Perm out=deck;
                if(!first) swap(out[0],*find(out.v,out.v+83,r));
                auto& e=tx.table[k][n];
                Perm im=hold(e.image,r,first,e.zeroSource);
                assert(out[im[a]]==a && out[im[b]]==b && out[0]==r);
                assert((dir==1?e.next:81-e.next)==t);
                if(!first || rec.j[t]) swap(deck[82-t],deck[rec.j[t]]);
                t=(t+dir+82)%82;
            }
        };
        for(int dir:{-1,1}){
            Products tx(rec,linear(0,82,dir),first);
            for(int k=0;k<82;k++){
                audit(tx,dir,k,x,y,z);
                for(auto& e:tx.table[k]){
                    auto im=hold(e.image,x,first,e.zeroSource);
                    pending[{im[y],im[z]}]++;
                }
            }
        }
        for(int dir:{-1,1}){
            Products tx(rec,linear(0,82,dir),first);
            // Cache exact third ranks for each pending pair.
            map<Pair,vector<array<int,83>>> next;
            for(auto& state:pending){
                int r=state.first.first, a=state.first.second;
                auto& tab=next[state.first];
                tab.resize(82);
                for(int k=0;k<82;k++){
                    audit(tx,dir,k,r,a,r);
                    for(int n=0;n<=82;n++){
                        auto& e=tx.table[k][n];
                        int w=hold(e.image,r,first,e.zeroSource)[a];
                        assert(w);
                        tab[k][n]=w;
                        free.add(x,r,w,state.second);
                    }
                }
            }
            for(int k=0;k<82;k++) for(auto& e:tx.table[k]){
                auto im=hold(e.image,x,first,e.zeroSource);
                int r=im[y];
                auto& tab=next.at({r,im[z]});
                for(int n=0;n<=82;n++){
                    carry.add(x,r,tab[e.next][n]);
                    reset.add(x,r,tab[k][n]);
                }
            }
        }
        assert(carry.total==164ULL*83*83 && reset.total==carry.total);
        assert(free.total==carry.total*164);
        carry.report(h,first,"carry");
        reset.report(h,first,"reset");
        free.report(h,first,"independent");
        cerr<<"pending states "<<pending.size()<<"\n";
    }
    cout<<"seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
