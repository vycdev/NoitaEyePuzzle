#include <iostream>
#include <random>
int main(int argc,char**argv){std::mt19937_64 r(std::stoull(argv[1]));int n=std::stoi(argv[2]);for(int j=0;j<128;j++){if(j)std::cout<<",";std::cout<<r()%n;}std::cout<<"\n";}
