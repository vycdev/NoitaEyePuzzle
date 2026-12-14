// Prefix certificate for a lower bound on invalid suffix tetragrams.
// Two traversal orders and two state representations. Include complete
// words with fewer than two edits too (a stronger requirement).
#include <iostream>
#include <ctime>
#include <algorithm>
#include <cassert>
using namespace std;
using ll=long long;
int a,b,n,goal,w[136],x[136],slot[83][83],pool[83][82],undo[82][82];
ll visits,done[3];
void charge(){
    if((++visits & 1048575)==0 && double(clock())/CLOCKS_PER_SEC>=1499){
        cout<<"CAP\n";exit(0);
    }
}
bool walk(int t,int prev,int left,int bad,int last){
    for(;t<n;t++){
        int ref=t-1-(x[t-1]+a)%13;
        int offset=3280-17*t-a-b*x[max(0,ref)];
        if(left)for(int y=0;y<83;y++)if(y!=prev&&y!=w[t]){
            charge();
            x[t]=(offset+y-(y>prev))%82;
            int recent=x[t]>=29?t:last;
            int loss=bad+(t>=4&&recent>t-4);
            if(loss>=goal)done[left-1]++;
            else if(!walk(t+1,y,left-1,loss,recent))return false;
        }
        if(prev==w[t])return true;
        charge();
        x[t]=(offset+w[t]-(w[t]>prev))%82;
        if(x[t]>=29)last=t;
        if(t>=4&&last>t-4)bad++;
        if(bad>=goal){done[left]++;return true;}
        prev=w[t];
    }
    return false;
}
int cells[13];
bool check(int t,int u,int edits,int need){
    if(t==n)return false;
    int pos=t%13,p=(t+12)%13;
    int mask=t>=4&&max({cells[p],cells[(p+12)%13],cells[(p+11)%13]})>=29;
    int tap=cells[(p+13-(cells[p]+a)%13)%13];
    int shift=(a+b*tap+17*t)%82;
    int old=cells[pos];
    if(edits==2){
        if(w[t]==u)return true;
        charge();
        cells[pos]=undo[shift][slot[u][w[t]]];
        int cost=mask||(t>=4&&cells[pos]>28);
        if(need==cost)done[0]++;
        else if(!check(t+1,w[t],edits,need-cost))return false;
    }else{
        for(int r=81;r>=0;r--){
            charge();
            int y=pool[u][r];
            int e=edits+(y!=w[t]);
            cells[pos]=undo[shift][r];
            int cost=mask||(t>=4&&cells[pos]>28);
            if(need==cost)done[2-e]++;
            else if(!check(t+1,y,e,need-cost))return false;
        }
    }
    cells[pos]=old;
    return true;
}
int main(int argc,char** argv){
    for(int u=0;u<83;u++)for(int y=0,r=0;y<83;y++)if(y!=u){
        pool[u][r]=y;slot[u][y]=r++;
    }
    for(int r=0;r<82;r++)for(int y=0;y<82;y++)undo[r][(r+y)%82]=y;
    int k=0;
    while(cin>>a>>b>>goal>>n){
        for(int j=0;j<n;j++)cin>>w[j];
        fill(cells,cells+13,0);fill(done,done+3,0);
        visits=0;
        bool ok=argc==1?walk(1,w[0],2,0,0):check(1,w[0],0,goal);
        cout<<ok<<" "<<visits<<" "<<done[0]<<" "<<done[1]<<" "<<done[2]<<"\n";
        if(++k%40==0)cout.flush();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
