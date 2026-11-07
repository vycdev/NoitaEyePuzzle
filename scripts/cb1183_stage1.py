from cb1183_harness import *
def main():
 clock('stage1_controller_before')
 for script,cap,tag in [('scripts/cb1183_sources.py',300,'public_sources'),('scripts/cb1183_column.py',600,'column_synthetic')]:
  m=child([script],cap,tag);assert m['reason']=='EXIT',m
 clock('stage1_controller_complete');checkpoint('stage1 column source and child resource receipts')
if __name__=='__main__':main()
