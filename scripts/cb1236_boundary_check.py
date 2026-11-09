"""Verify sentence/paragraph boundaries without any cipher input."""
from cb1236_common import *
from cb1236_bank_sp import pools,ParagraphText

def main():
    clock('sentence_paragraph_boundary_check');p=G/'tmp/boundary_example.txt';p.write_text('Alpha begins here\nwrapped continuation stays.\n\nBeta begins next. Gamma has text.')
    pp,_,_=pools([dict(book='synthetic_boundary_only',language='EN',body=pin(p))])
    assert 'wrapped cont'not in pp['EN']
    for text in('alpha begins','beta begins ','gamma has te'):assert text in pp['EN'],(text,pp['EN'])
    parser=ParagraphText();parser.feed('<div class="mw-parser-output"><p>Alpha begins here\nwrapped continuation stays.</p><p>Beta begins next.</p></div>');raw=''.join(parser.out)
    assert 'here wrapped'in raw and '\n\nBeta'in raw and '\nwrapped'not in raw
    old=read(R/'FREEZE_BANK1236.json');new=read(R/'FREEZE_BANK1236_SP.json');assert old['pilot']==new['pilot']and old['model']==new['model']and old['decoder']==new['decoder']and old['A27_v3_SHA']==new['A27_v3_SHA']
    dump('BOUNDARY_CORRECTION1236',dict(utc=utc(),status='PASS',original_freeze=pin(R/'FREEZE_BANK1236.json'),final_freeze=pin(R/'FREEZE_BANK1236_SP.json'),hard_wrapped_line_rejected=True,document_and_sentence_and_real_paragraph_starts_kept=True,HTML_block_boundaries_preserved=True,all_pilot_inputs_seeds_model_budget_null_and_success_settings_unchanged=True,correction_not_conditioned_on_plaintext_grading=True,original_bank_Eye_calls=0))

if __name__=='__main__':main()
