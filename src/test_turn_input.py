"""Regression for invalid or conflicting second-port input during a turn switch."""
exec(open('test_two_players.py').read().split('for pal in (True,False):')[0])
valid={5,6,7,9,10,11,13,14,15}
for pal in (True,False):
 for invalid in sorted(set(range(16))-valid):
  q=rawboot(pal);q.m[0xd011]=1;q.m[0x279]=invalid
  q.m[0xd01f]=3;frame(q);q.m[0xd01f]=7;frame(q)
  q.m[0xd01f]=6;frame(q);q.m[0xd01f]=7;frame(q)
  assert turn(q) and q.get('active_player')==1
  assert q.pos()==START and q.get('phase')==0 and q.get('want')==0
  for _ in range(16):frame(q)
  assert q.pos()==START and q.get('phase')==0,(invalid,q.pos())
  q.m[0x278]=14
  for _ in range(16):frame(q)
  assert q.pos()[1]<36 and q.get('dir')==1,(invalid,q.pos())
  # Intentional shared-stick input wins even when both ports are valid.
  q.m[0x279]=11;q.call('game_stick');assert q.a==14
  # Dedicated second stick remains usable when stick 1 is released.
  q.m[0x278]=15;q.call('game_stick');assert q.a==11
  # On subsequent turns the saved board also respawns correctly.
  q.m[0x279]=invalid;assert turn(q) and q.get('active_player')==0
  assert turn(q) and q.get('active_player')==1 and q.pos()==START
  for _ in range(16):frame(q)
  assert q.pos()==START and q.get('phase')==0
  q.m[0x279]=14
  for _ in range(16):frame(q)
  assert q.pos()[1]<36,(invalid,q.pos())
 print('PASS:', 'PAL' if pal else 'NTSC', 'all seven impossible port-2 readings, fresh and resumed P2 gate spawn, neutral idle, shared and dedicated joystick entry, conflicting port input.')
