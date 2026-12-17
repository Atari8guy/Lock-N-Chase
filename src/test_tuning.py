"""Check mobilization countdown and doubled nominal auto-gate cycles."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
for pal,fps in [(True,50),(False,60)]:
 q=boot(pal)
 assert bytes(q.m[S['auto_times']:S['auto_times']+4])==bytes([72,80,88,96])
 for kind,seconds in [('new game',2),('later vault',3),('respawn',2)]:
  if kind=='later vault':q.call('nextvault')
  if kind=='respawn':
   q.call('capturehit')
   for _ in range(45):frame(q)
  assert q.get('cop_delay')==fps*seconds
  old=tuple((arr(q,'ex',i),arr(q,'ey',i),arr(q,'ephase',i),arr(q,'eanim',i)) for i in range(4))
  for _ in range(fps*seconds):q.call('updatepolice')
  assert q.get('cop_delay')==0 and old==tuple((arr(q,'ex',i),arr(q,'ey',i),arr(q,'ephase',i),arr(q,'eanim',i)) for i in range(4))
  for _ in range(10):q.call('updatepolice')
  assert any(arr(q,'eanim',i)!=old[i][3] for i in range(4))
 G=[p for p,k in GATES.items() if k in 'HV'];idx=G.index((4,8));g=G[idx]
 seed=lambda idx:next(i for i in range(1,256) if (((i*2)&255)^(0x1d if i&128 else 0))&63==idx)
 q=boot(pal);place(q,START)
 for i in range(4):cop(q,i,START)
 for r in range(32):
  for i in range(4):put(q,'auto_times',i,250)
  q.set('gate_rng',seed(idx-21));put(q,'auto_times',0,1);q.call('tickauto')
  assert q.map(*g)==23 and arr(q,'auto_times',0)==24
  for _ in range(23):q.call('tickauto')
  assert q.map(*g)==23 and arr(q,'auto_times',0)==1
  q.set('gate_rng',seed(r));q.call('tickauto')
  assert q.map(*g)==3 and arr(q,'auto_times',0)==72+2*r
  assert 24+arr(q,'auto_times',0)==2*(24+24+r)
 print('PASS',fps,'Hz: startup/respawn/later-vault delays, unchanged auto hold, all 32 doubled cycle lengths')
