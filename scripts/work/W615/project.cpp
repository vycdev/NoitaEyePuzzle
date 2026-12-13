#define PROJECTION
#include "middle.cpp"
#include "omit_check.cpp"
int main(int argc,char** argv){
    vector<Scan> scans;
    for(int i=0;i<9;++i){
        int n;cin>>n;
        V row(n);for(int& v:row)cin>>v;
        scans.emplace_back(row);
    }
    int n;
    while(cin>>n){
        for(int i=0;i<n;++i){
            string t[3];
            for(string& s:t)cin>>s;
            int id=-1;
            for(int j:{4,5,7,6,2,8,1,3,0}){
                for(int h=0;h<3;++h){
                    auto &s=t[h];
                    bool ok=s=="-" || (argc==1?scans[j].test(s):Query(scans[j].y,{},s,false).solve());
                    if(ok){id=3*j+h;break;}
                }
                if(id!=-1)break;
            }
            cout<<id<<" ";
        }
        cout<<endl;
    }
}
