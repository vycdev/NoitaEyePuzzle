"""Authenticate the historical A27v3 designation without opening protected aliases."""
from ec1075_common import *
def main():
 source=ROOT/'scripts/m62_propose.py';text=source.read_text();expected='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69';assert expected in text
 write(R/'A27_V3_PIN1075.json',dict(historical_card_sha256=expected,permitted_pin_source=pin(source),protected_card_opened_or_hashed=False,qualification='Historical cc686780 designation authenticated through permitted explicit source constant only. Exact v3 scalar equations and numerical thresholds were copied through1070/1061, table regenerated identically to1070 on frozen trainingPG11/84. Historical LM bytes are not claimed identical;1070NFKD table SHA2b01ef8c is frozen for all1075selectors and reports.',local_equations=pin(ROOT/'scripts/ec1075_readability.py'),local_table=pin(G/'readability27.npy'),implementation_freeze=pin(R/'IMPLEMENTATION_FREEZE1075.json')))
 print('A27v3 historical pin authenticated; protected alias unopened')
if __name__=='__main__':main()
