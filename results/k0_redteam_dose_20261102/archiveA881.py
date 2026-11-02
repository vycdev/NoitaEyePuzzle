from common881 import *
def main():
 pins=read(D/'A_MAIN_CODE_PINS.json');out={};folder=D/'source_archive';folder.mkdir(exist_ok=True)
 s=(D/'observer881.py').read_text();a=s.index('cycles_python=cycles');b=s.index('def merged(H):',a);s=s[:a]+s[b:];p=folder/'observer881_preperformance.py';p.write_text(s);assert sha(p)==pins['observer881.py'];out[p.name]=sha(p)
 s=(D/'studyA881.py').read_text().replace('def run(stage,n,resume=False):','def run(stage,n):');a=s.index(" begin=0;mode='w'");b=s.index(" base={'pilot':",a);s=s[:a]+s[b:];s=s.replace("with(folder/'rows.jsonl').open(mode)as rf,(folder/'packets.jsonl').open(mode)as pf:\n  for i in range(begin,n):","with(folder/'rows.jsonl').open('w')as rf,(folder/'packets.jsonl').open('w')as pf:\n  for i in range(n):");p=folder/'studyA881_preperformance.py';p.write_text(s);assert sha(p)==pins['studyA881.py'];out[p.name]=sha(p)
 write(D/'A_SOURCE_ARCHIVE.json',dict(exact_match_to_before_main_pins=True,files=out,explanation='The two pre-performance sources are reconstructed by reversing only the recorded performance/resume insertion; exact SHA256 equality authenticates the preserved versions.'))
if __name__=='__main__':main()
