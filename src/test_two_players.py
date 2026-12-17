"""Two-player turn isolation tests, using instruction-level CPU model."""
exec(open('test_title.py').read().split('for pal,fps in')[0])
def turn(q):
 old=q.get('active_player');q.call('capturehit');assert q.get('caught')==45
 for _ in range(45):frame(q)
 return q.get('active_player')!=old

def set_score(q,n):
 q.m[S['score']:S['score']+6]=bytes(16+int(c) for c in f'{n:06}')
 q.call('hudupdate')

def digits(q,addr):
 codes=[arr(q,'scorecodes',i) for i in range(10)]
 return int(''.join('0' if not c else str(c-5 if 5<=c<=14 else codes.index(c&127)) for c in q.m[addr:addr+6]))
for pal in (True,False):
 q=rawboot(pal);q.m[0x279]=15;q.m[0xd011]=1
 assert q.get('players_mode')==0 and screen(q,15).strip()=='1 PLAYER  OPTION: CHANGE'
 q.m[0xd01f]=3;frame(q);assert q.get('players_mode')==1 and '2 PLAYER' in screen(q,15)
 for _ in range(4):frame(q)
 assert q.get('players_mode')==1
 q.m[0xd01f]=7;frame(q);q.m[0xd01f]=6;frame(q);check_real(q)
 q.m[0xd01f]=7;frame(q)
 assert q.get('active_player')==0 and q.m[0x4802]==arr(q,'scorecodes',1)|128
 assert q.m[0x4801]==236 and q.m[0x481a]==15 and q.m[0x481b]==7
 # Player 1 reaches vault 3 and collects a coin, establishes active bonus and lock state.
 q.set('vault',3);q.call('newvault');set_score(q,1234)
 target=min(((x,y) for y in range(H) for x in range(W) if q.map(x,y)==2),key=lambda p:len(route(q,p)))
 for d in route(q,target):q.move(d)
 assert score(q)==1254 and q.get('remaining')==91
 q.set('lootindex',3);q.set('lootkind',2);q.set('loottime',45);q.call('lootpaint')
 q.set('lastx',10);q.set('lasty',36);q.call('lockdoor');assert q.get('locktime')>0
 auto1=bytes(q.m[S['auto_times']:S['auto_times']+4]);map1=bytes(q.m[0x6000:0x65ed]);art1=bytes(q.m[0x4850:0x4b98]);lock1=q.get('locktime')
 assert turn(q);assert q.get('active_player')==1 and q.get('vault')==1 and score(q)==0 and q.get('lives')==5
 assert digits(q,0x4806)==1254 and q.get('remaining')==92
 # Second controller or shared controller, both fire and movement.
 q.m[0x279]=14;q.call('readstick');assert q.get('want')==1
 q.m[0x279]=15;q.m[0x278]=7;q.set('dir',0);q.call('readstick');assert q.get('want')==4
 q.m[0x278]=15;q.m[0xd011]=0;q.call('game_fire');assert q.a==0
 q.m[0xd011]=1;q.m[0xd010]=0;q.call('game_fire');assert q.a==0
 q.m[0xd010]=1
 q.set('vault',2);q.call('newvault');set_score(q,4321)
 map2=bytes(q.m[0x6000:0x65ed]);art2=bytes(q.m[0x4850:0x4b98])
 assert turn(q);assert q.get('active_player')==0 and q.get('vault')==3 and score(q)==1254 and q.get('lives')==4
 assert digits(q,0x481d)==4321 and q.get('remaining')==91 and q.get('lootkind')==2 and q.get('loottime')==45
 assert bytes(q.m[S['auto_times']:S['auto_times']+4])==auto1
 assert q.get('locktime')==lock1 and bytes(q.m[0x6000:0x65ed])==map1 and bytes(q.m[0x4850:0x4b98])==art1
 assert q.pos()==START and q.get('invuln')==60
 # Eliminate player 1, then continue player 2 without switching back.
 q.set('lives',1);assert turn(q);assert q.get('active_player')==1 and q.get('player_dead')==1
 assert q.get('vault')==2 and score(q)==4321 and q.get('lives')==4
 assert bytes(q.m[0x6000:0x65ed])==map2 and bytes(q.m[0x4850:0x4b98])==art2
 assert not turn(q);assert q.get('lives')==3 and q.get('active_player')==1 and q.get('gameover')==0
 q.set('lives',1);assert not turn(q);assert q.get('gameover')==1 and q.m[S['player_dead']+1]==1
 assert bytes(q.m[0x4b98:0x4bc0])==bytes(ord(c)-32 for c in 'GAME OVER!  PRESS START'.ljust(38)+'0 ')
 assert bytes(q.m[S['highscore']:S['highscore']+6])==bytes([16,16,20,19,18,17])
 q.m[0xd01f]=6;frame(q);assert q.get('active_player')==0 and q.get('lives')==5 and score(q)==0 and q.get('player_ready')==0 and q.get('player_dead')==0
 q.m[0xd01f]=3;frame(q);assert q.get('menu_mode')==1 and q.get('players_mode')==1
 # Demonstration does not alternate players, show the other score or retain scores.
 q.m[0xd01f]=7;frame(q)
 q.set('menu_secs',1);q.set('menu_ticks',1);frame(q);assert q.get('menu_mode')==2 and q.get('active_player')==0
 assert q.m[0x4802]==0
 q.call('capturehit')
 for _ in range(45):frame(q)
 assert q.get('menu_mode')==1 and q.get('players_mode')==1
 print('PASS:', 'PAL' if pal else 'NTSC','OPTION selection, alternating turns, independent maps/coins/treasures/doors/lives/scores, controller 2/shared controls, elimination, restart, demo isolation.')
