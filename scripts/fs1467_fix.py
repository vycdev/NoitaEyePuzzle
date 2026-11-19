"""Use local subset-union tables in the expensive stride composition passes."""

VERDICT = "COST"
description = (
    "On non-floor reader layouts, reuse exact four-bit subset unions of stable "
    "composition operands for broad domains. Keep direct bit scans for sparse domains. "
    "Apply the original reductions in the same order and leave frontier priority unchanged."
)

WIDE_COMPOSITION = """ bool composition_table(int b,bool bi,int f,bool fi,int c,bool ci){
  // These are three distinct permutations: parent, move, and child.
  const Mask* parent=d.data()+ix(b,0,bi);
  const Mask* parent_inverse=d.data()+ix(b,0,!bi);
  const Mask* move=d.data()+ix(f,0,fi);
  const Mask* move_inverse=d.data()+ix(f,0,!fi);
  const Mask* child=d.data()+ix(c,0,ci);
  CompositionUnion forward(parent,n,full,composition_table_hits);
  CompositionUnion backward(parent_inverse,n,full,composition_table_hits);
  // Only the move and child are reduced here. Both parent tables stay valid.
  for(int p=0;p<n;++p){
   const Mask options=move[p],targets=child[p];
   Mask kept=0,supported=0;
   if(targets==full||pc(targets)<pc(options)||pc(options)>2*forward.chunks()){
    kept=targets==full?options:options&backward(targets);
    supported=forward(kept);
   }else{
    for(Mask pending=options;pending;pending&=pending-1){
     const int cell=bit(pending);
     if(parent[cell]&targets){kept|=Mask(1)<<cell;supported|=parent[cell];}
    }
   }
   if(!reduce(ix(f,p,fi),kept)||!reduce(ix(c,p,ci),supported))return false;
  }
  // Child and inverse move are stable after the first loop.
  CompositionUnion result(child,n,full,composition_table_hits);
  for(int s=0;s<n;++s){
   if(!reduce(ix(b,s,bi),result(move_inverse[s])))return false;
  }
  return true;
 }
"""


def apply_fix(source):
    def replace(before, after):
        nonlocal source
        if source.count(before) != 1:
            raise ValueError(f"Expected one composition anchor: {before}")
        source = source.replace(before, after)

    replace('#include "nc1393_fast.h"', '#include "nc1393_fast.h"\n#include "fs1467_wide.h"')
    replace(" string reader_path;", " string reader_path;\n bool non_floor_layout=false;\n uint64_t composition_table_hits=0;")
    anchor = " bool composition(int b,bool bi,int f,bool fi,int c,bool ci){"
    replace(anchor, WIDE_COMPOSITION + anchor)
    # In the instrumented build, the wrapper retains the same timed scope
    # around either implementation.
    replace("  // C=B o F.", "  if(non_floor_layout&&b!=f&&b!=c&&f!=c)return composition_table(b,bi,f,fi,c,ci);\n  // C=B o F.")
    replace("  makecatalogue();\n", """  for(int x=0;x<a;++x)non_floor_layout|=readers[x]!=n*x/a;
  makecatalogue();
""")
    replace('  o<<"{\\"scored_enqueues\\":"',
            '  o<<"{\\"composition_table_hits\\":"<<composition_table_hits<<",\\"scored_enqueues\\":"')
    return source
