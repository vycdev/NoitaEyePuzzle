#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Schedule{
    int initial[45],source[135],slot[135];
    bool plain;
    Schedule(string d,int o,int r,int s,int f):plain(f){
        if(r)reverse(d.begin(),d.end());
        int count[5]={};
        vector<int> times[5];
        for(int j=0;j<5;j++){
            string w=string("eyespot_")+char('a'+j);
            if(s)reverse(w.begin(),w.end());
            for(int i=0;i<9;i++)initial[j*9+i]=w[i]%83;
        }
        for(int t=0;t<135;t++){
            int j=(d[t%d.size()]+o)%5;
            slot[t]=9*j+(count[j]++%9);
        }
        for(int j=0;j<5;j++){
            for(int t=0;t<135;t++)if((d[t%d.size()]%5+o)%5==j)times[j].push_back(t);
            for(int i=0;i<int(times[j].size());i++){
                int rank=(i==8?'a'+j:int("eyespot_"[i%8]));
                if(s && i<9)rank=i==0?'a'+j:int("eyespot_"[8-i]);
                source[times[j][i]]=i<9?-1-rank%83:times[j][i-9];
            }
        }
    }
    int score(const unsigned char *w,int n)const{
        int q[45];copy(initial,initial+45,q);
        int a=0,run=0;
        for(int j=0;j<n;j++){
            int &head=q[slot[j]];
            int p=w[j]-head;
            if(p<0)p+=83;
            head=plain?p:w[j];
            run=p<30?run+1:0;
            a=max(a,run);
        }
        int last=-1,b=0;
        unsigned char p[135];
        for(int j=0;j<n;j++){
            int u=source[j];
            p[j]=(83+w[j]-(u<0?-1-u:(plain?p[u]:w[u])))%83;
            if(p[j]>29)last=j;
            b=max(b,j-last);
        }
        assert(a==b);
        return a;
    }
};
int main(){
    vector<Schedule> menu;
    for(string d:{"book_s_a","tripping_extreme"})for(int o=0;o<5;o++)
        for(int r:{0,1})for(int s:{0,1})for(int f:{0,1})menu.emplace_back(d,o,r,s,f);
    unsigned char packet[1018];
    for(int i=0;i<105;i++){
        for(int j=0;j<200;j++){
            cin.read(reinterpret_cast<char*>(packet),1018);
            assert(cin);
            int top=0;
            for(auto &plan:menu){
                int pos=0,score=0;
                for(int n:{97,101,116,100,135,122,117,118,112}){
                    score=max(score,plan.score(packet+pos,n));
                    pos+=n;
                }
                assert(pos==1018);
                if(!j)cout<<score<<" ";
                top=max(top,score);
            }
            if(j)cout<<top<<" ";
            else cout<<"\n";
        }
        cout<<endl;
    }
}
