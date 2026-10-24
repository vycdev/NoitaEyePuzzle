# Source and algorithm attribution

The Noita coordinate initializer and integer draw are derived from the retained
[local MIT-licensed port](../../scripts/noita_native_rng.py), itself derived from
vitaminmoo/noita-tools revision `5fc3513393dea45efabf33e57b1a61d03e6a02b8`.
Source-derived portions: Copyright (c) 2026 Graham Forest.

The LuaJIT numeric-seed Tausworthe algorithm follows LuaJIT's `lib_math.c`,
`lj_prng.c` and `lj_prng.h`. Copyright (C) 2005-2026 Mike Pall.
Exact fetched bytes, URLs and hashes are recorded in SOURCES.json.

The following MIT permission applies to these source-derived portions:

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

The independently written MT19937/array-seed implementation uses the published
Matsumoto--Nishimura algorithm and reference vectors, and is checked against
`std::mt19937` and CPython. The reference implementation is attributed to
Makoto Matsumoto and Takuji Nishimura (1997-2002):
<https://www.math.sci.hiroshima-u.ac.jp/m-mat/MT/MT2002/emt19937ar.html>.
CPython's source and tests are under the PSF license; Microsoft STL's source
is under Apache-2.0 with the LLVM exception. Neither library's complete source
is redistributed here; fetched reference text remains ignored and hashed.

These are implementation references and researcher hypotheses. They do not
authenticate the Eye authoring algorithm or a live/October-2020 Noita RNG.
