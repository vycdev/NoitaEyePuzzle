#define PROJECTION
#include "middle.cpp"
#include "omit_check.cpp"
int main(int argc,char** argv){
    vector<V> x(9);
    for(auto& row:x){
        int n;cin>>n;
        row.resize(n);
        for(int& v:row)cin>>v;
    }
    vector<Scan> scans;
    for(int u=0;u<9;++u)for(int v=0;v<9;++v)if(u!=v){
        V z=x[u];z.insert(z.end(),x[v].begin(),x[v].end());
        scans.emplace_back(z);
    }
    int all;
    while(cin>>all){
        string t[3];for(auto& s:t)cin>>s;
        int n=0;
        for(auto& r:scans){
            for(auto& s:t){
                bool ok=argc==1?r.test(s):Query(r.y,{},s,false).solve();
                cout<<int(ok);n+=ok;
                if(!all&&ok)break;
            }
            if(!all&&n)break;
        }
        cout<<endl;
    }
}
