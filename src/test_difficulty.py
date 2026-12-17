"""Instruction-level difficulty/menu tests (not cycle-accurate video emulation)."""
exec(open('test_title.py').read().split('for pal,fps in')[0])
names=['SLOWEST','SLOW','FAST','FASTEST']
for pal,fps in [(True,50),(False,60)]:
 q=rawboot(pal);assert q.get('difficulty')==1 and q.get('video_fps')==fps
 assert screen(q,12)[11:19].strip()=='SLOW'
 for mode in [2,3,0,1]:
  q.m[0xd01f]=5;frame(q);assert q.get('difficulty')==mode and screen(q,12)[11:19].strip()==names[mode]
  for _ in range(5):frame(q)
  assert q.get('difficulty')==mode
  q.m[0xd01f]=7;frame(q)
 # Starting, restarting and returning to title preserve the selected difficulty.
 q.m[0xd01f]=5;frame(q);q.m[0xd01f]=7;frame(q);q.m[0xd01f]=6;frame(q)
 assert q.get('menu_mode')==0 and q.get('difficulty')==2 and q.m[0x4826]==154
 q.m[0xd01f]=7;frame(q);q.m[0xd01f]=6;frame(q);assert q.get('difficulty')==2
 q.m[0xd01f]=3;frame(q);assert q.get('menu_mode')==1 and screen(q,12)[11:19].strip()=='FAST'
 for mode,(player,cops) in enumerate(zip([35,50,55,60],[28,40,45,50])):
  q=boot(pal);q.set('difficulty',mode);q.call('newvault')
  assert q.m[0x4826]==[58,26,154,59][mode]
  assert bytes(q.m[0x71d0:0x71d8])==bytes([0,0,0,0x14,0x14,0,0,0])
  assert bytes(q.m[0x71d8:0x71e0])==bytes([0,0,0,0x28,0x28,0,0,0])
  assert bytes(q.m[0x70d0:0x70d8])==bytes([0,0,0,0x3c,0x3c,0,0,0])
  q.set('cop_delay',0);place(q,(4,4));q.m[0x278]=7 # right along top corridor
  for _ in range(fps):q.set('invuln',255);frame(q)
  assert q.get('anim')==player and [arr(q,'eanim',i) for i in range(4)]==[cops]*4,(pal,mode,q.get('anim'),[arr(q,'eanim',i) for i in range(4)])
  # Bonus and stun clocks remain real-time, independent of selected speed.
  q=boot(pal);q.set('difficulty',mode);q.call('newvault');q.set('stuntime',30);q.set('lootkind',2);q.set('loottime',80);q.set('lootindex',7)
  for _ in range(fps*2):q.set('invuln',255);frame(q)
  assert q.get('stuntime')==10 and q.get('loottime')==60,(pal,mode,q.get('stuntime'),q.get('loottime'))
  # 600 frames of motion and doors on each speed.
  q=boot(pal);q.set('difficulty',mode);q.call('newvault')
  for f in range(600):
   q.set('invuln',255)
   if f%79==0:q.m[0x278]=[11,14,7,13][(f//79)%4]
   if f%61==0:q.set('lastx',10);q.set('lasty',36);q.call('lockdoor')
   frame(q)
   for i in range(4):
    assert q.map(arr(q,'ex',i),arr(q,'ey',i)) not in ((1,9,10,23,24) if arr(q,'eheld',i) else (1,5,6,9,10,23,24))
    if arr(q,'ephase',i):assert q.map(arr(q,'enx',i),arr(q,'eny',i)) not in ((1,9,10,23,24) if arr(q,'eheld',i) else (1,5,6,9,10,23,24))
  print('PASS:', 'PAL' if pal else 'NTSC',names[mode],player,cops,'steps/sec; dot, independent clocks, 600 frames navigation.')
 print('PASS: SELECT edge, cycle, menu text, start/restart and OPTION retain difficulty.')
