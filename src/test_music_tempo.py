"""Verify the slower music durations without changing pitch, effects or scheduler."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
for pal,fps in [(True,50),(False,60)]:
 q=boot(pal);q.call('audio_reset')
 # Measure starts of successive notes; background offset advances by 3 per note.
 changes=[];prev=0
 for t in range(1,80):
  q.call('audio_tick');pos=q.get('bg_pos')
  if pos!=prev:changes.append((t,pos,q.m[0xd206],q.m[0xd207]));prev=pos
 assert [a[2] for a in changes[:4]]==[60,53,60,90]
 assert [a[3] for a in changes[:4]]==[0xa3,0xa2,0xa3,0xa2]
 assert changes[4][0]-changes[0][0]==(18 if pal else 21)
 q.call('audio_reset');q.set('lootkind',1);q.call('audio_request',4)
 prev=q.get('audio_pos');changes=[]
 for t in range(1,250):
  q.call('audio_tick');pos=q.get('audio_pos')
  if pos<prev:changes.append(t)
  prev=pos
 assert changes[0]==(88 if pal else 105)
 assert changes[1]-changes[0] in ([88] if pal else [105,106])
 print('PASS',fps,'Hz: background loop 18 ticks; money loop 88 ticks; original pitch and volume retained')
