#include "ordinal.hpp"
int main(){
    constexpr int p=2147483647;
    int checked=0;
    for(int m=1;m<=82;m++) for(int r:{0,1}){
        assert(bin(1,m,p,r)==0 && bin(p-1,m,p,r)==m-1);
        for(int i=1;i<m;i++){
            int last=U(p)*(2*i-r)/(2*(m-r));
            for(int s=last-1;s<=last+2;s++){
                assert(bin(s,m,p,r)==i-(s<=last));
                ++checked;
            }
        }
    }
    std::cout<<checked<<'\n';
}
