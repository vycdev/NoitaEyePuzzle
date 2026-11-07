"""Explicit pre-probe naming amendment; fixed-coordinate record retained."""
from m100_1169_common import *
from m100_1169_models import DESIGNS,paid_count,key_count

def main():
    clock('naming_amend_before');p=R/'PROPOSALS1169.json';old=read(p);write(R/'PROPOSALS_FIXED_NAMING_INITIAL1169.json',old)
    table=read(R/'KILL_TABLE1169.json');write(R/'ADMISSION_FIXED_NAMING1169.json',table)
    rows=[]
    ns=dict(globals());defs(ROOT/'scripts/m98_1158_stage1.py',{'conditional_count'},ns)
    for item in old['proposals']:
        if item['id'] not in DESIGNS:continue
        name=item['id'];N=paid_count(name)*math.factorial(83)
        e49=math.log10(N)+49*math.log10(27/83);e1027=math.log10(N)+1027*math.log10(27/83)
        base=ns['conditional_count'](name,0);conditional=base['log10_expected_classes_upper']+math.lgamma(84)/math.log(10)+math.log10(paid_count(name)/key_count(name))
        assert e49>=0 and e1027<=-6 and conditional<=-6
        item['encrypter']+=' Finally apply one arbitrary shared glyph permutation sigma in S83, after all body charts.'
        item['key_space']+=' *83!';item['naming_bits']=math.lgamma(84)/math.log(2);item['bits_to_deduce']+=item['naming_bits'];item['naming_scope']='Arbitrary common83-label permutation is paid and hidden in C24/C12/M24/R. A/N supply it. Fixed numeric/source bank is still declared, not learned.'
        item['decoder']+=' When naming is hidden, branch on the83 inverse glyph coordinates plus shared phase parameters using exact finite CP-SAT constraints; its full-size cost is experimentally unknown, not inferred from the supplied-naming path.'
        rows.append(dict(id=name,paid_keys=str(N),mechanical_bits=item['mechanical_bits'],naming_bits=item['naming_bits'],iid_log10_paid49=e49,iid_log10_all_text_classes_upper1027=e1027,opening_conditioned_log10_classes_upper=conditional,admitted=True,proof='Exact paid tuples. All-text class count is at most paid count; no alias/gauge discount is claimed. A rigorous upper bound below the unchanged COUNTGATE threshold suffices. Each fixed key has27nextglyphs. Common renaming preserves support, doubles, tree/mask, full source witness, certified-core arrows and square counts. Identity sigma extends every recorded physical witness; source/core outcomes are not reselected.',empirical_horizons='Earlier fixed-naming diagnostic horizons are retained only in ADMISSION_FIXED_NAMING1169 and are not transferred to this enlarged model. Free-naming matched random horizons are measured in Stage5.'))
    write(p,old);write(R/'NAMING_AMENDMENT1169.json',dict(before_any_recovery_probe_or_ladder=True,rows=rows,reason='The requested naming-hidden ladder must test a paid83-label permutation, not merely withhold a fixed public coordinate convention.',scope='New enlarged hypothesis frozen before recovery development. Historical fixed-naming admission and any implementation errors are preserved; no old result is regraded as unknown-naming recovery.'))
    checkpoint('pre-probe explicit83-factorial naming amendment and exact count upper bounds')
if __name__=='__main__':main()
