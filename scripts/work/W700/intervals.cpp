#include "fast.hpp"

int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    assert(argc==3);
    int l0=stoi(argv[1]),l1=stoi(argv[2]);
    assert(1<=l0 && l0<=l1 && l1<=82);
    Record rec;
    Starts init(rec);
    Stats stats[2][9];
    int ncase;
    cin>>ncase;
    for(int q=0;q<ncase;q++){
        int lo,hi,dir,t,first,comp,f,h,reset,n;
        cin>>lo>>hi>>dir>>t>>first>>comp>>f>>h>>reset>>n;
        Wire line(n);
        for(int& x:line) cin>>x;
        auto seq=linear(lo,hi,dir);
        int k=find(seq.begin(),seq.end(),t)-seq.begin();
        Products tx(rec,seq,first);
        Steps moves(tx,first,sizes(comp));
        Perm pos=inverse(rec.deck);
        if(h){
            int x=line[f-1];
            swap(pos[rec.deck[0]],pos[x]);
        }
        Wire trace;
        test(moves,line,f,pos,k,reset,&trace);
        cout<<"control "<<q;
        for(int r:trace) cout<<' '<<r;
        cout<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    for(int len=l0;len<=l1;len++){
        for(int lo=0;lo<=82-len;lo++) for(int dir:{1,-1}) for(int first:{0,1}){
            int hi=lo+len;
            auto seq=linear(lo,hi,dir);
            Products tx(rec,seq,first);
            for(int comp:{0,1}){
                Steps moves(tx,first,sizes(comp));
                for(int k=0;k<len;k++) for(int reset:{0,1}) for(int f:{1,3})
                for(int h:{0,1}) for(int m=0;m<9;m++){
                    int t=seq[k];
                    const Wire& line=rec.lines[m];
                    Path hit=test(moves,line,f,init.pos[f/2][h][m],k,reset);
                    auto tag=[&](){
                        ostringstream s;
                        s<<lo<<','<<hi<<','<<dir<<','<<t<<','<<first<<','<<comp
                         <<','<<f<<','<<h<<','<<reset<<','<<m;
                        return s.str();
                    };
                    if(len==82 && (dir==1?(t==0 || t==9):(t==81 || t==8)))
                        cout<<"primary "<<tag()<<' '<<hit.stop<<' '<<hit.fail27<<' '<<hit.fail30<<"\n";
                    stats[f/2][m].update(hit,line.size(),f,tag);
                }
            }
        }
        if(len%10==0) cerr<<"length "<<len<<" complete"<<endl;
    }
    for(int f:{1,3}) for(int m=0;m<9;m++) stats[f/2][m].report(to_string(f)+","+to_string(m));
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
