#define PROJECTION
#include "middle.cpp"
#include "omit_check.cpp"
int main(int argc,char** argv){
    vector<V> x(9);
    for(auto& row:x){
        int n;cin>>n;row.resize(n);
        for(int& v:row)cin>>v;
    }
    string t[3];
    for(string& s:t)cin>>s;
    for(int u=0;u<9;++u)for(int v=0;v<9;++v)if(u!=v){
        V z=x[u];z.insert(z.end(),x[v].begin(),x[v].end());
        Scan scan(z);
        for(int h=0;h<3;++h){
            for(int i=0;i<43;++i)for(int j=i;j<43;++j){
                string s=t[h];
                if(i!=j)s.erase(j,1);
                s.erase(i,1);
                bool ok=argc==1?scan.test(s):Query(z,{},s,false).solve();
                if(ok){
                    cout<<u<<" "<<v<<" "<<h<<" "<<i<<" "<<j;
                    if(argc>1){
                        Query strict(z,{},s,true);
                        if(strict.solve())for(int p:strict.solution)cout<<" "<<p;
                    }
                    cout<<'\n';
                }
            }
        }
        cout<<"done "<<u<<" "<<v<<endl;
    }
}
