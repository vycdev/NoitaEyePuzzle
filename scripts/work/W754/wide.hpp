// Follow-up 6. The prefix where the ninth independent sentinel repetition
// arrives is a necessary subsystem at *every* larger delay.
int cut_at(const U* w,bool replay){
    if(replay){
        int count=0;
        for(int i=0;i<80;i++){
            int j=0;
            while(j<i && w[i]!=w[j])++j;
            count+=j<i;if(count>=K)return i+1;
        }
    }else{
        unsigned used=0;
        for(int i=0;i<80;i++){
            used|=1u<<w[i];
            if(i+1-__builtin_popcount(used)>=K)return i+1;
        }
    }
    assert(false);return -1;
}
void wide_controls(){
    int n;cin>>n;
    I direct=0,passed=0,late=0;
    for(int q=0;q<n;q++){
        int a,d,f;I p,g,planted;
        cin>>a>>d>>f>>p>>g>>planted;
        Row w,y;
        for(auto vec:{&w,&y})for(auto& x:*vec){int b;cin>>b;assert(cin);x=b;}
        auto h=powers(p,g);
        set<pair<I,int>> answers;
        int stop=cut_at(w.data(),false);
        assert(stop==cut_at(w.data(),true));
        int from=min(d,stop),last=d>=stop?80:d;
        late+=d>=stop;
        for(bool replay:{false,true}){
            Case test(w.data(),a,from,p,g,h,replay,last==80?stop:80);
            Stats st;set<pair<I,int>> hits;
            test.search(y,st,[&](I s,int lag){hits.emplace(s,lag);},f,last);
            assert(hits.count({planted,d}));
            if(!replay)answers=hits;
            else assert(answers==hits);
        }
        if(p<10000){
            for(I s=1;s<p;s++){
                I t=s;Row z;
                for(int i=0;i<80;i++){
                    t=t*g%p;
                    int r=f?(82*t)/p:(162*t+p)/(2*p);
                    z[i]=(y[i]+82-r)%82;
                }
                for(int lag=from;lag<=last;lag++){
                    bool ok=graph<82>(equations(a,{w.data(),z.data(),lag},80))==PASS;
                    assert(answers.count({s,lag})==ok);
                    direct++;passed+=ok;
                }
            }
        }
    }
    cout<<"controls "<<n<<" "<<late<<" "<<direct<<" "<<passed<<" "<<cpu()<<endl;
}
int wide(char mode){
    if(mode=='C'){wide_controls();return 0;}
    bool replay=mode=='B';
    array<Row,4> y;
    for(auto& q:y)for(auto& c:q){int v;cin>>v;assert(cin && v>=0 && v<82);c=v;}
    auto h=powers(P0,16807);
    for(int i=0;i<80;i++)for(int j=0;j<i;j++)assert(h[i]!=h[j]);
    int a,n;string lang;
    while(cin>>lang>>a>>n){
        assert(a<=30 && n>=80);
        vector<U> text(n);
        for(auto& c:text){int v;cin>>v;assert(cin && v>=0 && v<a);c=v;}
        Stats stats[8];
        I hist[41]{};
        int size=n-79;
        for(int j=0;j<size;j++){
            auto w=text.data()+j;
            int stop=cut_at(w,replay);
            assert(stop<41);
            hist[stop]++;
            for(int step=1;step<=stop;step++){
                int lag=replay?stop+1-step:step;
                bool tail=lag==stop;
                Case test(w,a,lag,P0,16807,h,replay,tail?stop:80);
                for(int q=0;q<8;q++){
                    auto& r=stats[q];
                    test.search(y[q%4],r,[&](I,int){r.passed++;},q>=4,tail?80:lag);
                }
            }
            if(j%16384==16383 || j==size-1 || (j%512==511 && cpu()>1485)){
                cout<<lang<<" "<<j+1<<" "<<size<<" "<<cpu();
                for(auto& r:stats)r.print();
                for(I v:hist)cout<<" "<<v;
                cout<<endl;
                if(cpu()>1485)return 2;
            }
        }
    }
    return 0;
}
