// Read ranks and masks emitted by homophones.py. No decoding.
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>
#include <cassert>
#include <chrono>
using namespace std;
using Wire=vector<int>;
using Masks=vector<string>;
int n[9],cuts[9][3];
Masks masks[2];
string names[]={"E1","W1","E2","W2","E3","W3","E4","W4","E5"};
string labels[]={"last","full","physical"};
string order[]={"AB","BA"};
int cost(const Wire& y,int i,const string& a,int j,const string& b){
    unsigned char cnt[83][26]={},hi[83]={};
    int c=0;
    for(const string* w:{&a,&b}){
        int l=w==&a?i:j;
        for(char x:*w){
            int r=y[l++];
            if(x=='_')continue;
            if(++cnt[r][x-'A']>hi[r])++hi[r];else ++c;
        }
    }
    return c;
}
bool ok(const Wire& y,int i,const string& a,int j,const string& b){
    char prev[83]={};
    for(const string* w:{&a,&b}){
        int l=w==&a?i:j;
        for(char x:*w){
            int r=y[l++];
            if(x=='_')continue;
            if(prev[r] && prev[r]!=x)return false;
            prev[r]=x;
        }
    }
    return true;
}
bool pairs(const Wire& y,int i,const string& a,int j,const string& b){
    int n=a.size(),m=n+b.size();
    auto r=[&](int k){return k<n?y[i+k]:y[j+k-n];};
    auto c=[&](int k){return k<n?a[k]:b[k-n];};
    for(int u=0;u<m;u++)if(c(u)!='_')
        for(int v=0;v<u;v++)if(r(u)==r(v)&&c(v)!='_'&&c(v)!=c(u))return false;
    return true;
}
void scan(const Wire& y,int id,int o,int spaces){
    int N=y.size(),singles[2]={},survive[2]={},total=0,hits=0,stems=0;
    vector<pair<int,int>> locations;
    vector<pair<int,string>> live[2];
    for(int s=0;s<2;s++){
        for(auto& a:masks[o^s]){
            if(a.back()=='_'||(!spaces&&a.find('_')!=string::npos))continue;
            for(int i=0;i+(int)a.size()<=N;i++){
                ++singles[s];
                bool pass=ok(y,i,a,0,"");
                assert(pass==pairs(y,i,a,0,""));
                if(pass){++survive[s];live[s].emplace_back(i,a);}
            }
        }
    }
    for(auto& a:masks[o])for(auto& b:masks[1-o]){
        if(a.back()=='_'||b.back()=='_')continue;
        if(!spaces&&(a.find('_')!=string::npos||b.find('_')!=string::npos))continue;
        int d=N-a.size()-b.size();
        if(d>=0)total+=(d+1)*(d+2)/2;
    }
    for(auto& [i,a]:live[0])for(auto& [j,b]:live[1]){
        if(i+(int)a.size()>j)continue;
        bool pass=ok(y,i,a,j,b);
        assert(pass==pairs(y,i,a,j,b));
        if(!pass)continue;
        hits++;
        locations.emplace_back(i,j);
        int u=i+a.find("SALAISUU"),v=j+b.find("SALAISUU");
        assert(u>=i&&v>=j);
        if(equal(y.begin()+u,y.begin()+u+8,y.begin()+v))stems++;
    }
    sort(locations.begin(),locations.end());
    int loc=unique(locations.begin(),locations.end())-locations.begin();
    cout<<"[\""<<order[o]<<"\",\""<<names[id]<<"\","<<spaces<<","<<singles[0]<<","<<survive[0]<<","<<singles[1]<<","<<survive[1]<<","<<total<<","<<hits<<","<<loc<<","<<stems<<"]";
}
int main(){
    auto start=chrono::steady_clock::now();
    for(int i=0;i<9;i++){
        cin>>n[i]>>cuts[i][1]>>cuts[i][2]; cuts[i][0]=n[i];
    }
    for(auto& v:masks){int k;cin>>k;v.resize(k);for(auto& s:v)cin>>s;}
    for(int k=0;k<24;k++){
        int o;string a,b;cin>>o>>a>>b;
        Wire y(a.size()+b.size()+2);
        for(int z=0;z<2;z++){
            for(int& i:y)cin>>i;
            int j=a.size()+2;
            assert(ok(y,0,a,j,b)==!z&&pairs(y,0,a,j,b)==!z);
            assert(cost(y,0,a,j,b)==z);
        }
    }
    int obs[2]={},tail[4]={},hist[4][60]={};
    bool first=true;
    for(int k=0;k<=1998;k++){
        Wire y[9];
        for(int i=0;i<9;i++){y[i].resize(n[i]);for(int& x:y[i])cin>>x;}
        assert(cin);
        if(!k){
            cout<<"{\"free\":[";
            for(int o=0;o<2;o++)for(int s=0;s<2;s++)for(int i=0;i<9;i++){
                if(i||o||s)cout<<",";
                scan(y[i],i,o,s);
            }
            cout<<"],\"anchors\":[";
        }
        for(int o=0;o<2;o++){
            int mn=60;
            for(int i=0;i<9;i++)for(int l=0;l<3;l++){
                int e=cuts[i][l],best=60,ties=0;
                for(auto& a:masks[o])for(auto& b:masks[1-o]){
                    if(int(a.size()+b.size())>e)continue;
                    int c=cost(y[i],0,a,e-b.size(),b);
                    if(c<best){best=c;ties=0;}
                    ties+=c==best;
                }
                if(!k&&ties){
                    if(!first)cout<<",";
                    first=false;
                    cout<<"[\""<<order[o]<<"\",\""<<names[i]<<"\",\""<<labels[l]<<"\","<<best<<","<<ties<<"]";
                }
                mn=min(mn,best);
            }
            if(!k){obs[o]=mn;continue;}
            int r=2*(k>999)+o;
            ++hist[r][mn];tail[r]+=mn<=obs[o];
        }
    }
    cout<<"],\"tails\":{";
    for(int r=0;r<4;r++){
        if(r)cout<<",";
        cout<<"\""<<(r>=2?"row":"N1")<<order[r%2]<<"\":{\"obs\":"<<obs[r%2]<<",\"p\":"<<(tail[r]+1)/1000.<<",\"hist\":{";
        bool comma=false;
        for(int i=0;i<60;i++)if(hist[r][i]){
            if(comma)cout<<",";
            cout<<"\""<<i<<"\":"<<hist[r][i];comma=true;
        }
        cout<<"}}";
    }
    cout<<"},\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
