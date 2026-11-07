"""Post-run exact accounting for the frozen opening-conditioned random law.

This does not alter COUNTGATE1141's original iid definition or any frozen trial.
"""
from tc1154_source import *
from tc1154_controls import legal_count
from fractions import Fraction

def main():
    clock('stage5_conditioning_account_before');trie_cells=0;forks=[];fork_nodes=[];sites=[[None]*n for n in L]
    def walk(node,start):
        nonlocal trie_cells
        if isinstance(node,int):ids,end,children=[node],L[node],[]
        else:ids,end,children=node
        block=list(range(trie_cells,trie_cells+end-start));trie_cells+=end-start
        for b in ids:sites[b][start:end]=block
        if children:forks.append(len(children))
        firsts=[walk(child,end) for child in children]
        if children:fork_nodes.append(firsts)
        return block[0]
    walk(TOPO,0);assert trie_cells==918 and sorted(forks)==[2,2,3,3,3]
    rows=[]
    for i,n in enumerate([4,4,5,5,6,6]):
        key=uniform_key(1154009000+i,n,2);P=pulls(key['T'],n);total=0;accepted=0;crib_counts={j:0 for j in range(4)};reference=[[0,0,0],[0,1,0]]
        for root in range(n):
            for left in range(n):
                if left==root:continue
                for lastleft in range(n):
                    if lastleft==left:continue
                    for right in range(n):
                        if right in (root,left):continue
                        for lastright in range(n):
                            if lastright==right:continue
                            ct=[[root,left,lastleft],[root,right,lastright]];total+=1
                            pt=decode(ct,P,key['q'],n,2)
                            if pt is not None:
                                accepted+=1;assert physical(pt,key['T'],key['q'],n,2)==ct
                                for length in range(4):
                                    crib_counts[length]+=int(all(row[:length]==true[:length] for row,true in zip(pt,reference)))
        # Root then two distinct fork letters, each followed by one continuation.
        probability=Fraction(2,n)*Fraction(2,n-1)**4*Fraction(n-1,2)*Fraction(1,n-2)
        assert total==n*(n-1)**3*(n-2) and accepted==16 and Fraction(accepted,total)==probability
        assert crib_counts=={0:16,1:8,2:4,3:1}
        rows.append(dict(n=n,source_letters=2,seed=1154009000+i,conditional_packets=total,accepted=accepted,probability=str(probability),crib_counts=crib_counts))
    n,a=83,27;lgp=math.log10(a/n)+(trie_cells-1)*math.log10(a/(n-1));adjustments=collections.Counter()
    for children in forks:
        for k in range(1,children):
            lgp+=math.log10((a-k)/(n-1-k))-math.log10(a/(n-1));adjustments[k]+=1
    full=[]
    for radius in (2,4,6):
        K=legal_count(n,a,radius)**26*math.factorial(n)
        full.append(dict(radius=radius,log10_paid_keys=math.log10(K),log10_iid_expected_classes1027=math.log10(K)+1027*math.log10(a/n),log10_opening_conditioned_expected_global_map_classes=math.log10(K)+lgp))
    prices=[]
    for label,length,opening in [('R2',0,False),('R1_L12',12,False),('R1_L24',24,False),('R1_L49',49,False),('OPEN_L12',12,True),('OPEN_L24',24,True),('R0','full',False)]:
        known=set()
        for b,row in enumerate(sites):known.update(row if length=='full' else row[:min(length,OPEN[b]) if opening else length])
        counts=[len(known&set(group)) for group in fork_nodes];nonfork=len(known)-sum(counts)
        logprice=-nonfork*math.log10(a)-sum(sum(math.log10(a-j) for j in range(k)) for k in counts)
        prices.append(dict(label=label,supplied_body_cells=sum(len(row) if length=='full' else min(len(row),min(length,OPEN[b]) if opening else length) for b,row in enumerate(sites)),unique_trie_cells=len(known),known_nonfork_cells=nonfork,known_children_per_fork=counts,log10_crib_match_probability=logprice,TC4_log10_expected_classes=full[1]['log10_opening_conditioned_expected_global_map_classes']+logprice))
    write(R/'CONDITIONING_ACCOUNT1154.json',dict(status='PASS',posthoc_accounting_only=True,original_iid_recount_unchanged=True,trie_cells=trie_cells,duplicate_body_cells=1027-trie_cells,fork_sizes=forks,sibling_adjustment_counts=dict(adjustments),fixed_key_probability='(27/83)*(27/82)^917*((26/81)/(27/82))^5*((25/80)/(27/82))^3',log10_fixed_key_probability=lgp,full=full,reduced_packet_checks=rows,crib_prices=prices,crib_price_scope='Specified, compatible crib letters, not a fitted menu. Conditional on key acceptance the source trie is uniform: nonfork fixed letters cost1/27 and c specified distinct children at a fork cost1/(27)_c. Unknown opening guesses and menus still need their own fair price. These are counting diagnostics, not powered L* values.',proof='For a fixed legal key, each accepted prefix admits27nextglyphs and excludes the preceding glyph. Uniform no-double generation therefore accepts27/82, not27/83, at non-root draws. At a shared-state fork, k previously accepted distinct siblings remove k accepted glyphs and k generator choices, giving(27-k)/(82-k). Equal reset histories reuse the same constraint. Each named key is a singleton all-finite-source encryption-map class, so linearity givesK*p without assuming independent key events.',scope='Expected global encryption-map classes under this exact random law, not the number of distinct plaintexts, a high acceptance-probability proof, actual Eye multiplicity, or an iid COUNTGATE1141 regrade. This reveals a source/null-conditioning accounting limit; it supplies no cipher SIGNAL or recovery-gate credit.'))
    clock('stage5_conditioning_account_checkpoint',status='PASS',trie_cells=trie_cells,TC4_log10_expected=full[1]['log10_opening_conditioned_expected_global_map_classes'])

if __name__=='__main__':main()
