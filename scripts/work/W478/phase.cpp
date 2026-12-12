// Simultaneous triple feasibility. Direct constructed images vs inverse masks.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
constexpr int count3=83*83*83,L=(count3+63)/64;
using Word=uint64_t;
struct Arm{int op;string words[3];int k[3];} arms[18];
static Word images[18][L],inverse_masks[3][3][25][L],legal[L];
static bool possible[3][18][18][210];

void prep(int lo){
    for(auto& modes:inverse_masks) for(auto& lanes:modes)
        for(auto& g:lanes) fill_n(g,L,0ULL);
    for(int a=0;a<83;a++) for(int b=0;b<83;b++) for(int c=0;c<83;c++){
        int id=(a*83+b)*83+c;
        Word bit=Word(1)<<(id%64);
        int proj[3][3]={{a-c,b-a+c,c-b},{b-c,b-a,a-b+c},{a,b,c}};
        for(int m=0;m<3;m++) for(int j=0;j<3;j++) for(int k=1;k<=24;k++){
            if((proj[m][j]-k-lo+166)%83<30-lo) inverse_masks[m][j][k][id/64]|=bit;
        }
        if(a!=b && b!=c) legal[id/64]|=bit;
    }
}
void compute(int lo,int t){
    for(int i=0;i<18;i++){
        auto& w=arms[i];
        for(int j=0;j<3;j++) w.k[j]=w.words[j][t%w.words[j].size()]-65;
        fill_n(images[i],L,0ULL);
        for(int x=lo;x<30;x++) for(int y=lo;y<30;y++) for(int z=lo;z<30;z++){
            int a=x+w.k[0]+83,b=y+w.k[1]+83,c=z+w.k[2]+83;
            if(w.op==0){b+=a;c+=b;a+=c;}
            if(w.op==1){a+=c;c+=b;b+=a;}
            int id=((a%83)*83+(b%83))*83+c%83;
            images[i][id/64]|=Word(1)<<(id%64);
        }
        for(int h=0;h<L;h++){
            Word mask=~Word(0);
            for(int j=0;j<3;j++) mask&=inverse_masks[w.op][j][w.k[j]][h];
            assert(images[i][h]==mask);
        }
    }
    for(int a=0;a<18;a++) for(int b=a+1;b<18;b++){
        for(int h=0;h<L;h++){
            Word both=images[a][h]&images[b][h];
            if(both && !lo) possible[0][a][b][t]=true;
            if(both & legal[h]){
                possible[lo?2:1][a][b][t]=true;
                break;
            }
        }
        if(!lo && a%3==0 && b%3==1 && arms[a].k[2]+arms[b].k[0]<25)
            assert(!possible[0][a][b][t]);
        if(!lo && b%3==0 && a%3==1 && arms[b].k[2]+arms[a].k[0]<25)
            assert(!possible[0][a][b][t]);
    }
}
int main(){
    for(auto& a:arms) cin>>a.op>>a.words[0]>>a.words[1]>>a.words[2];
    for(int lo:{0,-15}){
        prep(lo);
        for(int t=0;t<210;t++) compute(lo,t);
    }
    for(int i=0;i<18;i++) for(int j=i+1;j<18;j++) for(int k=0;k<3;k++){
        for(auto x:possible[k][i][j]) cout<<int(x);
        cout<<'\n';
    }
}
