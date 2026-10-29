"""Post-seal diagnostics only; never searches or changes a selected output."""
import json
from fractions import Fraction as Q
from common import ROOT,save,clock,canon
from solver270 import aligned_distance

def diagnose():
    rows=[]
    for tag in list(range(289100000,289100008))+[270400000,270400001]:
        stem=f'n9dev{tag}'
        packet=json.loads((ROOT/f'generated/solver/{stem}.input.json').read_text());p=packet['params']
        result=json.loads((ROOT/f'generated/solver/{stem}.output.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/{stem}.answer.json').read_text())
        true=canon(x for b in answer['plaintext'] for x in b);selected=canon(x for b in result['selected_text'] or [] for x in b)
        classes={tuple(v['plaintext']):v for v in result['classes']}
        row=dict(tag=tag,planted_class_discovered=true in classes,selected_class_discovered=selected in classes,classes=len(classes),ciphertext_distinct_labels=len(set(x for b in packet['ciphertext'] for x in b)))
        if true in classes:
            z=sum(Q(v['weight']) for v in classes.values())
            row.update(estimated_posterior_planted=float(Q(classes[true]['weight'])/z),estimated_posterior_selected=float(Q(classes[selected]['weight'])/z) if selected else None,planted_conditional_mass=str(classes[true]['importance_conditional_class_mass']))
        if selected:
            weights={t:Q(v['weight']) for t,v in classes.items() if Q(v['weight'])>0};z=sum(weights.values());radius=sum(p['lengths'])//50
            for name,center in [('planted',true),('selected',selected)]:
                near=[t for t in weights if aligned_distance(center,t,p['a'])<=radius]
                row[f'estimated_98ball_mass_{name}']=float(sum(weights[t] for t in near)/z);row[f'classes_in_98ball_{name}']=len(near)
        rows.append(row)
    return rows

def main():
    actual=diagnose();saved=json.loads((ROOT/'STALL_ATTRIBUTION.json').read_text())
    assert actual==saved['rows']
    save('STALL_DIAGNOSTIC_REPLAY.json',dict(status='PASS',rows=len(actual),no_new_search_or_selection=True,checkpoint=clock('stall_diagnostic_replay')))
    print(json.dumps(dict(status='PASS',rows=len(actual))))
if __name__=='__main__':main()
