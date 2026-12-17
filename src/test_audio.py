"""Instruction-level POKEY register/timing tests; not sound emulation."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
controls=(0xd201,0xd203,0xd205,0xd207)
durations=[0,5,6,24,88,16,22,16,24,32,33,40]
for pal,fps in [(True,50),(False,60)]:
 q=boot(pal)
 assert q.get('audio_id')==3
 for cue,duration in enumerate(durations[1:],1):
  q.call('audio_reset');q.x=77;q.y=88;q.call('audio_request',cue)
  assert (q.x,q.y)==(77,88) and q.get('audio_id')==cue and q.m[0xd203]!=0
  ticks=0; frames=0
  while q.get('audio_id'):
   old=q.get('audio_phase');q.call('audio_tick');frames+=1
   if pal or old!=5:ticks+=1
   assert frames<120
  assert ticks==duration,(cue,pal,ticks,duration)
  assert frames==duration+(duration-1)//5*(not pal),(cue,pal,frames)
  assert all(q.m[a]==0 for a in controls)
 # Lower priority cannot interrupt rewards; coin pips yield to all cues.
 q.call('audio_reset');q.call('audio_request',6);pos=q.get('audio_pos');q.call('audio_request',2)
 assert q.get('audio_id')==6 and q.get('audio_pos')==pos
 q.call('audio_coin');assert q.m[0xd201]==0 and q.get('coin_timer')==0
 q.call('audio_reset');q.call('audio_coin');f=q.m[0xd200];assert q.m[0xd201]==0xa5
 q.call('audio_coin');assert q.m[0xd200]!=f
 for _ in range(3):q.call('audio_tick')
 assert q.m[0xd201]==0
 q.call('audio_coin');q.call('audio_request',2);assert q.get('audio_id')==2 and q.m[0xd201]==0 and q.get('coin_timer')==0
 q.call('audio_coin');assert q.m[0xd201]==0
 q.call('audio_request',10);assert q.get('audio_id')==10 and q.m[0xd201]==0
 # Actual main loop must keep ticking during capture and final game over.
 q=boot(pal);q.set('lives',1);q.call('capturehit');assert q.get('audio_id')==10
 for _ in range(45):frame(q)
 assert q.get('gameover')==1 and q.get('audio_id')==11
 for _ in range(fps):frame(q)
 assert not q.get('audio_id') and all(q.m[a]==0 for a in controls)
 q.m[0xd01f]=6;frame(q);assert q.get('audio_id')==3 and q.get('lives')==5
 print('PASS:', 'PAL' if pal else 'NTSC','all 11 cues, 50 Hz sequence lengths, coin suppression, priority, silence, capture/game-over ticking and restart.')
# Verify integration of gameplay events, not just direct calls to sequencer.
q=boot();q.call('audio_reset');target=next((x,y) for y in range(H) for x in range(W) if q.map(x,y)==2)
for d in route(q,target):q.move(d)
assert q.get('coin_timer')==3
q=boot();q.call('audio_reset');q.set('lastx',10);q.set('lasty',36);place(q,(12,36));q.call('lockdoor');assert q.get('audio_id')==2
q.call('audio_reset')
for _ in range(210):q.call('tickdoors')
assert q.get('audio_id')==1
q=boot();q.call('audio_reset');q.set('remaining',arr(q,'lootthreshold',0));q.call('lootupdate');assert q.get('audio_id')==4
place(q,CENTER);q.call('lootupdate');assert q.get('audio_id')==6
q.call('audio_reset');q.set('lootkind',2);q.set('lootindex',7);place(q,TREASURE);q.call('lootupdate');assert q.get('audio_id')==5
q.call('audio_reset');q.m[S['score']:S['score']+6]=bytes([16,17,25,25,24,16]);q.call('add20');assert q.get('audio_id')==8
q.call('nextvault');assert q.get('audio_id')==9
print('PASS: gameplay event hooks for coin, doors, bonus appearance, both loot pickups, extra life and vault transition.')
