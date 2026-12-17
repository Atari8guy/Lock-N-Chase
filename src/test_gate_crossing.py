"""Real movement tests for manual lock selection, not injected last-door coordinates."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
D={1:(0,-1),2:(0,1),3:(-1,0),4:(1,0)}
OP={1:2,2:1,3:4,4:3}
MANUAL={p:k for p,k in GATES.items() if k in ('H','V')}
def offset(p,d,n=1):return (p[0]+D[d][0]*n,p[1]+D[d][1]*n)
def selected(q):return q.get('lastx'),q.get('lasty')
def fresh(pal,loc):
 q=boot(pal);place(q,loc)
 for i in range(4):cop(q,i,START)
 return q
for pal in (False,True):
 crossings=0; noncrossings=0
 for g,k in MANUAL.items():
  dirs=(1,2) if k=='H' else (3,4)
  for d in dirs:
   q=fresh(pal,offset(g,OP[d]));q.move(d);assert q.pos()==g and q.get('lastx')==255
   q.call('lockdoor');assert q.map(*g) in (3,4)
   q.move(d);assert selected(q)==g,(g,d,selected(q))
   q.move(d);q.call('lockdoor');assert q.map(*g) in (5,6),(g,d,q.pos())
   crossings+=1
   # Arrive at the doorway then turn back to the same side.
   q=fresh(pal,offset(g,OP[d]));q.move(d);q.move(OP[d]);assert q.get('lastx')==255
   q.call('lockdoor');assert q.map(*g) in (3,4);noncrossings+=1
  # All legal entry/exit paths at a junction, including travel parallel
  # to the lock and turning off before a full traversal.
  for d in D:
   a=offset(g,OP[d]);
   if MAZE[a[1]][a[0]]=='#':continue
   for e in D:
    b=offset(g,e)
    if MAZE[b[1]][b[0]]=='#' or (d==e and d in dirs):continue
    q=fresh(pal,a);q.set('lastx',10);q.set('lasty',36)
    q.move(d);q.move(e)
    assert selected(q)==(10,36),(g,d,e,selected(q));noncrossings+=1
 # Enter from below at bottom gate junction, as in a normal game.
 q=boot(pal);q.move(1);q.move(1);q.move(1);q.move(1);assert q.get('lastx')==255
 q=fresh(pal,(8,36));q.move(4);q.move(4);q.move(4);assert selected(q)==(10,36)
 place(q,(29,36));q.move(4);q.move(3);assert selected(q)==(10,36)
 q.call('lockdoor');assert q.map(10,36)==6 and q.map(30,36)==4
 q.call('resetactors');assert q.get('lastx')==255 and q.get('gate_entry')==0
 print('PASS:', 'PAL' if pal else 'NTSC', crossings,'actual crossings,',noncrossings,'non-crossing approaches, previous lock retained, entrance and buffered fire isolation.')
