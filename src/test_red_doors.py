"""Guide timing, warning art/collision and single-door immobilization."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
# Avoid importing other long test scripts; decode actual ANTIC 4 screen cells.
def door_pixels(q,g):
 x,y=g
 coords=([(i,j) for j in range(y*4-4,y*4+12) for i in [x*4+3]] if GATES[g]=='V' else [(i,j) for j in (y*4+2,y*4+3) for i in range(x*4,x*4+8)])
 return tuple((q.m[0x7000+(q.m[0x4850+(j//8)*40+i//4]&127)*8+j%8]>>(6-2*(i%4)))&3 for i,j in coords)
def lock(q,g):
 q.set('lastx',g[0]);q.set('lasty',g[1]);q.call('lockdoor')
def advance(q,n):
 for _ in range(n):q.call('redclock_tick')
for pal,fps in ((True,50),(False,60)):
 for mode,(duration,warning) in enumerate(zip((25,21,17,13),(15,13,10,5))):
  q=boot(pal);q.set('difficulty',mode);q.call('newvault');g=(10,36);place(q,(12,36));lock(q,g)
  assert q.get('locktime')==duration*10 and door_pixels(q,g)==(3,)*16
  advance(q,warning*fps-1);assert door_pixels(q,g)==(3,)*16
  advance(q,1);assert q.get('locktime')==(duration-warning)*10 and not any(door_pixels(q,g)) and q.map(*g)==6
  q.call('candidate',3);assert q.p&1
  advance(q,4*(fps//10));assert door_pixels(q,g)==(3,)*16
  advance(q,(duration-warning)*fps-4*(fps//10)-1);assert q.map(*g)==6 and q.get('locktime')==1
  advance(q,1);assert q.map(*g)==4 and q.get('locktime')==0 and not any(door_pixels(q,g))
  print('PASS',fps,'Hz, speed',mode+1,'duration',duration,'warning after',warning,'seconds')
 # Verify both gate orientations and all 48 locations, including in-flight
 # cops and multiple officers. A second door must not release the first.
 for g,k in GATES.items():
  if k not in 'HV':continue
  q=boot(pal);place(q,START)
  # Bottom entrance is too near one gate in y, so use distant top-left floor.
  place(q,(4,12) if g[1]>16 else (28,36))
  if max(abs(q.pos()[0]-g[0]),abs(q.pos()[1]-g[1]))<3:place(q,(4,36))
  for i in range(4):cop(q,i,START)
  cop(q,0,g);cop(q,1,g)
  dx,dy=(1,0) if k=='V' else (0,1)
  cop(q,2,(g[0]-dx,g[1]-dy));put(q,'enx',2,g[0]);put(q,'eny',2,g[1]);put(q,'ed',2,4 if k=='V' else 2);put(q,'ephase',2,2)
  lock(q,g);assert q.map(*g)==(6 if k=='V' else 5),(g,q.pos())
  assert [arr(q,'eheld',i) for i in range(3)]==[1]*3
  q.set('cop_delay',0) # isolate lock immobilization from spawn delay
  old=[tuple(arr(q,v,i) for v in ('ex','ey','ephase','eanim')) for i in range(3)]
  for _ in range(40):q.call('updatepolice')
  assert [tuple(arr(q,v,i) for v in ('ex','ey','ephase','eanim')) for i in range(3)]==old
  assert score(q)==0
  # Green door retains the original occupied guard; not changed by red logic.
  q.set('locktime',81);q.call('tickdoors');assert not any(door_pixels(q,g))
  assert q.map(*g) in (5,6) and [arr(q,'eheld',i) for i in range(3)]==[1]*3
  if k=='V':
   # Adjacent coin repaint must respect warning phase and not resurrect a coin.
   x,y=g;q.set('cx',x-2);q.set('cy',y);q.call('putmap',0);q.call('drawmap')
   assert not any(door_pixels(q,g)) and q.map(x-2,y)==0
  q.set('locktime',1);q.call('tickdoors');assert q.map(*g)==(4 if k=='V' else 3)
  assert [arr(q,'eheld',i) for i in range(4)]==[0]*4
  for _ in range(20):q.call('updatepolice')
  assert arr(q,'eanim',2)>old[2][3]
 print('PASS',fps,'Hz: all red doors hold multiple officers, maintain closed collision during warning, preserve adjacent coin, release on reopening without a single-door score')
 q=boot(pal);place(q,(18,36));a,b=(10,36),(30,4);cop(q,0,a);cop(q,1,b);cop(q,2,(4,4));cop(q,3,(32,4));lock(q,a);lock(q,b)
 assert arr(q,'eheld',0)==1 and arr(q,'eheld',1)==2
 q.set('locktime',1);put(q,'locktime',1,30);q.call('tickdoors');assert arr(q,'eheld',0)==0 and arr(q,'eheld',1)==2
 q.call('resetactors');assert all(arr(q,'eheld',i)==0 for i in range(4))
 print('PASS',fps,'Hz: independent slots and respawn clears obsolete cop hold flags')
