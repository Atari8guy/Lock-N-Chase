"""Render the final game bitmap and sprites from initialized CPU memory.
Approximate RGB palette and no cycle-accurate ANTIC/GTIA simulation. Pillow required.
"""
from PIL import Image
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
P={0:'#000000',1:'#2545c6',2:'#eeeeee',3:'#ffd05b',4:'#ec7598'}
COL={0x88:'#7489ed',0x2c:'#ffd05b',0xca:'#37bf67',0x4a:'#ec7598',0x6a:'#c88af0'}
def rgb(h):return tuple(bytes.fromhex(h.lstrip('#')))
def render(q,name):
 im=Image.new('RGB',(160,168));pix=im.load()
 for y in range(168):
  for x in range(160):
   ch=q.m[0x4850+(y//8)*40+x//4];v=(q.m[0x7000+(ch&127)*8+y%8]>>(6-2*(x%4)))&3
   k=4 if v==3 and ch&128 else v
   col=P[k]
   if k==3 and y%8 in (2,3) and y//8 in (4,8,12,16):col='#28a54c'
   pix[x,y]=rgb(col)
 # Hardware sprites: masks from actual PM memory, position from registers.
 for i in range(4):
  x=q.m[0xd000+i]-48; start=q.get('oldpm') if i==0 else arr(q,'eold',i-1)
  for y in range(8):
   mask=q.m[0x5400+i*256+start+y]
   if i==0:
    color=q.m[S['thiefcolors']+q.get('dli_nextpose')+y]
    col={0x6a:'#c88af0',0x6c:'#c88af0',0x1e:'#ffe46e',0x36:'#ef663d',0x2e:'#ffe46e',0x2c:'#ffd05b',0x46:'#ed654d',0x48:'#ee7560'}.get(color,'#edcf69')
   else:col=COL[[0x88,0x2c,0xca][i-1]]
   for bit in range(8):
    if mask&(128>>bit) and 0<=x+bit<160 and 0<=start-48+y<168:pix[x+bit,start-48+y]=rgb(col)
 # All four missiles combine to form red officer. Draw individual pairs.
 start=arr(q,'eold',3)
 for y in range(8):
  mask=q.m[0x5300+start+y]
  for i in range(4):
   x=q.m[0xd004+i]-48
   for bit in range(2):
    if mask&(1<<(2*i+1-bit)) and 0<=x+bit<160 and 0<=start-48+y<168:pix[x+bit,start-48+y]=rgb(P[4])
 im.resize((960,672),Image.Resampling.NEAREST).save(name)
q=boot();render(q,'manual_board.png')
# Demonstrate one manual lock and one automatic horizontal lock using the actual renderer.
place(q,START)
for i in range(4):cop(q,i,START)
x,y=next(p for p,k in GATES.items() if k=='V');q.set('lastx',x);q.set('lasty',y);q.call('lockdoor')
idx=3;seed=next(i for i in range(1,256) if (((i*2)&255)^(0x1d if i&128 else 0))&31==idx)
for i in range(4):put(q,'auto_times',i,250)
q.set('gate_rng',seed);put(q,'auto_times',0,1);q.call('tickauto')
# Recreate the normal actor starting locations without resetting the map.
for i,p in enumerate(COP_STARTS):cop(q,i,p)
q.call('drawpolice');render(q,'manual_gates.png')
# Reuse the assembled treasure tile design, not invented artwork.
for i in range(11):
 im=Image.new('RGB',(8,8),'black');p=im.load()
 for y in range(8):
  for x in range(8):
   ch=q.m[0x7000+(64+i*2+x//4)*8+y];v=(ch>>(6-2*(x%4)))&3
   p[x,y]=rgb(P[4 if v==3 else v])
 im.resize((64,64),Image.Resampling.NEAREST).save(f'treasure_{i}.png')
