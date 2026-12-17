"""Instruction-level tests for the prototype. Not an Atari hardware emulator."""
from build import *
from collections import deque
src=(ROOT/'locknchase.asm').read_text(); code,S=assemble(src)
class CPU:
 def __init__(self):
  self.m=bytearray(65536);self.m[0x2000:0x2000+len(code)]=code;self.a=self.x=self.y=0;self.p=0;self.sp=255;self.pc=0
  self.rev={v:(op,mode) for op,spec in OPS.items() for mode,v in spec.items()}
 def nz(self,v):
  v&=255;self.p=(self.p&~130)|(128 if v&128 else 0)|(2 if v==0 else 0);return v
 def carry(self,c):self.p=(self.p&~1)|int(bool(c))
 def fetch(self):v=self.m[self.pc];self.pc=(self.pc+1)&65535;return v
 def push(self,v):self.m[0x100+self.sp]=v&255;self.sp=(self.sp-1)&255
 def pop(self):self.sp=(self.sp+1)&255;return self.m[0x100+self.sp]
 def step(self):
  op,mode=self.rev[self.fetch()];addr=None;v=None
  if mode=='imm':v=self.fetch()
  elif mode=='rel':v=self.fetch();v=v if v<128 else v-256
  elif mode=='zp':addr=self.fetch()
  elif mode=='indy':
   z=self.fetch();addr=(self.m[z]+256*self.m[(z+1)&255]+self.y)&65535
  elif mode in ('abs','absx','absy'):
   addr=self.fetch()+256*self.fetch();addr=(addr+(self.x if mode=='absx' else self.y if mode=='absy' else 0))&65535
  elif mode=='acc':v=self.a
  if addr is not None:v=self.m[addr]
  if op in ('lda','ldx','ldy'):setattr(self,op[-1],self.nz(v))
  elif op in ('sta','stx','sty'):self.m[addr]=getattr(self,op[-1])
  elif op in ('inc','dec'):self.m[addr]=self.nz(v+(1 if op=='inc' else -1))
  elif op in ('inx','iny','dex','dey'):
   r=op[-1];setattr(self,r,self.nz(getattr(self,r)+(1 if op[0]=='i' else -1)))
  elif op in ('tax','tay','txa','tya'):setattr(self,op[-1],self.nz(getattr(self,op[1])))
  elif op in ('cmp','cpx','cpy'):
   r=self.a if op=='cmp' else getattr(self,op[-1]);self.carry(r>=v);self.nz(r-v)
  elif op in ('adc','sbc'):
   r=self.a+(v if op=='adc' else -v-1)+(self.p&1);self.carry(r>=256 if op=='adc' else r>=0);self.a=self.nz(r)
  elif op in ('and','ora','eor'):self.a=self.nz(self.a&v if op=='and' else self.a|v if op=='ora' else self.a^v)
  elif op in ('asl','lsr'):
   self.carry(v&128 if op=='asl' else v&1);self.a=self.nz(v<<1 if op=='asl' else v>>1)
  elif op=='clc':self.carry(False)
  elif op=='sec':self.carry(True)
  elif op in ('cld','nop'):pass
  elif op=='pha':self.push(self.a)
  elif op=='pla':self.a=self.nz(self.pop())
  elif op=='jmp':self.pc=addr
  elif op=='jsr':r=self.pc-1;self.push(r>>8);self.push(r);self.pc=addr
  elif op=='rts':self.pc=(self.pop()+256*self.pop()+1)&65535
  elif op=='rti':self.p=self.pop();self.pc=self.pop()+256*self.pop()
  elif op[0]=='b':
   test={'beq':bool(self.p&2),'bne':not self.p&2,'bcc':not self.p&1,'bcs':bool(self.p&1),'bpl':not self.p&128,'bmi':bool(self.p&128)}[op]
   if test:self.pc=(self.pc+v)&65535
  else:raise ValueError(op)
 def call(self,name,a=None):
  if a is not None:self.a=a
  self.push(0xff);self.push(0xfe);self.pc=S[name]
  for i in range(100000):
   if self.pc==0xffff:return
   self.step()
  raise AssertionError(name)
 def get(self,k):return self.m[S[k]]
 def set(self,k,v):self.m[S[k]]=v
 def pos(self):return self.get('px'),self.get('py')
 def map(self,x,y):return self.m[0x6000+y*W+x]
 def move(self,d):
  assert self.get('phase')==0
  self.set('want',d);self.set('dir',0)
  for _ in range(4):self.call('moveplayer')
  self.call('drawplayer')
 def hud(self):return ''.join(chr(x+32) for x in self.m[0x4828:0x4850])
def boot(pal=False):
 q=CPU();q.m[0xd014]=0 if pal else 14;q.m[0xd01f]=7;q.m[0xd010]=1;q.m[0x278]=15;q.pc=S['start']
 for _ in range(100000):
  if q.pc==S['main']:
   q.set('menu_mode',0);q.call('game_enter');return q
  q.step()
 raise AssertionError('boot')
