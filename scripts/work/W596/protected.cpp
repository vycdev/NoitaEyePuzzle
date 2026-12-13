#define PROTECTED_RUN
#include "robust.cpp"
// Existence at the observed pooled threshold. Stop at first successful
// placement and print it, so positives are checkable without search.
int main(int argc,char** argv){
    auto start=Clock::now();
    auto until=start+chrono::seconds(stoi(argv[1]));
    int id,threshold;
    while(cin>>id>>threshold){
        vector<V> x(9);
        for(auto& row:x){int n;cin>>n;row.resize(n);for(int& c:row)cin>>c;}
        string a,b,f;
        cin>>a>>b>>f;
        long long nodes=0;
        bool found=false;
        for(int p:{4,5,2,7,6,8,1,3,0}){
            for(int q:{4,5,2,7,6,8,1,3,0}){
                if(Clock::now()>until)break;
                Search s(p==q?f:a,p==q?"":b,x[p],p==q?V{}:x[q],p==q?7:0);
                bool hit=s.run(threshold,until);
                nodes+=s.nodes;
                if(hit){
                    found=true;
                    cout<<id<<" 1 "<<nodes<<" "<<p<<" "<<q;
                    for(int i=0;i<s.len;i++)cout<<" "<<s.best[i];
                    break;
                }
            }
            if(found || Clock::now()>until)break;
        }
        if(!found && Clock::now()>until)break;
        if(!found)cout<<id<<" 0 "<<nodes;
        cout<<"\n"<<flush;
    }
    cerr<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
}
