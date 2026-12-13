// Shortest synchronizing words over the nonzero mod-41 symbols.
#include <vector>
#include <unordered_set>
#include <algorithm>
#include <iostream>
#include <cassert>
#include <ctime>
using namespace std;
using Mask=unsigned long long;
constexpr int cap=2000000;
Mask bit(int i){return Mask(1)<<i;}
struct Node{Mask set;int parent,letter;};
Mask image[82][40];
void bfs(int a,int b,bool rev){
    Mask full=0;
    for(int p=0;p<82;p++)full|=bit((a*p+b)%40);
    for(int z=1;z<82;z++)if(z!=41){
        fill(image[z],image[z]+40,0);
        int i=0;
        for(int m=1;m<82;m+=2)if(m!=41){
            if(full&bit(i)){
                int x=0;
                if(!rev){while((m*x)%82!=z)x++;}
                else{
                    int r=0;
                    while(r!=z){r=(r+m)%82;x++;}
                }
                int j=(a*x+b)%40;
                if(rev)image[z][j]|=bit(i);
                else image[z][i]=bit(j);
            }
            i++;
        }
    }
    vector<Node> q;
    unordered_set<Mask> seen;
    auto add=[&](Mask s,int j,int z){if(seen.insert(s).second)q.push_back({s,j,z});};
    if(!rev)add(full,-1,0);
    else for(int i=0;i<40;i++)if(full&bit(i))add(bit(i),-1,0);
    int begin=0;
    for(int d=1;d<=12;d++){
        int end=q.size();
        for(int j=begin;j<end;j++){
            Mask state=q[j].set;
            for(int z=1;z<82;z++)if(z!=41){
                Mask v=0;
                for(Mask s=state;s;s&=s-1)v|=image[z][__builtin_ctzll(s)];
                if(!v)continue;
                if(rev?v==full:(v&(v-1))==0){
                    vector<int> path={z};
                    for(int p=j;q[p].parent>=0;p=q[p].parent)path.push_back(q[p].letter);
                    if(!rev)reverse(path.begin(),path.end());
                    assert(path.size()==d);
                    cout<<d<<" "<<q.size();
                    for(int x:path)cout<<" "<<x;
                    cout<<"\n";return;
                }
                add(v,j,z);
                if(q.size()>=cap){cout<<-1<<" "<<q.size()<<"\n";return;}
            }
        }
        begin=end;
        if(q.size()==end){cout<<0<<" "<<q.size()<<"\n";return;}
    }
    cout<<-1<<" "<<q.size()<<"\n";
}
int main(){
    for(int a=1;a<=8;a++)for(int b=0;b<8;b++){
        bfs(a,b,false);bfs(a,b,true);
        cout.flush();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