def frame(q):
 q.pc=S['main'];q.step();q.m[0x14]=(q.m[0x14]+1)&255
 for _ in range(100000):
  if q.pc==S['main']:return
  q.step()
 raise AssertionError('frame')
def arr(q,k,i):return q.m[S[k]+i]
def put(q,k,i,v):q.m[S[k]+i]=v
def place(q,p):
 for k,v in [('px',p[0]),('py',p[1]),('phase',0),('dir',0),('want',0)]:q.set(k,v)
 q.call('drawplayer')
def cop(q,i,p):
 for k,v in [('ex',p[0]),('ey',p[1]),('enx',p[0]),('eny',p[1]),('ed',0),('ephase',0)]:put(q,k,i,v)
def score(q):return int(q.hud()[6:12])
def route(q,target):
 todo=deque([(q.pos(),[])]);seen={q.pos()}
 while todo:
  (x,y),path=todo.popleft()
  if (x,y)==target:return path
  for d,(nx,ny) in enumerate([(x,y-1),(x,y+1),(x-1,y),(x+1,y)],1):
   if ny==q.get('tunnelrow'):nx%=W
   if 0<=nx<W and 0<=ny<H and q.map(nx,ny) not in (1,5,6,9,23,24) and (nx,ny) not in seen:
    if (nx|ny)&1:
     xx=2*nx-x;yy=2*ny-y
     if 0<=xx<W and 0<=yy<H and q.map(xx,yy) in (5,6,9,23,24):continue
    seen.add((nx,ny));todo.append(((nx,ny),path+[d]))
 raise AssertionError(('unreachable',target,q.pos()))
q=boot();assert q.pos()==START and q.get('remaining')==92 and q.m[0x2f4]==0x70
assert q.m[0xd000]==160 and q.get('oldpm')==200
assert bytes(q.m[0x02c4:0x02c9])==bytes([0x84,0x0e,0xc6,0x4a,0])
for v in range(1,11):
 q.set('vault',v);q.call('newvault');row=TUNNELS[0 if v%2 else 1];other=TUNNELS[1 if v%2 else 0]
 assert q.get('tunnelrow')==row
 for y,r in enumerate(MAZE):
  for x,c in enumerate(r):
   expected=1 if y==other and x in (0,1,35,36) else {'#':1,' ':0,'.':2,'H':3,'V':4,'A':22,'E':9}[c]
   assert q.map(x,y)==expected,(x,y,q.map(x,y),expected)
   if c=='.':route(q,(x,y))
   if expected!=1:assert all(art[yy][xx]==0 for yy in range(y*4,min(168,y*4+8)) for xx in range(x*4,x*4+8)),(x,y)
 place(q,(0,row));q.move(3);assert q.pos()==(36,row);q.move(4);assert q.pos()==(0,row)
print('PASS: 37x41 map, 92 reachable coins in all 10 vaults, both tunnel wraps and static sprite clearance.')
for gate in EXITS:
 q=boot()
 while q.get('remaining'):
  target=next((x,y) for y in range(H) for x in range(W) if q.map(x,y)==2)
  for d in route(q,target):q.move(d)
 assert score(q)==1840 and all(q.map(*p)==10 for p in EXITS)
 for d in route(q,gate):q.move(d)
 assert q.get('vault')==2 and q.get('remaining')==92 and score(q)==1840
print('PASS: actual movement collects every coin, both exits advance vault, score preserved.')
q=boot();place(q,(18,36));q.set('want',3)
for i in range(1,4):
 q.call('moveplayer');q.call('drawplayer');assert q.pos()==(18,36) and q.get('phase')==i and q.m[0xd000]==120-i
