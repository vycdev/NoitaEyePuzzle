from common877 import *
if __name__=='__main__':
 paths=['results/k0_arc_bridge_20261102/keys870.cjs','results/k0_lawful_support_parity_20261102/keys866.cjs','results/eye_map_source_20261030/machine740.cjs','results/k0_arc_bridge_20261102/codec870.cpp','results/k0_arc_bridge_20261102/MAIN_COMPACT.json','results/marathon51_20261102/EYE_COMPARATOR.json','results/marathon51_20261102/observer876.py','results/marathon51_20261102/recount876.py','results/marathon51_20261102/detector876.cpp','notes/K0_ARC_BRIDGE_20261102.md','notes/MARATHON51_20261102.md','AGENTS.md']
 write(D/'INPUT_PINS.json',{p:sha(ROOT/p)for p in paths});checkpoint('inputs_pinned')
