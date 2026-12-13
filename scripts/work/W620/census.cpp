#include <cassert>
#include <iostream>
#include <string>
using namespace std;
int main(int argc,char**){
    int n,expected,len,x[135],add[135],total=0;
    while(cin>>n>>expected>>len){
        for(int i=0;i<n;++i)cin>>x[i]>>add[i];
        string hex;
        cin>>hex;
        assert(hex.size()==size_t(2*len));
        const string digits="0123456789abcdef";
        string text;
        for(int i=0;i<len;++i)
            text+=char(16*digits.find(hex[2*i])+digits.find(hex[2*i+1]));
        int count=0;
        for(int s=0;s+n<=len;++s){
            int last=66,i=0;
            for(;i<n;++i){
                int y=(text[s+x[i]]+add[i])%83;
                if(last==y)break;
                last=y;
            }
            count+=(i==n);
            if(i==n && argc>1)cout<<s<<" ";
        }
        assert(count==expected);
        if(argc>1)cout<<'\n';
        ++total;
    }
    assert(total==900);
}
