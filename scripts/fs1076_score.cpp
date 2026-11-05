// Frozen character-language ranking of already complete legal puzzle sets.
#include <fstream>
#include <iostream>
#include <iomanip>
#include <vector>
#include <string>
int main(int argc,char**argv){int A=atoi(argv[2]),order=atoi(argv[3]);std::ifstream f(argv[1],std::ios::binary);std::vector<size_t>offset(order+1),powers(order+1,1);size_t total=0;for(int n=1;n<=order;n++){powers[n]=powers[n-1]*A;offset[n]=total;total+=powers[n];}std::vector<double>lp(total);f.read((char*)lp.data(),total*sizeof(double));if(!f)return 2;std::cout<<std::setprecision(17);int B;std::cin>>B;std::vector<int>lengths(B);for(int&n:lengths)std::cin>>n;std::string core,first;
 while(std::cin>>core>>first){size_t off=0;double score=0;for(int b=0;b<B;b++){size_t context=0;for(int t=0;t<lengths[b];t++){int a=(t?core[off+t]:first[b])-97;int n=std::min(order,t+1);context=(context*A+a)%powers[n];score+=lp[offset[n]+context];}off+=lengths[b];}std::cout<<score<<'\n';}
}
