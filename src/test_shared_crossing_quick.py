"""Actual movement selects each of the 48 shared gates in both directions."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
D={1:(0,-1),2:(0,1),3:(-1,0),4:(1,0)}
for pal in (True,False):
 q=boot(pal);n=0
 for g,k in GATES.items():
  if k not in 'HV':continue
  for d in ((1,2) if k=='H' else (3,4)):
   dx,dy=D[d];x,y=g
   q.set('lastx',255);q.set('lasty',255);q.set('gate_entry',0);place(q,(x-dx,y-dy))
   q.move(d);assert q.pos()==g and q.get('lastx')==255,(g,d)
   q.move(d);assert (q.get('lastx'),q.get('lasty'))==g,(g,d)
   q.move(d);q.call('lockdoor');assert q.map(*g)==(5 if k=='H' else 6),(g,d)
   for i in range(2):
    if arr(q,'locktime',i):put(q,'locktime',i,1)
   q.call('tickdoors');assert q.map(*g)==(3 if k=='H' else 4)
   n+=1
 print('PASS',pal,n,'actual crossings and manual locks at all shared thresholds')
