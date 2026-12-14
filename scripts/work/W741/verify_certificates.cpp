#define WINDOW_LIBRARY
#include "windows.cpp"
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int N;
    Panel id(83);iota(id.begin(),id.end(),0);
    while(cin>>N){
        Forward f;
        for(int i=0;i<N;i++){
            int length;cin>>length;
            Panel q(length);for(int &x:q)cin>>x;
            assert(f.longest(id,q)<length);
        }
        cout<<"["<<N<<","<<f.nodes<<","<<f.probes<<"]\n";
    }
}
