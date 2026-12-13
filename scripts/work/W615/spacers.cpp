#define PROJECTION
#include "omit_check.cpp"
int main(){
    int n;
    while(cin>>n){
        vector<int> x(n);
        for(int& v:x)cin>>v;
        Scan scan(x);
        string t;
        cin>>t;
        int m=count(t.begin(),t.end(),'-');
        for(int mask=0;mask<(1<<m);++mask){
            string s;
            int k=0;
            for(char c:t){
                if(c!='-')s+=c;
                else{
                    if((mask>>k)&1)s+=char('a'+k);
                    ++k;
                }
            }
            cout<<int(scan.test(s));
        }
        cout<<endl;
    }
}
