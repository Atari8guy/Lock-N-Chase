"""Check status row glyph integrity against synthetic ROM font and capture paths."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
original_init=CPU.__init__
# A distinct synthetic ROM pattern lets us detect any overwritten text glyph.
rom=bytes((i*73+(i//8)*19+17)&255 for i in range(1024))
def seeded(self):
 original_init(self);self.m[0xe000:0xe400]=rom
CPU.__init__=seeded
status_addr=0x4b98
safe=set(' ABCDEFGHIJKLMNOPQRSTUVWXY0123456789!')
assert 108 not in [c&127 for c in screen]
assert 108 not in [c&127 for c,p in glyphs]
assert all(108 not in [c&127 for c in v[3:]] for v in vgdata)
def status(q):return ''.join(chr(c+32) for c in q.m[status_addr:status_addr+40])
def check(q,expected):
 assert status(q)==expected.ljust(38)+str(q.get('lives'))+' ',repr(status(q))
 for c in q.m[status_addr:status_addr+40]:
  assert chr(c+32) in safe
  a=c*8;assert q.m[0x7000+a:0x7008+a]==rom[a:a+8],(chr(c+32),c)
for pal in (True,False):
 for players in (0,1):
  q=boot(pal);q.set('players_mode',players);q.call('game_enter')
  # P label lives in a retired vertical gate slot, not ROM Y.
  assert q.m[0x7360:0x7368]==bytes([0,0xfc,0xcc,0xfc,0xc0,0xc0,0,0])
  if players:assert q.m[0x4801]==236 and q.m[0x481a]==15
  q.set('lootindex',7);q.set('lootkind',1);q.set('loottime',80);place(q,CENTER);q.call('lootupdate')
  assert status(q).startswith('MONEY BAG')
  for c in q.m[status_addr:status_addr+40]:
   a=c*8;assert q.m[0x7000+a:0x7008+a]==rom[a:a+8],(chr(c+32),c)
  q.call('capturehit');check(q,'CAUGHT!  RESETTING POSITIONS')
  for _ in range(44):frame(q);check(q,'CAUGHT!  RESETTING POSITIONS')
  frame(q);assert q.get('caught')==0
  check(q,'')
  if players:assert q.get('active_player')==1
  else:
   q.set('lives',1);q.call('capturehit');check(q,'CAUGHT!  RESETTING POSITIONS')
   for _ in range(45):frame(q)
   check(q,'GAME OVER!  PRESS START')
  print('PASS:', 'PAL' if pal else 'NTSC',players+1,'player(s), ROM status glyphs including Y, capture/respawn and message spacing')
