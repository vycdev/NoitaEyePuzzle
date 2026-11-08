"""A3 extension: full horizon can prove UNSAT when a shorter query caps."""
from m103_1187_models import *
def main(name):
 ct=random_packet(1187640000+1000*DESIGNS.index(name),False);tag='a3full_'+name;ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,seconds=60,tag=tag,first_death=True));cr=child('scripts/m103_1187_engine.py',[ip,op],65,tag);write(R/f'FULL_DIAGNOSTIC_{name}1187.json',dict(output=pin(op) if op.exists() else None,monitor=cr,scope='Sameexposedrandomcase,60stotalbisectdiagnostic;no60sperpointclaimandnosamplemedianregrading.'))
if __name__=='__main__':main(sys.argv[1])
