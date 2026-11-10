// Independent counting audit: membership in a bounded factoradic naming set.
// No ciphertext, plaintext or decoder code is used here.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
using namespace std;
int main(int argc,char**argv){
 if(argc!=5)return 2;ifstream primary(argv[1],ios::binary),bf(argv[2],ios::binary);uint64_t count=stoull(argv[3]);array<unsigned char,83>base{},p{};bf.read((char*)base.data(),83);if(!bf)return 3;int digits=0;uint64_t prod=1;while(prod<count){prod*=83-digits;digits++;}uint64_t total=0,hits=0;
 while(primary.read((char*)p.data(),83)){total++;auto pool=base;int size=83;uint64_t rank=0,mul=1;bool ok=true;
  for(int i=0;i<digits;i++){int j=0;while(j<size&&pool[j]!=p[i])j++;if(j==size){ok=false;break;}rank+=mul*j;mul*=size;for(int q=j;q+1<size;q++)pool[q]=pool[q+1];size--;if(rank>=count){ok=false;break;}}
  if(ok){for(int j=0;j<size;j++)if(p[digits+j]!=pool[j]){ok=false;break;}}
  if(ok)hits++;
 }
 ofstream out(argv[4]);out<<"{\"primary_distinct\":"<<total<<",\"factoradic_count\":"<<count<<",\"overlap\":"<<hits<<",\"digits\":"<<digits<<"}\n";
}
