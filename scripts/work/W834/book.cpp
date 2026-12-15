// Use the same binary proofs as short.cpp, but only on the supplied catalog.
#define W834_CATALOGUE
#include "short.cpp"
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int m,n,l,num;
    double seconds;
    while(cin>>m>>n>>l>>seconds>>remaining834>>num){
        assert(m>=2&&m<=30&&n>=1&&2*n<=N&&l>=2&&num>0);
        Trial run{};run.m=m;run.n=n;run.l=l;run.phases.resize(l);
        run.read(run.a,run.first,run.multi);
        run.read(run.b,run.second,run.check);
        string data;cin>>data;
        assert(int(data.size())==num*l);
        auto start=now();run.end=start+seconds;
        run.search.init(m,n*2,run.first);run.search.order=1;
        int original=remaining834;
        int status=-1,completed=0;
        try{
            for(int j=0;j<num;j++){
                if((j&127)==0 && now()>run.end)throw Cap{};
                for(int i=0;i<l;i++){
                    int x=data[j*l+i]-'A';
                    assert(0<=x&&x<m);
                    run.phases[i]=x;
                }
                assert(run.phases[0]==0);
                run.test();completed++;
                if(run.yes)break;
            }
            if(now()<=run.end)status=run.yes;
        }catch(Cap&){}
        cout<<status<<" "<<completed<<" "<<run.legal<<" "<<run.done<<" "<<run.arms<<" "<<run.nodes
            <<" "<<run.verified<<" "<<original-remaining834<<" "<<now()-start;
        if(status==1){
            for(int x:run.phases)cout<<" "<<x;
            for(int j=0;j<2*n;j++)cout<<" "<<low(run.search.answer[j]);
        }
        cout<<endl;
    }
}
