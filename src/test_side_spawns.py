"""Side passage spawn positions; actual reset paths and PMG locations."""
exec(open('test_two_players.py').read().split('for pal in (True,False):')[0])
expected=((34,20),(34,28),(2,28),(2,20))
def verify(q):
 assert tuple((arr(q,'ex',i),arr(q,'ey',i)) for i in range(4))==expected
 for i,(x,y) in enumerate(expected):
  assert (arr(q,'enx',i),arr(q,'eny',i))==(x,y)
  assert arr(q,'ephase',i)==0 and arr(q,'ed',i)==0
  assert q.map(x,y)==0
  assert all(art[yy][xx]==0 for yy in range(y*4,y*4+8) for xx in range(x*4,x*4+8))
  assert arr(q,'eold',i)==48+4*y
  assert q.m[0xd001+i if i<3 else 0xd007]==48+4*x
for pal in (True,False):
 q=boot(pal);verify(q)
 for v in range(1,11):
  q.set('vault',v);q.call('newvault');verify(q)
  for i in range(4):cop(q,i,(12,4))
  q.call('capturehit')
  for _ in range(45):frame(q)
  verify(q)
  assert q.pos()==START and q.get('cop_delay')==2*q.get('video_fps')
  q.set('lives',5)
 q.call('resetgame');verify(q)
 q.set('players_mode',1);q.m[0x279]=15;q.m[0xd011]=1;q.call('game_enter');verify(q)
 for _ in range(2):
  for i in range(4):cop(q,i,(12,4))
  assert turn(q);verify(q)
 print('PASS', 'PAL' if pal else 'NTSC', 'side spawns in all ten vaults, capture/respawn, new match and alternating turns, actual PMG positions')
