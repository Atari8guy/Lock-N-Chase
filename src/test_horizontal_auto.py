"""Instruction-level and scanline-register tests, not cycle-accurate ANTIC emulation."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
G=[(p,k) for p,k in GATES.items() if k in 'HV'];assert len(G)==48 and all(k=='V' for p,k in G[:21]) and all(k=='H' for p,k in G[21:])
def seed_for(idx):return next(i for i in range(1,256) if (((i*2)&255)^(0x1d if i&128 else 0))&31==idx)
def request(q,idx,slot=0):
 q.set('gate_rng',seed_for(idx));put(q,'auto_times',slot,1);q.call('tickauto')
def pixels(q):
 result={}
 for y in range(168):
  for x in range(160):
   ch=q.m[0x4850+(y//8)*40+x//4];v=(q.m[0x7000+(ch&127)*8+y%8]>>(6-2*(x%4)))&3
   if v:result[x,y]=4 if v==3 and ch&128 else v
 return result
for pal in (True,False):
 q=boot(pal);place(q,START)
 for i in range(4):cop(q,i,START);put(q,'auto_times',i,250)
 old=pixels(q);greenrows={y for r in (4,8,12,16) for y in (r*8+2,r*8+3)}
 assert not {p for p,v in old.items() if p[1] in greenrows and v==3},'PF2 pixels already on green band'
 for idx,(g,k) in enumerate(G[21:]):
  x,y=g
  request(q,idx);assert q.map(*g)==23,(g,q.map(*g));assert arr(q,'auto_ids',0)==idx+22
  new=pixels(q);changed={(i,j) for j in (y*4+2,y*4+3) for i in range(x*4,x*4+8)}
  assert set(new.items())-set(old.items())=={(p,3) for p in changed},(g,k)
  for d,dy in [(1,-1),(2,1)]:
   place(q,(x,y-dy));q.call('candidate',d);assert q.p&1
   cop(q,0,(x,y-dy));q.set('eidx',0);q.call('copcandidate',d);assert q.p&1
  place(q,START);cop(q,0,START)
  q.set('lastx',x);q.set('lasty',y);q.call('lockdoor');assert q.map(*g)==23 and q.get('locktime')==0
  put(q,'auto_times',0,1);q.call('tickauto');assert q.map(*g)==3 and arr(q,'auto_ids',0)==0 and pixels(q)==old
  for i in range(4):put(q,'auto_times',i,250)
  q.set('lastx',x);q.set('lasty',y);q.call('lockdoor');assert q.map(*g)==5
  assert set(pixels(q).items())-set(old.items())=={(p,4) for p in changed}
  request(q,idx);assert q.map(*g)==5 and arr(q,'auto_ids',0)==0
  put(q,'locktime',0,1);q.call('tickdoors');assert pixels(q)==old
  for i in range(4):put(q,'auto_times',i,250)
 for idx in range(27,32):
  request(q,idx);assert arr(q,'auto_ids',0)==0
 # Simultaneous auto slots and random coverage; no vertical choice.
 for i,idx in enumerate((0,1,2,3)):request(q,idx,i)
 assert len({arr(q,'auto_ids',i) for i in range(4)})==4
 q.set('active_player',0);q.call('save_player');snap=bytes(q.m[S['auto_ids']:S['auto_ids']+5]);q.call('newvault');q.call('load_player');assert bytes(q.m[S['auto_ids']:S['auto_ids']+5])==snap
 seen=set()
 for _ in range(8500):
  q.call('tickauto');seen.update(arr(q,'auto_ids',i)-1 for i in range(4) if arr(q,'auto_ids',i))
 assert seen==set(range(21,48)),seen
 print('PASS',pal,'27 horizontal automatic locations, solid red and green glyphs, collision, no coin pixels on green bands, reopening, exclusivity and random coverage',flush=True)
