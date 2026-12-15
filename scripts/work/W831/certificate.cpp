// Independent W831 certificate. Run from the repository root with no arguments.
// Only the three raw pairs of windows in test() and the shuffle matter.
// There are no assumptions about earlier letter ties, bars or later labels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
using namespace std;

using Card = uint8_t;
using Perm = array<Card,83>;
constexpr int64_t P=2147483647;
constexpr int last=96;
Card panel[9][last+1],start_at[last+1];
int64_t draws[last][2];
Perm undo[2][last];

void input(){
    const string names[]={"east1","west1","east2","west2","east3","west3","east4","west4","east5"};
    int lengths[9]={};
    ifstream f("data/derived/trigrams.csv");
    string line,id,index,row,kind,digits,value;
    getline(f,line);
    while(getline(f,line)){
        istringstream stream(line);
        for(string* part:{&id,&index,&row,&kind,&digits,&value})getline(stream,*part,',');
        int p=find(begin(names),end(names),id)-begin(names),c=stoi(index);
        assert(p<9 && c==lengths[p] && digits.size()==3);
        lengths[p]++;
        int x=0;
        for(char d:digits){assert('0'<=d && d<='4');x=5*x+d-'0';}
        assert(x<83 && x==stoi(value));
        if(c<=last)panel[p][c]=x;
    }
    assert(accumulate(begin(lengths),end(lengths),0)==1036);
    assert(lengths[1]>82 && lengths[2]>92 && lengths[4]>86 && lengths[7]>92 && lengths[8]>96);
}

void reset(int stop,int64_t expected){
    int64_t state=234899046;
    auto next=[&](){return state=state*16807%P;};
    auto swap_draw=[&](Perm &a,int i){
        int j=(2*i*next()+P)/(2*P);
        swap(a[i],a[j]);
    };
    Perm deck;
    iota(deck.begin(),deck.end(),0);
    for(int k=0;k<stop;k++)swap_draw(deck,82-k);
    for(int i=0;i<9;i++)assert(deck[i+74]==panel[i][0]);
    assert(state==expected);
    for(int t=0;t<last;t++){
        Perm &q=undo[1][t];
        iota(q.begin(),q.end(),0);
        for(int i=82;i>0;i--){
            swap_draw(q,i);
            if(i==82)draws[t][0]=state;
            if(i==1)draws[t][1]=state;
        }
        for(int i=0;i<83;i++)undo[0][t][q[i]]=i;
    }
}
bool same(int p,int a,int q,int b,int n,int inv,int frame){
    // Identical actions preserve the map between corresponding deck slots.
    // These are even offsets. A repeat on either side must recur on both.
    Card left[83]={},right[83]={};
    for(int j=0;j<n;j++){
        int x=undo[inv][start_at[a+j-frame]][panel[p][a+j]];
        int y=undo[inv][start_at[b+j-frame]][panel[q][b+j]];
        if(left[x]!=right[y])return false;
        left[x]=right[y]=j+1;
    }
    return true;
}
void test(int inv,int frame,uint64_t &shorter,uint64_t &all){
    if(!same(1,64,2,74,19,inv,frame))return;  // W1 / E2
    if(!same(4,67,8,77,20,inv,frame))return;  // E3 / E5
    if(!same(7,72,8,70,20,inv,frame))return;  // W4 / E5
    ++shorter;
    all+=same(7,72,8,70,21,inv,frame);
}
int main(){
    input();
    uint64_t settings=0,all=0,shorter=0;
    for(int stop:{9,82,83}){
        reset(stop,stop==9?1465118639:(stop==82?278659395:1914101305));
        for(int j:{0,1})for(int round:{0,1})for(int q:{4,5,6}){
            int bin[last],size=1;
            for(int t=0;t<last;t++)bin[t]=((q-round)*draws[t][j]+round*(P/2))/P;
            for(int i=0;i<q;i++)size*=15;
            for(int code=0;code<size;code++){
                int length[6],v=code;
                for(int i=0;i<q;i++){length[i]=2+v%15;v/=15;}
                for(int s=0,e;s<last;s=e){
                    e=min(last,s+length[bin[s]]);
                    if(e>61)fill(start_at+s,start_at+e,s);
                }
                for(int frame:{1,3})for(int inv:{0,1})test(inv,frame,shorter,all);
                settings+=4;
            }
        }
    }
    cout<<"settings "<<settings<<" pass59 "<<shorter<<" pass60 "<<all<<endl;
    assert(settings==585630000 && shorter==40 && all==0);
}
