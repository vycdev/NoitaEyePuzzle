#define SKIP_FREE_DRIVER
#include "free.cpp"
int main(){
    auto start=Clock::now();
    Board rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    M arc[83]={};
    for(int z=0;z<83;++z) for(int j=0;j<45;++j) arc[z]|=M(1)<<((z+j)%83);
    int w;
    map<Profile,vector<int>> groups;
    while(cin>>w){
        Profile h;
        for(int i=0;i<9;++i) h[i]=max(1,int(rows[i].size())/w);
        groups[h].push_back(w);
    }
    map<Profile,vector<pair<int,int>>> remaining;
    for(auto [h,ws]:groups){
        if(Clock::now()-start>chrono::seconds(1080)) return 0;
        Proof f(rows,h,false,arc),r(rows,h,true,arc);
        int weighted=0;
        for(int a=0;a<83;++a)for(int b=0;b<83;++b){
            if((83-a)%83*83+(83-b)%83<83*a+b) continue;
            int x=f.test(a,b,1),y=r.test(a,b,1);
            if(x!=1 || y!=1){
                remaining[h].emplace_back(a,b);
                weighted+=a||b?2:1;
            }
        }
        for(int w0:ws){
            Board plant=rows;
            for(auto& row:plant){
                int p=0;
                for(int c=0;c<w0;++c){
                    int ht=row.size()/w0+(c<row.size()%w0),end=p+ht;
                    for(;p<end;++p) row[p]=(7*(p%45+w0*ht+11*end)+2)%83;
                }
            }
            for(bool rev:{false,true}){
                Proof positive(plant,h,rev,arc);
                assert(!positive.test(w0%83,11,1));
            }
        }
        cout<<0<<" "<<ws.front()<<" "<<ws.size()<<" "<<weighted<<endl;
    }
    for(auto [h,ws]:groups){
        Proof f(rows,h,false,arc),r(rows,h,true,arc);
        int failed=0,open=0,caps=0;
        long long calls=0;
        for(auto [a,b]:remaining[h]){
            if(Clock::now()-start>chrono::seconds(1080)) break;
            int x=f.test(a,b,500),y=r.test(a,b,500);
            int mult=a||b?2:1;
            if(x==1 && y==1) failed+=mult;
            else if(!x && !y) open+=mult;
            else caps+=mult;
            calls+=f.nodes+r.nodes;
        }
        cout<<1<<" "<<ws.front()<<" "<<failed<<" "<<open<<" "<<caps<<" "<<calls<<endl;
    }
}
