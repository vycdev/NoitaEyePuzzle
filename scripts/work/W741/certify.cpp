#define WINDOW_LIBRARY
#include "windows.cpp"
// Persistent, one stop per batch. Input is a sequence of canonicalized
// position words, sent on demand by the independent Python cover generator.
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int stop=0,k,N;
    Panel id(83);iota(id.begin(),id.end(),0);
    Reverse check;
    while(cin>>k>>N){
        if(stop!=k){stop=k;check.nodes=check.probes=0;}
        for(int i=0;i<N;i++){
            int n;cin>>n;Panel q(n);for(int &x:q)cin>>x;
            cout<<int(check.accepts(id,q));
        }
        cout<<" "<<check.nodes<<" "<<check.probes<<endl;
    }
}
