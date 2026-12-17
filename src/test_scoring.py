"""Six-digit score, rollover, high score, and independent speed milestone tests."""
exec(open('test_two_players.py').read().split('for pal in (True,False):')[0])
def set_raw(q,n):
 q.m[S['score']:S['score']+6]=bytes(16+int(c) for c in f'{n:06}')
def wrap(q):return q.get('score_wraplo')+256*q.get('score_wraphi')
def highwrap(q):return q.get('high_wraplo')+256*q.get('high_wraphi')
for pal in (True,False):
 for mode in range(4):
  q=boot(pal);q.set('difficulty',mode);q.call('newvault');set_raw(q,19980);q.call('audio_reset');q.call('add20');q.call('hudupdate')
  assert score(q)==20000 and q.get('lives')==6 and q.get('audio_id')==8
  set_raw(q,99990);q.call('audio_reset');q.call('add20');q.call('hudupdate')
  assert score(q)==100010 and q.get('lives')==6 and q.get('speed_forced')==1 and q.get('difficulty')==mode and q.m[0x4826]==59 and q.get('audio_id')==8
  assert digits(q,0x4806)==100010 and digits(q,0x4814)==100010
  q.call('effective_speed');assert q.a==3
  # New doors and rewards use the forced speed without changing the menu selection.
  q.set('lastx',10);q.set('lasty',36);place(q,(12,36));q.call('lockdoor');assert q.get('locktime')==130
  q.set('remaining',72);q.call('lootupdate');assert q.get('loottime')==60
  set_raw(q,299990);q.call('hudupdate');q.call('add20');q.call('hudupdate')
  assert score(q)==10 and wrap(q)==1 and highwrap(q)==1 and digits(q,0x4814)==10 and q.get('speed_forced')==1
  q.call('resetgame');assert score(q)==0 and wrap(q)==0 and not q.get('speed_forced') and q.get('difficulty')==mode
  set_raw(q,299990);q.call('hudupdate');assert highwrap(q)==1 and digits(q,0x4814)==10
  q.call('add20');q.call('hudupdate');assert score(q)==10 and wrap(q)==1
 # Two-player snapshot must retain 100k flag, six digits and rollover count independently.
 q=boot(pal);q.set('players_mode',1);q.call('game_enter');set_raw(q,99990);q.set('extraearned',1);q.call('add20');q.call('hudupdate')
 assert turn(q) and q.get('active_player')==1 and not q.get('speed_forced') and score(q)==0 and digits(q,0x4806)==100010
 set_raw(q,55000);q.call('hudupdate');assert turn(q) and q.get('active_player')==0 and score(q)==100010 and q.get('speed_forced')==1 and q.m[0x4826]==59 and digits(q,0x481d)==55000
 set_raw(q,299990);q.call('add20');q.call('hudupdate');assert wrap(q)==1
 assert turn(q) and score(q)==55000 and wrap(q)==0 and not q.get('speed_forced') and q.m[0x4826]==26
 assert turn(q) and score(q)==10 and wrap(q)==1 and q.get('speed_forced')==1
 print('PASS', 'PAL' if pal else 'NTSC', 'six digits, 20k extra life, 100k whistle and speed, 300k rollover, cumulative high score, menu selection and independent player states')
