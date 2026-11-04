"""Descriptive menu-stratum aggregation, with no additional consumer calls."""
from rt1023_common import *
import collections
checkpoint('stage3_stratum_aggregation')
cm=read(OUT/'CONTRA_MAP1023.json');prefixes=read(GEN/'prefix_legalities.json');calls={}
for a in [27,30]:calls.update({r['name']:r for r in read(HIST/f'generated/EYE_CALLS_A{a}.json')})
rows=[]
for r in prefixes:rows.append({**r,'menu_kind':calls[r['original_name']]['entry_kind']})
strata=[]
for kind,a,menu_kind in sorted({(r['kind'],r['A'],r['menu_kind']) for r in rows}):
    selected=[r for r in rows if (r['kind'],r['A'],r['menu_kind'])==(kind,a,menu_kind)]
    counts=[sum(r['full_ciphertext_root_counts'][l]>0 for r in selected) for l in range(25)]
    strata.append({'input':kind,'A':a,'menu_kind':menu_kind,'entries':len(selected),'root_survivors_by_uniform_prefix':counts,'majority_cap':max(l for l,n in enumerate(counts) if n>len(selected)/2)})
combined=[]
for kind,menu_kind in sorted({(r['kind'],r['menu_kind']) for r in rows}):
    selected=[r for r in rows if (r['kind'],r['menu_kind'])==(kind,menu_kind)]
    counts=[sum(r['full_ciphertext_root_counts'][l]>0 for r in selected) for l in range(25)]
    combined.append({'input':kind,'menu_kind':menu_kind,'entries':len(selected),'root_survivors_by_uniform_prefix':counts,'majority_cap':max(l for l,n in enumerate(counts) if n>len(selected)/2)})
cm['full_ciphertext_root_strata']=strata;cm['full_ciphertext_root_menu_combined']=combined
cm['sampling_scope']='Eye sample balanced across alphabet and real/D1, not population-proportional. Null samples use independent frozen rank orders across their full menus. All pooled distributions are descriptive; no prevalence or Eye/null significance estimate is made.'
cm['map_verdict']='DESCRIPTIVE_ONLY' if cm['pilot_effect_separates'] else 'CONFIRMATION_ONLY_PILOT_NOT_SEPARATING'
cm['validated_death_depth_interpretation']=cm['pilot_effect_separates']
cm['interpretation_limit']='No accepted or correct opening length is established. Raw prefix curves count forced-root survival only. The planted pilot gate governs interpretation; a failed gate permits replay confirmation only.'
write(OUT/'CONTRA_MAP1023.json',cm)
write(OUT/'STRATA1023.json',{'status':'COMPLETE','full_ciphertext_root_strata':strata,'menu_combined':combined,'sampling_scope':cm['sampling_scope']})
