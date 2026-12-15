#define W791_FREE_LIBRARY
#include "free.cpp"
// Superset of all batch 46 keyed-index selectors under W791 marks.
Domains block(const Model &m,int step,int offset){
    Mask members=1;
    for(int t=0;t<(step==1?9:15);t++) members|=bit((step*t+offset)%83);
    Domains d;d.fill(members&m.all);
    return d;
}
int main(){
    vector<pair<int,int>> tape;
    for(int i=N-1;i>0;i--){int j;cin>>j;tape.emplace_back(i,j);}
    Model fwd(N,tape);
    reverse(tape.begin(),tape.end());
    Model back(N,tape);
    int size;cin>>size;
    double clocked[2]{};
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            auto &m=p.known[1]?back:fwd;
            auto choices=block(m,p.known[2],p.known[3]);
            // Positive control with a supplied per-site short list of
            // allowed actions. All supplied moves must belong to this block.
            for(int i=0;i<N;i++){
                int k;cin>>k;
                assert(choices[i]&bit(k));
                choices[i]=1|bit(k);
            }
            for(int route:{0,1}){
                Solve z(m,p,p.known[0],37,route,200000);
                int code=z.search(choices);
                assert(code==1);
                cout<<"check "<<p.name<<" "<<route<<" "<<z.split<<endl;
            }
            continue;
        }
        for(int frame:{1,3}) for(int rev:{0,1}) for(int step:{1,2}){
            const Model &m=rev?back:fwd;
            for(int b=0;b<N;b++){
                auto dom=block(m,step,b);
                int verdict=-1;
                cout<<p.name<<" "<<frame<<" "<<rev<<" "<<step<<" "<<b;
                for(int route:{0,1}){
                    double begin=double(clock())/CLOCKS_PER_SEC;
                    Solve z(m,p,frame,37,route,200000);
                    int code=clocked[route]>1430?2:z.search(dom);
                    if(!code) assert(z.dead==z.split+1);
                    clocked[route]+=double(clock())/CLOCKS_PER_SEC-begin;
                    cout<<" "<<code<<" "<<z.split<<" "<<z.dead<<" "<<z.deepest;
                    if(code==2) break;
                    assert(verdict<0 || verdict==code);
                    verdict=code;
                }
                cout<<"\n";
            }
        }
        cout<<"cpu "<<p.name<<" "<<clocked[0]<<" "<<clocked[1]<<endl;
    }
}
