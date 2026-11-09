// Input/output shell only; Python independently exhausts finite permutations.
#include "json.hpp"
#include <fstream>
#include <iostream>
#include <vector>
using J=nlohmann::json;using B=unsigned __int128;
static B bit(int i){return B(1)<<i;}
static int pop(B b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
static int first(B b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
#include "tk1234_support.inc"
int main(int argc,char**argv){J data;std::ifstream(argv[1])>>data;J results=J::array();for(auto item:data){int n=item.size();std::vector<B> in(n),out;for(int p=0;p<n;p++)for(int v:item[p])in[p]|=bit(v);uint64_t calls=0;bool ok=tc2_support(in,out,n,calls);J rows=J::array();if(ok)for(B b:out){J row=J::array();while(b){int v=first(b);b&=b-1;row.push_back(v);}rows.push_back(row);}results.push_back(J{{"feasible",ok},{"rows",rows}});}std::ofstream(argv[2])<<results.dump(2);}
