"""Spawn-to-expiration timing for every original bonus trigger and difficulty."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
for pal,fps in [(True,50),(False,60)]:
 for mode,seconds in enumerate([12,10,8,6]):
  for event in range(7):
   q=boot(pal);q.set('difficulty',mode);q.call('newvault');q.call('audio_reset')
   q.set('lootindex',event);q.set('remaining',arr(q,'lootthreshold',event));q.set('lootclock',4)
   q.call('lootupdate');kind=arr(q,'loottypes',event)
   assert q.get('lootkind')==kind and q.get('loottime')==seconds*10
   assert q.get('audio_id')==(4 if kind==1 else 0)
   for _ in range(seconds*50-1):q.call('lootupdate')
   assert q.get('lootkind')==kind and q.get('loottime')==1
   q.call('lootupdate');assert q.get('lootkind')==0 and q.get('loottime')==0
  q=boot(pal);q.set('difficulty',mode);q.call('newvault');q.set('lootindex',7);q.set('lootkind',2);q.set('loottime',seconds*10);q.set('lootclock',0)
  frames=0
  while q.get('lootkind'):
   q.set('invuln',255);frame(q);frames+=1
   assert frames<=seconds*fps+1
  assert abs(frames-seconds*fps)<=1 and q.get('loottime')==0
  print('PASS', 'PAL' if pal else 'NTSC', 'speed',mode+1, 'all 7 bonus events,',seconds,'seconds, actual main loop expiry and appearance audio')
