#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

int main(){
    vector<vector<int>> keys;
    // Å Ä Ö occupy 26,27,28.
    for(vector<int> word : vector<vector<int>>{
        {20,17,14,18,18,8,11,12,27,13,11,20,14,13,19,8,0,13,18,0},
        {18,24,11,19,27,14,11,8,18,8,11,12,8,4,13,21,27,11,8,19,18,4}}){
        int m=word.size();
        for(int s:{1,-1})for(int d:{1,-1})for(int p=0;p<m;p++){
            vector<int> shifts;
            for(int t=0;t<135;t++) shifts.push_back((83+s*word[(p+(m+d)*t)%m])%83);
            keys.push_back(shifts);
        }
    }
    bool allowed[83][83];
    for(int x=0;x<83;x++)for(int k=0;k<83;k++){
        int y=(x+83-k)%83;
        // rank 30 equals ASCII 33.
        allowed[x][k]=y<30 || y>=68 || string(",.?!:;'-\"").find(char(y+3))!=string::npos;
    }
    int n;
    while(cin>>n){
        vector<int> row(n),pos(n),rev(n),seq(n);
        for(int &x:row) cin>>x;
        array<int,6> loss,span{};
        loss.fill(n);
        array<int,4> literal{};
        for(int step=0;step<n;step++){
            int length=n/gcd(step,n);
            for(int start=0;start<n;start++){
                for(int t=0;t<n;t++){
                    pos[t]=(start+t/length+step*(t%length))%n;
                    rev[pos[t]]=t;
                }
                for(int mode=0;mode<2;mode++){
                    for(int i=0;i<n;i++)seq[i]=row[mode?rev[i]:pos[i]];
                    int extra=-1;
                    if(!mode&&!start){
                        if(step==20)extra=2;
                        if(step==n-20)extra=3;
                        if(step==22)extra=4;
                        if(step==n-22)extra=5;
                    }
                    int id=0;
                    for(const auto &key:keys){
                        int errors=0,run=0,best=0;
                        for(int t=0;t<n;t++){
                            bool b=allowed[seq[t]][key[t]];
                            errors+=!b;
                            run=b?(run+1):0;
                            best=max(best,run);
                        }
                        loss[mode]=min(loss[mode],errors);
                        span[mode]=max(span[mode],best);
                        if(extra>=0){
                            loss[extra]=min(loss[extra],errors);
                            span[extra]=max(span[extra],best);
                            if(id==(extra<4?80:0))literal[extra-2]=errors;
                        }
                        id++;
                    }
                }
            }
        }
        for(int i=0;i<6;i++)cout<<loss[i]<<" "<<span[i]<<" ";
        for(int x:literal)cout<<x<<" ";
        cout<<endl;
    }
}
