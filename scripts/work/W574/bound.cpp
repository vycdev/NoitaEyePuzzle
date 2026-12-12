// Per-panel upper bounds. The table stores integer log probabilities.
#include <iostream>
#include <array>
#include <vector>
#include <map>
#include <algorithm>
#include <cassert>
using namespace std;
using Key = array<int,4>;
constexpr int bad=-20723266;
constexpr int lengths[]={98,102,117,101,136,123,118,119,113};
struct LM {
    int size;
    vector<int> t;
    void read(){
        cin>>size;
        t.resize(size*size*size*size);
        for(auto& q:t)cin>>q;
    }
    int score(int x,int y,int z,int w) const{
        if(max(max(x,y),max(z,w))>=size)return bad;
        return t[((x*size+y)*size+z)*size+w];
    }
};
struct Best {
    long long high=-4000000000LL,loose=-4000000000LL;
    int k=-1,i=-1;
};
int main(){
    LM lm[2];
    for(auto& x:lm)x.read();
    map<Key,Key> reps;
    for(int a=1;a<=8;a++)for(int b=1;b<=8;b++)
    for(int c=1;c<=8;c++)for(int d=1;d<=8;d++)if(a!=c||b!=d){
        Key m={1+c*(d-b),a-c+a*c*(d-b),b-d,1+a*(b-d)};
        for(int& v:m)v=(v+82000)%82;
        reps.emplace(m,Key{a,b,c,d});
    }
    cout<<reps.size()<<endl;
    int lang,n;
    while(cin>>lang>>n){
        vector<vector<int>> book(n); vector<vector<long long>> truth(n);
        for(int k=0;k<n;k++){
            int N;cin>>N;
            auto& x=book[k];x.resize(N);
            for(auto& v:x)cin>>v;
            // Each runo sum can exceed int32. Use 64-bit prefix sums.
            auto& t=truth[k];t.resize(N+1);
            for(int i=3;i<N;i++)
                t[i+1]=t[i]+lm[lang].score(x[i-3],x[i-2],x[i-1],x[i]);
        }
        for(const auto& [mat,key]:reps){
            for(int model=0;model<2;model++){
                Best best[9];
                for(int k=0;k<n;k++){
                    auto& x=book[k];auto& T=truth[k];int N=x.size();
                    vector<int> y(N);
                    vector<long long> score(N+1),loose(N+1);
                    for(int start:{1,2}){
                        for(int j=start;j+1<N;j+=2){
                            y[j]=(mat[0]*x[j]+mat[1]*x[j+1])%82;
                            y[j+1]=(mat[2]*x[j]+mat[3]*x[j+1])%82;
                        }
                        score[start+3]=loose[start+3]=0;
                        for(int j=start+3;j<N;j++){
                            int q=lm[model].score(y[j-3],y[j-2],y[j-1],y[j]);
                            score[j+1]=score[j]+q;
                            loose[j+1]=loose[j]+(q==bad?bad:0);
                        }
                        for(int z=0;z<9;z++){
                            int L=lengths[z],single=1-L%2;
                            for(int i=start-1;i+L<=N;i+=2){
                                int j=i+L-single;
                                int tail=single?lm[model].score(y[j-3],y[j-2],y[j-1],x[j]):0;
                                int trueval=T[i+L]-T[i+3];
                                long long gain=score[j]-score[i+4]+tail-trueval;
                                long long ub=loose[j]-loose[i+4]+(tail==bad?bad:0)-trueval;
                                auto& B=best[z];
                                if(gain>B.high){B.high=gain;B.i=i;B.k=k;}
                                B.loose=max(B.loose,ub);
                            }
                        }
                    }
                }
                for(auto v:key)cout<<v<<" ";
                cout<<model;
                for(auto v:best)cout<<" "<<v.high<<" "<<v.loose<<" "<<v.k<<" "<<v.i;
                cout<<"\n";
            }
        }
        cout<<flush;
    }
}
