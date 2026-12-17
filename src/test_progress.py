"""Verify visible vault progress and status-line spacing."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
BOTTOM=0x4b96
LIVES=0x4bbe
def stack(q,n):
 for i in range(21):
  a=BOTTOM-40*i
  expected=bytes([arr(q,'tileleft',12+i),arr(q,'tileright',12+i)]) if i<n else b'\0\0'
  assert bytes(q.m[a:a+2])==expected,(i,n,bytes(q.m[a:a+2]),expected)
def status(q):return ''.join(chr(v+32) for v in q.m[0x4b98:0x4bc0])
for pal in (True,False):
 q=boot(pal); stack(q,1);assert q.m[LIVES]==21
 q.set('lootindex',7)
 for kind,p in [(1,CENTER),(2,TREASURE),(2,TREASURE)]:
  q.set('lootkind',kind);q.set('loottime',80);q.call('lootpaint');place(q,p);q.call('lootupdate');stack(q,1)
 for i in range(2,11):
  q.call('nextvault');stack(q,i);assert q.get('vault')==i
 q.call('nextvault');stack(q,10);assert q.get('vault')==10
 q.set('lives',1);q.call('capturehit')
 for _ in range(45):frame(q)
 assert q.get('gameover')==1;stack(q,10)
 assert status(q)=='GAME OVER!  PRESS START'.ljust(38)+'0 ',repr(status(q))
 assert all(v==0 for v in q.m[0x4b98+23:LIVES])
 assert q.m[LIVES]==16
 q.m[0xd01f]=6;frame(q);stack(q,1);assert q.m[LIVES]==21
 q.set('vault',8);q.call('newvault');stack(q,8)
 q.call('title_enter');q.set('menu_mode',2);q.call('game_enter');stack(q,1)
 q.set('menu_mode',0);q.call('game_enter');stack(q,1)
 print('PASS:', 'PAL' if pal else 'NTSC','all ten progress icons, bottom-to-top stack, repeated heart vault, pickups, game-over text, lives, new game and demo reset.')
