#define main original_main
#include "omit.cpp"
#undef main
int main(){
    vector<V> eyes;
    for(int p=0;p<9;p++)eyes.push_back(read());
    int m;cin>>m;
    vector<Pattern> cases;
    for(int w=0;w<m;w++){
        int p,i,n;cin>>p>>i>>n;
        cases.emplace_back(V(eyes[p].begin()+i,eyes[p].begin()+i+n));
    }
    V use(8*m);
    for(int z=0;z<16;z++)for(int r=1;r<=50;r++){
        Tape x(read());
        if(z%2)continue;
        if(!z&&r==1)for(auto& i:use)cin>>i; // flags inserted after first runo
        for(int w=0;w<m;w++)if(use[(z/2)*m+w]){
            int limit=int(x.v.size())-cases[w].n;
            for(int i=0;i<=limit;i++){
                int b=min(26,limit-i);
                if(!solve(x,cases[w],i,b))continue;
                int a=-1;
                while(b-a>1){
                    int mid=(a+b)/2;
                    if(solve(x,cases[w],i,mid))b=mid;else a=mid;
                }
                cout<<z<<" "<<w<<" "<<r<<" "<<i<<" "<<b<<endl;
            }
        }
    }
    assert(cin);
}
