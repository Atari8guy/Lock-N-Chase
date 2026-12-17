"""Fixed HUD, shared controls, gate colour and stun checks."""
exec(open('test_two_players.py').read().split('for pal in (True,False):')[0])
from pathlib import Path
for pal in (True,False):
 q=boot(pal);q.set('players_mode',1);q.m[0x279]=15;q.m[0xd011]=1;q.call('game_enter')
 assert q.m[0x4803]==154 and q.m[0x481c]==0
 set_score(q,123456)
 assert digits(q,0x4806)==123456 and digits(q,0x481d)==0
 assert all(5<=c<=14 for c in q.m[0x4822:0x4823])
 # Both sides' colour pixels use the designated PF register.
 for c in range(5,16):
  glyph=q.m[0x7000+c*8:0x7008+c*8]
  assert set((b>>shift)&3 for b in glyph for shift in (0,2,4,6))=={0,1}
 # Player 1 uses port 2 just as P2 can use port 1.
 q.m[0x278]=15;q.m[0x279]=14;q.call('game_stick');assert q.a==14
 q.m[0x278]=7;q.call('game_stick');assert q.a==7
 q.m[0x279]=0;q.m[0x278]=15;q.call('game_stick');assert q.a==15
 q.m[0xd011]=0;q.call('game_fire');assert q.a==0
 q.m[0xd011]=1;q.m[0xd010]=1
 assert turn(q);set_score(q,23456)
 assert digits(q,0x4806)==123456 and digits(q,0x481d)==23456
 assert q.m[0x4803]==0 and q.m[0x481c]==58
 assert turn(q);assert digits(q,0x4806)==123456 and digits(q,0x481d)==23456
 # Closed vault entrances use PF2 (yellow, not red PF3).
 for x,y in EXITS:
  a=0x4850+(y//2)*40+x
  for c in q.m[a:a+2]:
   assert c<128 and 3 in {(b>>shift)&3 for b in q.m[0x7000+c*8:0x7008+c*8] for shift in (0,2,4,6)}
 # Frame-start raster event applies purple only to fifth-player/lock shared PF3.
 for time,color in [(30,0x6a),(0,0x4a)]:
  q.set('stuntime',time);q.call('drawpolice');q.m[0xd40b]=19
  q.push(0xff);q.push(0xff);q.push(q.p);q.pc=S['thief_dli']
  for i in range(200):
   if q.pc==0xffff:break
   q.step()
  else:raise AssertionError('DLI did not return')
  assert q.m[0xd019]==color and q.m[0xd018]==0x2c and q.m[0x2c7]==0x4a
 # Held cop remains in stunned pose without remaining money stun.
 put(q,'eheld',0,1);q.set('stuntime',0);q.m[0x14]=0;q.call('drawpolice')
 y=arr(q,'eold',0);assert q.m[0x5500+y:0x5508+y]==q.m[S['copbody']+160:S['copbody']+168]
 print('PASS', 'PAL' if pal else 'NTSC','fixed HUD colors, both controllers, yellow exits, PF3 stun and held-cop pose')
# Developer keyboard build uses actual assembled debug routines.
code,S=assemble((ROOT/'locknchase_dev.asm').read_text())
# Helpers defined by exec share this global symbol table.
for pal in (True,False):
 q=boot(pal)
 for n,key in enumerate([31,30,26,24,29,27,51,53,48,50],1):
  q.m[0x2fc]=key;q.call('dev_key');assert q.get('vault')==n and q.pos()==START and q.get('remaining')==92 and q.m[0x2fc]==255
 q.m[0x2fc]=42;q.call('dev_key');assert score(q)==20010 and q.get('lives')==6
 q.m[0x2fc]=62;q.call('dev_key');assert score(q)==100010 and q.get('speed_forced')==1
 q.m[0x2fc]=40;q.call('dev_key');assert score(q)==10 and q.get('score_wraplo')==1
 q.m[0x2fc]=50;frame(q);assert q.get('vault')==10 and q.m[0x2fc]==255
 print('PASS', 'PAL' if pal else 'NTSC','developer jump to all 10 vaults, E/S/R score events and real frame keyboard dispatch')
