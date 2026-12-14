double elapsed(){return double(clock())/CLOCKS_PER_SEC;}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Search work;
    if(argc==1){
        // Direct support instances, including tiny subgroups and full plants.
        int n,A,cap;
        while(cin>>n>>A>>cap){
            vector<Constraint> c(n);
            for(auto& [b,d]:c) cin>>b>>d;
            cout<<work.run<false>(c,A,0,5000000)<<' '<<work.run<true>(c,A,cap,5000000)<<'\n';
        }
        return 0;
    }
    int A=atoi(argv[1]),split=atoi(argv[2]);
    long long budget=atoll(argv[3]);
    double stop=atof(argv[4]);
    vector<Rows> packets(12);
    for(auto& Y:packets){
        Y.resize(9);
        for(auto& y:Y){
            int n;cin>>n;
            y.resize(n);for(int& v:y) cin>>v;
        }
    }
    long long large=0,small=0;
    int index,request;
    cout<<fixed<<setprecision(5);
    while(cin>>index>>request){
        int id=index/1681,x=(index/41)%41,y=index%41;
        assert(0<=id&&id<12);
        // 0=contradiction, 1=relaxation survives, 2=node cap, 3=not requested
        int code=0;
        for(int k=0;k<5;k++){
            int status=3;
            if((request>>k)&1){
                int a=x+(k>0?41*((k-1)/2):0),b=y+(k>0?41*((k-1)%2):0);
                if(k==0){
                    status=work.run<false>(projected(packets[id],a,b),A-split,0,budget);
                    large+=work.visited;
                }else if(a||b){
                    status=work.run<true>(projected(packets[id],a,b),A,split-1,budget);
                    small+=work.visited;
                }
            }
            code|=status<<(2*k);
        }
        cout<<index<<' '<<code<<' '<<large<<' '<<small<<' '<<elapsed()<<'\n';
        if(elapsed()>stop) return 2;
    }
}
