#pragma once
// Decide whether q columns have union size <= m. Output witnesses only for column subsets.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using Bits = unsigned __int128;
using Clock = chrono::steady_clock;
int width(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Column { Bits b; int id; };
