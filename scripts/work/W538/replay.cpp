// Independent cost computation. Only repeated ranks in the maximum
// possible endpoint windows can contribute to the edit count.
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>
#include <cassert>
#include <array>
using namespace std;
using Text=string;
vector<Text> generate(string s,bool right){
    vector<Text> out;
    s+='_';
    int n=count(s.begin(),s.end(),'_');
    for(int m=0;m<(1<<n);m++){
        string t;
        int k=0;
        for(char c:s)if(c!='_'||((m>>(k++))&1))t+=c;
        if(right)reverse(t.begin(),t.end());
        t.resize(40,'_');
        out.push_back(t);
    }
    return out;
}
int main(){
    int n[9],stop[9][3];
    for(int i=0;i<9;i++){
        cin>>n[i]>>stop[i][1]>>stop[i][2];stop[i][0]=n[i];
    }
    string line;
    getline(cin,line);
    for(int i=0;i<26;i++)getline(cin,line);
    string words[]={"NOITA_ON_TQYNNQ_SALAISUUKSIA","ONKO_KAIKKI_SALAISUUDET_JO_PALJASTETTU"};
    vector<string> left[2],right[2];
    for(int i=0;i<2;i++){
        left[i]=generate(words[i],false);
        right[i]=generate(words[1-i],true);
    }
    for(int k=0;k<1999;k++){
        int best[2]={60,60};
        for(int i=0;i<9;i++){
            int y[140];
            for(int j=0;j<n[i];j++)cin>>y[j];
            assert(cin);
            for(int e:stop[i])if(e>=59)for(int o=0;o<2;o++){
                vector<int> at[83];
                for(int j=0;j<int(words[o].size())+1;j++)at[y[j]].push_back(j);
                for(int j=0;j<int(words[1-o].size())+1;j++)at[y[e-1-j]].push_back(40+j);
                vector<vector<int>> groups;
                for(auto& v:at)if(v.size()>1)groups.push_back(v);
                for(auto& a:left[o])for(auto& b:right[o]){
                    int sum=0;
                    for(auto& g:groups){
                        char vals[80];
                        int n=0,mode=0;
                        for(int p:g){
                            char c=p<40?a[p]:b[p-40];
                            if(c=='_')continue;
                            vals[n++]=c;
                            mode=max(mode,int(count(vals,vals+n,c)));
                        }
                        sum+=n-mode;
                        if(sum>=best[o])break;
                    }
                    best[o]=min(sum,best[o]);
                }
            }
        }
        cout<<best[0]<<' '<<best[1]<<'\n';
    }
}
