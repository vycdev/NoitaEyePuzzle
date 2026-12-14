#include "fast.hpp"

vector<Perm> orbit(const Record& rec,bool skip){
    auto tick=[&](Perm &d,int t){
        if(!skip || rec.j[t]) swap(d[82-t],d[rec.j[t]]);
    };
    Perm turn=identity();
    for(int t=0;t<82;t++) tick(turn,t);
    array<bool,83> used{};
    int order=1;
    cout<<"cycles "<<skip;
    for(int s=0;s<83;s++) if(!used[s]){
        int x=s,n=0;
        do{
            n++;
            used[x]=true;
            x=turn[x];
        }while(x!=s);
        cout<<' '<<n;
        order=lcm(order,n);
    }
    cout<<"\n";
    vector<Perm> out;
    Perm d=rec.deck, byTurn=d;
    for(int j=0;j<order;j++){
        bool same=true;
        Perm next;
        for(int x=0;x<83;x++){
            assert(d[x]==byTurn[x]);
            if(d[x]!=rec.deck[x]) same=false;
            next[x]=byTurn[turn[x]];
        }
        assert(same==(j==0));
        byTurn=next;
        for(int t=0;t<82;t++){
            out.push_back(inverse(d));
            tick(d,t);
        }
    }
    for(int x=0;x<83;x++) assert(d[x]==rec.deck[x]);
    for(int i=int(out.size())-1;i>=0;i--){
        tick(d,i%82);
        for(int x=0;x<83;x++) assert(out[i][d[x]]==x);
    }
    return out;
}

Perm warmed(const Perm& base,int framecard,int kind){
    Perm p=base;
    if(kind){
        // kind 2: skipped-zero warm-up commutes with the card
        // relabelling that effects the preload.
        int top=find(p.v,p.v+83,0)-p.v;
        swap(p[framecard],p[top]);
    }
    return p;
}

int main(){
    auto start=chrono::steady_clock::now();
    Record rec;
    vector<Perm> states[]={orbit(rec,false),orbit(rec,true)};
    int ncase;
    cin>>ncase;
    for(int q=0;q<ncase;q++){
        int kind,offset,dir,first,comp,f,reset,n;
        cin>>kind>>offset>>dir>>first>>comp>>f>>reset>>n;
        Wire line(n);
        for(int& x:line) cin>>x;
        int k=(dir>0?offset%82:(82-offset%82)%82);
        Products tx(rec,linear(0,82,dir),first);
        Steps moves(tx,first,sizes(comp));
        auto pos=warmed(states[kind==2].at(offset),line[f-1],kind);
        Wire trace;
        test(moves,line,f,pos,k,reset,&trace);
        cout<<"control "<<q;
        for(int r:trace) cout<<' '<<r;
        cout<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    Stats stats[3][2][9];
    for(int dir:{1,-1}) for(int first:{0,1}){
        Products tx(rec,linear(0,82,dir),first);
        for(int comp:{0,1}){
            Steps moves(tx,first,sizes(comp));
            for(int kind:{0,1,2}){
                const auto& group=states[kind==2];
                for(int phase=0;phase<82;phase++){
                    int k=dir>0?phase:(82-phase)%82;
                    for(int offset=phase;offset<int(group.size());offset+=82)
                    for(int f:{1,3}) for(int m=0;m<9;m++){
                        const auto& line=rec.lines[m];
                        auto pos=warmed(group[offset],line[f-1],kind);
                        for(int reset:{0,1}){
                            auto hit=test(moves,line,f,pos,k,reset);
                            if(hit.stop<0){
                                assert(!kind && hit.stop==-f && pos[line[f]]==0);
                            }
                            auto tag=[&](){
                                ostringstream s;
                                s<<kind<<','<<offset<<','<<dir<<','<<first<<','<<comp
                                 <<','<<f<<','<<reset<<','<<m;
                                return s.str();
                            };
                            stats[kind][f/2][m].update(hit,line.size(),f,tag);
                        }
                    }
                }
            }
            cerr<<"dir, first, complement "<<dir<<","<<first<<","<<comp<<" completed"<<endl;
        }
    }
    for(int kind:{0,1,2}) for(int f:{1,3}) for(int m=0;m<9;m++){
        auto& row=stats[kind][f/2][m];
        assert(row.n==states[kind==2].size()*16);
        assert(row.en[0]>=row.zero && row.fi[0]>=row.zero);
        row.report(to_string(kind)+","+to_string(f)+","+to_string(m));
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