q.call('moveplayer');assert q.pos()==(17,36)
place(q,(12,36));q.set('want',4);q.call('moveplayer');q.call('moveplayer');q.set('want',1);q.call('moveplayer');assert q.get('dir')==1 and q.get('phase')==1
print('PASS: four-step smooth interpolation and two-step late turning.')
for pal,fps in [(True,50),(False,60)]:
 q=boot(pal);q.set('cop_delay',0);place(q,(18,36));q.m[0x278]=11
 for _ in range(fps):q.set('invuln',255);frame(q)
 assert q.get('anim')==50 and [arr(q,'eanim',i) for i in range(4)]==[40]*4,(pal,q.get('anim'),[arr(q,'eanim',i) for i in range(4)])
 for f in range(600):
  q.set('invuln',255)
  if f%79==0:q.m[0x278]=[11,14,7,13][(f//79)%4]
  if f%61==0:q.set('lastx',10);q.set('lasty',36);q.call('lockdoor')
  frame(q)
  for i in range(4):
   assert q.map(arr(q,'ex',i),arr(q,'ey',i)) not in ((1,9,10,23,24) if arr(q,'eheld',i) else (1,5,6,9,10,23,24))
   if arr(q,'ephase',i):assert q.map(arr(q,'enx',i),arr(q,'eny',i)) not in ((1,9,10,23,24) if arr(q,'eheld',i) else (1,5,6,9,10,23,24))
 print('PASS:', 'PAL' if pal else 'NTSC','50/40 movement steps per second and 600 frames of police navigation.')
q=boot();g=(10,36);place(q,(11,36));q.set('lastx',g[0]);q.set('lasty',g[1]);q.call('lockdoor');assert q.map(*g)==4
place(q,(12,36));q.call('lockdoor');assert q.map(*g)==6 and q.get('locktime')==210
q.call('candidate',3);assert q.p&1
for p in [(30,36),(10,4)]:q.set('lastx',p[0]);q.set('lasty',p[1]);q.call('lockdoor')
assert q.map(30,36)==6 and q.map(10,4)==4
for _ in range(210):q.call('tickdoors')
assert q.map(*g)==q.map(30,36)==4
q=boot();a=AUTO[0];idx=list(p for p,k in GATES.items() if k in 'HV').index(a)
seed=next(i for i in range(1,256) if (((i*2)&255)^(0x1d if i&128 else 0))&31==idx-21)
place(q,(a[0],a[1]-1));q.set('gate_rng',seed);put(q,'auto_times',0,1);q.call('tickauto');assert q.map(*a)==3
place(q,START);q.set('gate_rng',seed);put(q,'auto_times',0,1);q.call('tickauto');assert q.map(*a)==23
place(q,(a[0],a[1]-2));q.call('candidate',2);assert q.p&1
for _ in range(24):q.call('tickauto')
assert q.map(*a)==3
print('PASS: two-door limit, fine collision, occupied-door guard, timed red and green gate reopening.')
for v in (1,2):
 for pair in range(S['trap_pairs']):
  a=(arr(q,'trapax',pair),arr(q,'trapay',pair));b=(arr(q,'trapbx',pair),arr(q,'trapby',pair));off=arr(q,'trapoffset',pair);n=arr(q,'traplength',pair)
  inside={(arr(q,'trapcellx',j),arr(q,'trapcelly',j)) for j in range(off,off+n)}
  safe=[p for p in inside if all(max(abs(p[0]-g[0]),abs(p[1]-g[1]))>=2 for g in (a,b))];assert safe
  for order in ((a,b),(b,a)):
   for count,points in enumerate((0,100,300,1000,2000)):
    q=boot();q.set('vault',v);q.call('newvault')
    for i in range(4):cop(q,i,safe[i%len(safe)] if i<count else START)
    for x,y in order:q.set('lastx',x);q.set('lasty',y);q.call('lockdoor');assert q.map(x,y) in (5,6)
    assert score(q)==points,(pair,count,score(q))
    for _ in range(80):q.call('updatepolice')
    assert all((arr(q,'ex',i),arr(q,'ey',i)) in inside for i in range(count))
print('PASS: four corner traps, both gate orders and vault tunnel modes, all bonus scores and confinement.')
center=0x4850+(CENTER[1]//2)*40+CENTER[0]
treasure=0x4850+(TREASURE[1]//2)*40+TREASURE[0]
q=boot();assert q.map(*CENTER)==2
for i in range(7):
 q.set('remaining',arr(q,'lootthreshold',i));q.call('lootupdate');kind=arr(q,'loottypes',i)
 assert q.get('lootkind')==kind and q.m[center if kind==1 else treasure]==arr(q,'tileleft',11 if kind==1 else 12)
 for _ in range(500):q.call('lootupdate')
 assert q.get('lootkind')==0 and q.map(*CENTER)==2
q=boot();q.set('lootindex',7);place(q,CENTER)
for total in (500,1500,3500,7500):
 q.set('lootkind',1);q.set('loottime',80);q.call('lootupdate');assert score(q)==total and q.get('stuntime')==30
for v,points in enumerate((200,300,500,100,800,1000,2000,400,3000,5000),1):
 q=boot();q.set('vault',v);q.set('lootindex',7);q.set('lootkind',2);q.set('loottime',80);q.call('lootpaint');assert q.m[treasure]==arr(q,'tileleft',11+v)
 place(q,TREASURE);q.call('lootupdate');assert score(q)==points and q.get('stuntime')==0
q=boot();q.set('stuntime',30);cop(q,0,START);q.call('checkcapture');assert q.get('lives')==5
q.set('stuntime',0);q.call('checkcapture');assert q.get('lives')==4 and q.get('caught')==45
for _ in range(45):frame(q)
assert q.pos()==START and q.get('invuln')==60
for life in range(3,-1,-1):
 q.call('capturehit');assert q.get('lives')==life
 for _ in range(45):frame(q)
assert q.get('gameover')==1
q.m[0xd01f]=6;frame(q);assert q.get('lives')==5 and q.get('gameover')==0
q.m[S['score']:S['score']+6]=bytes([16,17,25,25,24,16]);q.call('add20');q.call('hudupdate');assert score(q)==20000 and q.get('lives')==6
q.call('resetgame');assert score(q)==0 and bytes(q.m[S['highscore']:S['highscore']+6])==bytes([16,18,16,16,16,16])
print('PASS: seven loot events, all bag and treasure scores, immunity, capture, lives, game over, restart, extra life, high score.')
