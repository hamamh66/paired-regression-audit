"""Rebuild the article figures from the released aggregate CSVs. H. Hamam."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import csv,statistics
ink='#142D45';teal='#00796F';red='#B54423';grey='#66798B';grid='#D5DFE5'
def line(a,b,x,y,col=grid,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(a,b,x,y)
def t(x,y,v,size=11,col=ink,b=False,align=0):
 c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold' if b else 'Helvetica',size)
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,y,str(v))
def dot(x,y,col,r=3):
 c.setFillColor(HexColor(col));c.circle(x,y,r,fill=1,stroke=0)
def read(name):return list(csv.DictReader(open(name+'.csv')))
def mean(rows,key):return 100*statistics.mean(float(v[key]) for v in rows)
def make():
 global c
 c=Canvas('widths.pdf',pagesize=(710,272),invariant=True)
 c.setAuthor('H. Hamam')
 t(5,249,'A   How much does one total reveal?',14,ink,True)
 t(356,249,'B   Which class counts should be retained?',14,ink,True)
 for i in [0,2,4,6,8,10]:
  y=46+16*i
  for a,b in [(77,316),(389,693)]:
   line(a,y,b,y);t(a-7,y-4,i,10,grey,False,2)
 t(4,221,'Mean maximum interval width (percentage points)',11)
 t(356,221,'Digits  /  mean maximum width (percentage points)',11)
 rows=read('comparisons')
 for i,ds in enumerate(['Iris','Wine','WDBC','Digits']):
  x=106+i*60;t(x,28,ds,11,ink,True,1)
  for k,key in enumerate(['marginal','total']):
   v=mean([r for r in rows if r['dataset']==ds],key)
   c.setFillColor(HexColor([grey,teal][k]));c.rect(x-18+k*19,46,17,v*16,fill=1,stroke=0)
   t(x-10+k*20,50+v*16,'%.1f'%v,9,ink,False,1)
 rows=[r for r in read('budgets') if r['dataset']=='Digits']
 for key,col in [('random',grey),('optimal',teal),('observed',red)]:
  for j in range(10):
   x=389+33.5*j;y=46+16*mean([r for r in rows if int(r['k'])==j],key)
   if j:line(a,b,x,y,col,1.8)
   dot(x,y,col,2.9);a,b=x,y
   if key=='random':t(x,30,j,10,ink,False,1)
 for x,col,name in [(29,grey,'Marginals'),(170,teal,'Plus total'),(365,grey,'Random'),(466,teal,'Minimax'),(577,red,'Realised')]:
  dot(x,10,col,4);t(x+9,6,name,11)
 t(693,221,'Class counts retained',10,ink,False,2);c.save()
 c=Canvas('switches.pdf',pagesize=(650,235),invariant=True);c.setAuthor('H. Hamam')
 t(6,213,'A   One extra correct prediction',14,ink,True)
 t(307,213,'B   Regressions by true digit',14,ink,True)
 rows=[r for r in read('classes') if r['dataset']=='Digits' and r['seed']=='6' and r['old']=='centroid' and r['new']=='gnb']
 for i,key in enumerate(['a','b']):
  v=sum(int(r[key]) for r in rows);t(6,176-i*24,['Nearest centroid','Gaussian naive Bayes'][i],12);t(272,176-i*24,str(v)+' / 1,797',13,ink,True,2)
 line(6,135,272,135)
 for j,(col,name,n) in enumerate([(teal,'Errors corrected',85),(red,'New errors',84),(ink,'Net gain','+1')]):
  t(6,107-27*j,name,13,col,True);t(272,107-27*j,n,14,col,True,2)
 t(6,15,'Digits  /  partition seed 6',11,grey)
 for j in range(6):
  y=38+30*j;line(332,y,642,y);t(324,y-4,j*10,10,grey,False,2)
 for i,r in enumerate(rows):
  x=349+30.5*i
  l,u,a=[38+3*int(r[k]) for k in ['conditional_low','conditional_high','loss']]
  line(x,l,x,u,grey,2);line(x-5,l,x+5,l,grey);line(x-5,u,x+5,u,grey);dot(x,a,red,4);t(x,23,i,11,ink,True,1)
 t(333,5,'Bars show feasible counts. Dots show paired observations.',11)
 c.save()
if __name__=='__main__':make()
