#define EDIT_LIBRARY
#include "edit.cpp"
using namespace std;
struct Leg {
    int rule,panel,anchor,step;
    int lower=0;
    bool exact=false;
    Line retained;
    Line segment;
    Leg(int r,int j,int k,int d,Line v,const Line &t):rule(r),panel(j),anchor(k),step(d),segment(std::move(v)){
        int ta[83]={},xb[83]={},A[32]={},B[64]={};
        for(int c:t)A[++ta[c]]++;
        lower=t.size();
        int matched=0;
        for(int i=0;i<int(segment.size());i++){
            int layer=++xb[segment[i]];
            if(layer<=int(t.size()) && ++B[layer]<=A[layer])matched++;
            lower=min(lower,max(i+1,int(t.size()))-matched);
        }
    }
    void test(const Line &t,int cap){
        assert(!exact&&lower<=cap);
        Solver sol(t,segment,false);
        for(;lower<=cap;lower++)if(sol.visit(0,0,lower,0)){
            exact=true;
            for(int i=0;i<sol.kept;i++){
                retained.push_back(sol.a[i]);retained.push_back(sol.b[i]);
            }
            return;
        }
    }
    void show(){
        cout<<rule<<" "<<panel<<" "<<anchor<<" "<<step<<" "<<lower<<" "<<retained.size()/2;
        for(int i:retained)cout<<" "<<i;
        cout<<" ";
    }
};
void run(int cap){
    Line t[8],x[9];
    for(int r=0;r<4;r++){
        t[r]=read();
        t[r+4]=Line(t[r].rbegin(),t[r].rend());
    }
    int id[8][9][140]={};
    vector<Leg> legs;
    legs.reserve(8300);
    for(int j=0;j<9;j++){
        x[j]=read();
        int len=x[j].size();
        for(int k=1;k<=len;k++){
            Line fwd(x[j].begin()+k,x[j].begin()+min(len,k+25+cap));
            Line rev(x[j].begin()+max(1,k-25-cap),x[j].begin()+k);
            reverse(rev.begin(),rev.end());
            for(int r=0;r<8;r++){
                id[r][j][k]=legs.size();
                legs.emplace_back(r,j,k,r<4?1:-1,r<4?fwd:rev,t[r]);
            }
        }
    }
    array<vector<pair<int,int>>,15> buckets;
    int menu=0;
    for(int j=0;j<9;j++){
        int len=x[j].size();
        for(int k=2;k<=len;k++)for(int g=0;g<2;g++){
            int h=k==len?j+1:j,b=k==len?1:k+g;
            if((k==len&&g)||h>=9||b>=int(x[h].size()))continue;
            for(int r=0;r<4;r++)for(int s=2*(r/2);s<2*(r/2)+2;s++){
                int l=id[r+4][j][k],v=id[s][h][b];
                int bound=legs[l].lower+legs[v].lower;
                menu++;
                if(bound<=cap)buckets[bound].push_back({l,v});
            }
        }
    }
    assert(menu==16136);
    int calls=0;
    for(int i=0;i<=cap;i++)for(auto [l,v]:buckets[i]){
        auto &a=legs[l],&b=legs[v];
        while(a.lower+b.lower<=cap){
            if(a.exact&&b.exact){
                cout<<calls<<" ";a.show();b.show();cout<<endl;
                return;
            }
            auto &u=b.exact||(!a.exact&&a.lower<=b.lower)?a:b;
            u.test(t[u.rule],u.lower);
            calls++;
        }
    }
    cout<<calls<<endl;
}
int main(){
    int cap;
    while(cin>>cap)run(cap);
}
