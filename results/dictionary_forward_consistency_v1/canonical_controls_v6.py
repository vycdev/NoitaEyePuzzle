"""Exhaustive tiny canonical LZW decoder/encoder consistency check."""
from itertools import product

def decode(codes):
    d={0:'0',1:'1'}
    if not codes or codes[0] not in d:return None
    prev=d[codes[0]]; out=prev; novel=True; trace=[]; kw=[]
    for t,k in enumerate(codes[1:],1):
        if k in d: cur=d[k]; mode='known'
        elif k==len(d): cur=prev+prev[0]; mode='kwkwk';kw.append(t)
        else:return None
        extension=prev+cur[0]
        fresh=extension not in d.values()
        novel &= fresh
        trace.append({'transition':t,'previous_code':codes[t-1],'current_code':k,'mode':mode,'extension':extension,'new_index':len(d),'novel':fresh})
        # Decoding always appends at nextIndex; dict keys are integer indices.
        d[len(d)]=extension
        out+=cur;prev=cur
    return out,trace,novel,kw

def encode(text):
    d={'0':0,'1':1}
    if not text:return []
    w=text[0];out=[]
    for ch in text[1:]:
        if w+ch in d:w+=ch
        else:
            out.append(d[w]);d[w+ch]=len(d);w=ch
    out.append(d[w]);return out

def all_sequences(max_len=6):
    def rec(prefix,size,L):
        if len(prefix)==L:
            yield tuple(prefix);return
        for k in range(size+1):
            yield from rec(prefix+[k],size+(bool(prefix)),L)
    for L in range(1,max_len+1):
        # First code must be a seed code. Each later transition adds one dictionary entry.
        for first in (0,1):
            if L==1:yield (first,)
            else:yield from rec([first],2,L)

def run():
    seq_count=valid_count=novel_count=agree_count=kw_count=0
    first_kw=None; first_duplicate=None; examples=[]
    for codes in all_sequences(6):
        seq_count+=1; result=decode(codes)
        if result is None:raise AssertionError(('enumerator emitted unavailable stream',codes))
        text,trace,novel,kw=result
        recoded=encode(text);agrees=(recoded==list(codes))
        valid_count+=agrees;novel_count+=novel;agree_count+=(agrees==novel);kw_count+=bool(kw)
        if kw and first_kw is None:first_kw={'codes':codes,'decoded':text,'roundtrip':recoded,'trace':trace}
        if not novel and first_duplicate is None:first_duplicate={'codes':codes,'decoded':text,'roundtrip':recoded,'trace':trace}
        assert agrees==novel,(codes,text,recoded,trace,novel)
    witness=[0,1,0,3]; w=decode(witness)
    assert w and w[0]=='01010' and not w[2] and encode(w[0])!=witness
    assert len(set(zip(witness,witness[1:])))==len(witness)-1
    # Same predecessor, distinct successors with equal first symbols must duplicate an extension.
    bad_graph=[0,2,0,0]
    bad=decode(bad_graph)
    assert bad and not bad[2]
    # A different first symbol avoids this duplicate and remains canonical.
    good_graph=[0,2,0,1]
    good=decode(good_graph)
    assert good and good[2] and encode(good[0])==good_graph
    return {'status':'PASS_EXHAUSTIVE_TINY','maximum_length':6,'available_sequences_checked':seq_count,'canonical_valid_sequences':valid_count,'transition_novelty_sequences':novel_count,'roundtrip_vs_novelty_agreements':agree_count,'sequences_with_kwkwk':kw_count,'first_kwkwk_example':first_kw,'first_duplicate_extension_example':first_duplicate,'explicit_counterexample':{'codes':witness,'decoded':w[0],'greedy_reencode':encode(w[0]),'distinct_adjacent_pairs':True,'all_codes_available':True,'trace':w[1]},'same_predecessor_first_symbol_constraint':{'equal_first_symbol_stream':bad_graph,'equal_first_symbol_canonical':False,'trace':bad[1],'distinct_first_symbol_stream':good_graph,'distinct_first_symbol_canonical':True,'decoded':good[0]},'scope':'Generated controls only; fixed known index mapping and seed alphabet {0,1}; no actual messages.'}

if __name__=='__main__':
 import json
 from pathlib import Path
 Path(__file__).with_name('CONTROLS_RESULT_v5.json').write_text(json.dumps(run(),indent=2)+'\n')
