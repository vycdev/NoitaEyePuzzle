#include "fast.hpp"

int main(){
    auto start=chrono::steady_clock::now();
    Record rec;
    Starts init(rec);
    Stats stats[2];
    array<Count,151> firstOut[2][9][2]{};
    int ncase;
    cin>>ncase;
    for(int q=0;q<ncase;q++){
        int a,b,dir,t,first,f,h,reset,n;
        cin>>a>>b>>dir>>t>>first>>f>>h>>reset>>n;
        Wire line(n),counts(83);
        for(int& x:line) cin>>x;
        for(int r=1;r<=82;r++) counts[r]=1+((r-1)*a+b)%82;
        int k=dir==1?t:81-t;
        Products tx(rec,linear(0,82,dir),first);
        Steps moves(tx,first,counts);
        Perm pos=inverse(rec.deck);
        if(h) swap(pos[rec.deck[0]],pos[line[f-1]]);
        Wire trace;
        test(moves,line,f,pos,k,reset,&trace);
        cout<<"control "<<q;
        for(int r:trace) cout<<' '<<r;
        cout<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    for(int dir:{1,-1}) for(int first:{0,1}){
        Products tx(rec,linear(0,82,dir),first);
        for(int a=0;a<82;a++) for(int b=0;b<82;b++){
            Wire counts(83);
            for(int r=1;r<=82;r++) counts[r]=1+((r-1)*a+b)%82;
            Steps moves(tx,first,counts);
            for(int k=0;k<82;k++) for(int reset:{0,1}) for(int f:{1,3})
            for(int h:{0,1}){
                int t=dir==1?k:81-k;
                auto tag=[&](){
                    ostringstream s;
                    s<<a<<','<<b<<','<<dir<<','<<t<<','<<first<<','<<f<<','<<h<<','<<reset;
                    return s.str();
                };
                Path hit=test(moves,rec.lines[0],f,init.pos[f/2][h][0],k,reset);
                if((a==1 && b==0)||(a==81 && b==81))
                    cout<<"direct "<<tag()<<' '<<hit.stop<<' '<<hit.fail27<<' '<<hit.fail30<<"\n";
                stats[f/2].update(hit,rec.lines[0].size(),f,tag);
                firstOut[f/2][0][0][hit.fail27]++;
                firstOut[f/2][0][1][hit.fail30]++;
                for(int m=1;m<9;m++){
                    const Wire& line=rec.lines[m];
                    int p=0,q=0;
                    Perm pos=init.pos[f/2][h][m];
                    int j=k;
                    for(int i=f;i<int(line.size());i++){
                        int r=pos[line[i]];
                        assert(r>0);
                        if(!p && r>27) p=i;
                        if(r>30){q=i;break;}
                        auto& act=moves.table[j][r];
                        pos.apply(act.image);
                        if(!reset) j=act.next;
                    }
                    if(!q) cout<<"literal "<<tag()<<' '<<m<<' '<<p<<"\n";
                    firstOut[f/2][m][0][p]++;
                    firstOut[f/2][m][1][q]++;
                }
            }
        }
        cerr<<"direction "<<dir<<", first "<<first<<" done"<<endl;
    }
    for(int f:{1,3}){
        stats[f/2].report(to_string(f));
        for(int m=0;m<9;m++) for(int lang=0;lang<2;lang++){
            auto& arr=firstOut[f/2][m][lang];
            assert(accumulate(arr.begin(),arr.end(),Count(0))==stats[f/2].n);
            cout<<"literalHist "<<f<<" "<<m<<" "<<(lang?30:27);
            for(int i=f;i<150;i++) if(arr[i]) cout<<' '<<i<<':'<<arr[i];
            cout<<"\n";
        }
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
