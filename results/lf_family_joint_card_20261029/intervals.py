"""Post-seal conservative book-stratified interval refinement, no verdict change."""
from common import *
from scipy.stats import beta
def main():
 clock('4 before book-stratified interval accounting');ss=rows(GEN/'main_scores.jsonl');result={}
 for a in ['K0','TB3',*read('SELECTION.json')['advanced']]:
  group=[s for s in ss if s['id']==a];books=sorted({s['book']['id'] for s in group});out={}
  for key in ['onset','run13','mask']:
   strata=[];alpha=.05/len(books)
   for book in books:
    vals=[s[key] for s in group if s['book']['id']==book];n=len(vals);k=sum(vals)
    interval=[0 if not k else float(beta.ppf(alpha/2,k,n-k+1)),1 if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))]
    strata.append(dict(book=book,k=k,n=n,weight=n/len(group),interval=interval))
   out[key]=dict(strata=strata,conservative_exact95=[sum(s['weight']*s['interval'][j] for s in strata) for j in range(2)],scope='Simultaneous exact binomial intervals within nine fixed-book strata, Bonferroni over books, weighted by actual frozen group fractions. Assumes independent exchangeable draws within each book; conditional public-book/key/source prior. Wider post-seal refinement, not an extra test or changed verdict.')
  result[a]=out
 save('BOOK_STRATIFIED_INTERVALS.json',result);clock('4 book-stratified accounting checkpoint')
if __name__=='__main__':main()
