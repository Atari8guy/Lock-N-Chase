"""Instruction-level tests of the title and attract mode (no video emulation)."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
def rawboot(pal=False):
 q=CPU();q.m[0xd014]=0 if pal else 14;q.m[0xd01f]=7;q.m[0xd010]=1;q.m[0x278]=15;q.pc=S['start']
 for _ in range(100000):
  if q.pc==S['main']:return q
  q.step()
 raise AssertionError('boot')
def screen(q,row):return ''.join(chr((x&127)+32) for x in q.m[0x4800+row*40:0x4800+(row+1)*40])
def listptr(q):return q.m[0x230]+q.m[0x231]*256
def check_title(q):
 assert q.get('menu_mode')==1 and q.m[0xd40e]==0x40 and q.m[0xd01d]==0
 assert q.m[0x22f]==0x22 and q.m[0x2f4]==0xe0 and listptr(q)==S['title_list']
 assert "LOCK 'N' CHASE" in ''.join(chr((x&63)+32) for x in q.m[0x48f0:0x4904]) and 'PRESS START OR FIRE TO PLAY' in screen(q,17)
 assert 'OPTION: RETURN TO TITLE' in screen(q,21)
 assert screen(q,14)[19:25]==''.join(chr(v+32) for v in q.m[S['highscore']:S['highscore']+6])
def check_real(q):
 assert q.get('menu_mode')==0 and q.get('remaining')==92 and q.pos()==START and q.get('lives')==5
 assert q.get('audio_id')==3 and q.m[0xd40e]==0xc0 and q.m[0xd01d]==3
 assert q.m[0x22f]==0x3e and q.m[0x2f4]==0x70 and listptr(q)==S['displaylist']
 assert score(q)==0
for pal,fps in [(True,50),(False,60)]:
 q=rawboot(pal);check_title(q)
 for _ in range(fps*10-1):frame(q)
 assert q.get('menu_mode')==1
 frame(q);assert q.get('menu_mode')==2 and q.get('audio_id')==0 and q.pos()==START
 assert q.m[0x22f]==0x3e and q.m[0x2f4]==0x70 and listptr(q)==S['displaylist']
 for _ in range(120):frame(q)
 assert q.get('menu_mode')==2 and q.get('remaining')<92 and q.pos()!=START,(q.get('remaining'),q.pos())
 assert q.get('audio_id')==0 and q.m[0xd201]==0
 assert bytes(q.m[S['highscore']:S['highscore']+6])==bytes([16]*6)
 q.m[0xd010]=0;frame(q);check_real(q)
 q.m[0xd010]=1;q.m[0x278]=14
 for _ in range(12):frame(q)
 assert q.pos()!=START
 # Return to title via OPTION and retain real high score.
 q.m[S['score']:S['score']+6]=bytes([16,16,16,17,18,19]);q.call('hudupdate')
 q.m[0xd01f]=3;frame(q);check_title(q);assert screen(q,14)[19:25]=='000123'
 q.m[0xd01f]=7;frame(q);q.m[0xd01f]=6;frame(q);check_real(q)
 assert bytes(q.m[S['highscore']:S['highscore']+6])==bytes([16,16,16,17,18,19])
 # A full unattended cycle always returns to title, and never retains demo score.
 q=rawboot(pal)
 for _ in range(fps*10):frame(q)
 for _ in range(fps*20+1):
  frame(q)
  if q.get('menu_mode')==1:break
 else:raise AssertionError('demo did not return to title')
 check_title(q);assert bytes(q.m[S['highscore']:S['highscore']+6])==bytes([16]*6)
 print('PASS:', 'PAL' if pal else 'NTSC','title, 10s idle, moving demo, silent audio, high-score isolation, fire/START, OPTION, fresh game and demo return.')
# START and fire from title separately, including held input across return.
for button in (0xd01f,0xd010):
 q=rawboot();q.m[button]=6 if button==0xd01f else 0;frame(q);check_real(q)
print('PASS: both title-screen start inputs.')
