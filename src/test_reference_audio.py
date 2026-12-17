"""POKEY register sequencing tests for reference-inspired audio (not audio emulation)."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
for pal in (True,False):
 q=boot(pal);q.call('audio_reset')
 def tick(n=1):
  for _ in range(n):q.call('audio_tick')
 tick();assert q.m[0xd206]==60 and q.m[0xd207]==0xa3
 notes=set()
 for _ in range(100):
  tick();notes.add(q.m[0xd206])
 assert notes=={60,53,90}
 q.set('lootkind',1);q.call('audio_request',4)
 assert q.m[0xd207]==0 and q.get('bag_loop')==1
 starts=0;old=0
 for _ in range(250):
  tick();pos=q.get('audio_pos');starts+=pos<old;old=pos
  assert q.get('audio_id')==4 and q.m[0xd207]==0
 assert starts>=2
 q.call('audio_request',6);assert q.get('audio_id')==6
 # If another effect preempts the cue but money remains, resume automatically.
 tick(40);assert q.get('audio_id')==4
 q.set('lootkind',0);tick(2);assert q.get('audio_id')==0 and q.m[0xd203]==0
 tick(2);assert q.m[0xd207]!=0
 q.call('capturehit');assert q.m[0xd207]==0
 q.call('audio_reset');tick(10);assert q.m[0xd207]==0
 q.set('caught',0);q.set('gameover',1);tick(10);assert q.m[0xd207]==0
 q.set('gameover',0);q.set('menu_mode',2);tick(10);assert q.m[0xd207]==0
 print('PASS', 'PAL' if pal else 'NTSC', 'background cycle, money repeat, preemption/resumption, expiry, capture/game over and attract silence')
assert S['audio_gameover']-S['audio_data']<256
