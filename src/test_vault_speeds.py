"""Verify exact first-vault cadence, ranked rates and entry and respawn delay."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
base=[28,40,45,50]
bonus=[0,1,2,3,8,6,4,11,9,12]
slow=[0,1,2,3,6,5,4,8,7,9]
for pal,fps in [(True,50),(False,60)]:
 for mode in range(4):
  for v in range(1,11):
   q=boot(pal);q.set('difficulty',mode);q.set('vault',v);q.call('newvault')
   assert q.get('cop_delay')==(2*fps if v==1 else 3*fps)
   ticks=[0]; original=q.step
   def counted():
    if q.pc==S['copclockrun']:ticks[0]+=1
    original()
   q.step=counted
   for _ in range(2*fps if v==1 else 3*fps):q.call('updatepolice')
   assert ticks[0]==0 and q.get('cop_delay')==0
   for _ in range(fps):q.call('updatepolice')
   assert ticks[0]==base[mode]+(slow if mode==0 else bonus)[v-1],(pal,mode,v,ticks)
   q.call('resetactors');assert q.get('cop_delay')==2*fps
   for _ in range(2*fps):q.call('updatepolice')
   ticks[0]=0
   for _ in range(fps):q.call('updatepolice')
   assert ticks[0]==base[mode]+(slow if mode==0 else bonus)[v-1]
  print('PASS', 'PAL' if pal else 'NTSC', 'difficulty', mode+1, 'all 10 rates and mobilization delay; two-second delay after capture reset')
 q=boot(pal);q.call('nextvault');assert q.get('cop_delay')==3*fps
 q.set('vault',10);q.call('nextvault');assert q.get('vault')==10 and q.get('cop_delay')==3*fps
 q.call('resetgame');assert q.get('vault')==1 and q.get('cop_delay')==2*fps
 print('PASS new vault, repeated heart vault, new game reset')
