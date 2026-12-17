"""Restored opening difficulty, yellow coin guard band and unchanged maze."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
from pathlib import Path
old=Path('reference_ai_v16a.asm').read_text()
eng=Path('engine.asm').read_text(); a=eng.index('; Evaluate legal directions'); b=eng.index(' ; Three full police players',a)
actual=eng[a:b]
start=actual.index('    lda vault\n    cmp #1\n    beq cop_roam_normal')
end=actual.index('    beq coprandompick',start)
assert actual[:start]+'    lda erand\n    and #$38\n'+actual[end:]==old
for pal in (True,False):
 q=boot(pal)
 for v in range(1,11):
  q.set('vault',v);q.call('newvault')
  assert tuple((arr(q,'ex',i),arr(q,'ey',i)) for i in range(4))==COP_STARTS
  for x,y in coins:
   idx=0x4850+y//2*40+x; ch=q.m[idx]
   assert not ch&128,(x,y,ch)
   pat=q.m[0x7000+8*ch:0x7000+8*ch+8]
   assert list(pat)==[0,0,0,0,0,0,15,15],(x,y,ch,list(pat))
   assert all(art[y*4+j][x*4+i]==0 for j in (6,7) for i in (2,3))
  assert q.m[0x2c2]==0x2c
 print('PASS', 'PAL' if pal else 'NTSC', '10 vaults, original v0.16a AI and revised side starting positions, 92 yellow coins, no gate palette switching')
