import json
from primitives import *
from validators import *
from barrier import enc

def main():
    n=4; deck=tuple(range(n)); u=(1,2,3,0); ident=tuple(range(n)); readers=(0,)
    choices=[[u]]; parents={0:None,1:(0,0),2:(1,0),3:(2,0)}; words=[(0,0,0)]
    assert verify_packet(n,{0,1,2},choices,readers,[u],parents,1,deck,words,[(deck,[u])])==(True,True,True)
    assert verify_packet(n,{0,1,2},choices,readers,[u],{0:None},1,deck,words,[(deck,[u])])==(True,True,False)
    assert verify_packet(n,{0,1,2},choices,readers,[u],parents,2,deck,words,[(deck,[u])])[0]==False
    assert verify_packet(n,{0,1,2},choices,readers,[u],parents,1,deck,words,[(deck,[ident])])[1]==False
    assert validate_component((1,2,3,0),((0,1),(0,1)),u,readers,0)
    assert not validate_component((1,2,3,0),((0,1),(0,1)),ident,readers,0)
    for w in [(),(0,),(0,0),(0,0,0)]: assert scatter(deck,[u],readers,w)==enc(deck,[u],readers,w)
    I,_=reverse_dependencies([(0,0,0,0)],readers,[u]); assert I==set(range(4))
    # Swapping queried initial card 1 alters a training output, and the action
    # is explicitly a nonidentity shared shuffle followed by cancelling swaps.
    changed=list(deck); changed[1],changed[3]=changed[3],changed[1]
    assert scatter(deck,[u],readers,(0,0))!=scatter(changed,[u],readers,(0,0))
    print(json.dumps({'full_and_deficient_closure':'PASS','product_menu_action_scatter_mutations':'PASS','nonidentity_shuffle_queried_swap':'PASS','full_initial_coverage':'PASS'}))
if __name__=='__main__': main()
