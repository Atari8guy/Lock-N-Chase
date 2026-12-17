"""Check PMG RAM and register writes (not GTIA video emulation)."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
q=boot()
assert q.m[0x26f]==q.m[0xd01b]==0x11 and q.m[0xd00c]==0
assert list(q.m[0x2c0:0x2c4])==[0x1e,0x88,0x2c,0xca]
assert q.m[0x2c7]==0x4a
# Independent sprite pages, even with all five sharing the same scanlines.
for i in range(4):cop(q,i,(4+8*i,4))
place(q,(18,4))
base=[0x5500,0x5600,0x5700,0x5300]
def expected(label,pose):return bytes(q.m[S[label]+pose*8:S[label]+pose*8+8])
def check_cops(poses):
 for i,b in enumerate(base):
  y=arr(q,'eold',i);x=48+arr(q,'ex',i)*4
  assert q.m[b+y:b+y+8]==expected('copbody',poses[i]),(i,poses[i])
  assert not any(q.m[b:b+y]) and not any(q.m[b+y+8:b+256]),i
  if i<3:assert q.m[0xd001+i]==x
  else:assert list(q.m[0xd004:0xd008])==[x+6,x+4,x+2,x]
for direction in range(5):
 for gait in (0,4):
  for clock in (0,8,16,24):
   q.m[0x14]=clock
   for i in range(4):put(q,'ed',i,direction);put(q,'eanim',i,gait)
   q.call('drawpolice');check_cops([direction*4+int(gait!=0)+2*int(bool((clock+8*i)&16)) for i in range(4)])
   snapshot=bytes(q.m[0x5500:0x5600]);hp=q.m[0xd001]
   q.set('dir',direction);q.set('anim',gait);q.call('drawplayer')
   assert bytes(q.m[0x5500:0x5600])==snapshot and q.m[0xd001]==hp
   y=q.get('oldpm');assert q.m[0x5400+y:0x5400+y+8]==expected('thiefbody',direction*2+int(gait!=0))
# Head changes while body/legs are unchanged at a fixed direction/gait.
for direction in range(5):
 for gait in range(2):
  left=expected('copbody',direction*4+gait);right=expected('copbody',direction*4+2+gait)
  assert left[:4]!=right[:4] and left[4:]==right[4:]
 assert expected('thiefbody',direction*2)[:3]!=expected('thiefbody',direction*2+1)[:3]
# Move all officers to different scanlines, verify old masks cleared.
for i in range(4):
 cop(q,i,(4+8*i,12+4*i));put(q,"ed",i,4)
q.m[0x14]=0;q.call('drawpolice');check_cops([16+int(bool(arr(q,'eanim',i)&4))+2*int(bool(8*i&16)) for i in range(4)])
for time,pose in [(30,21),(28,20),(26,21),(0,0)]:
 q.set('stuntime',time);q.call('drawpolice');check_cops([pose]*4 if time else [16+int(bool(arr(q,'eanim',i)&4))+2*int(bool(8*i&16)) for i in range(4)])
 assert list(q.m[0x2c1:0x2c4])==([0x6a]*3 if time else [0x88,0x2c,0xca])
 assert q.m[0x2c7]==0x4a # never recolour doors/coins to animate fourth cop
for time,pose in [(45,10),(32,11),(21,12)]:
 q.set('caught',time);q.call('drawplayer');y=q.get('oldpm');assert q.m[0x5400+y:0x5400+y+8]==expected('thiefbody',pose)
q.call('resetactors');assert q.get('caught')==q.get('stuntime')==0
# DLI location and emitted color sequence, for every vertical scanline
# the game can occupy. This is an instruction trace, not ANTIC emulation.
assert q.m[0x200]+256*q.m[0x201]==S['thief_dli']
assert q.m[0xd40e]==0xc0
class TraceRAM(bytearray):
 def __init__(self,old):super().__init__(old);self.trace=[];self.line=None
 def __getitem__(self,k):
  if k==0xd40b and self.line is not None:return self.line//2
  return super().__getitem__(k)
 def __setitem__(self,k,v):
  if isinstance(k,int) and k in (0xd40a,0xd012,0xd017,0xd018):self.trace.append((k,v))
  if k==0xd40a and self.line is not None:
   self.line+=1+getattr(self,"late",0);self.late=0
  super().__setitem__(k,v)
q.m=TraceRAM(q.m)
def irq(start,late=0):
 q.m.line=None
 q.m[0xd40b]=(start-1)//2
 q.m.line=start-1
 # Dispatch reads original VCOUNT; delay first WSYNC to model missed deadline.
 q.m.late=late
 q.m.trace.clear();q.a,q.x,q.y,q.p=0x12,0x34,0x56,0x81
 sp=q.sp;q.push(0xff);q.push(0xff);q.push(q.p);q.pc=S['thief_dli']
 for _ in range(1000):
  if q.pc==0xffff:break
  q.step()
 else:raise AssertionError('DLI return')
 assert (q.a,q.x,q.y,q.p,q.sp)==(0x12,0x34,0x56,0x81,sp)
 q.m.line=None
 return list(q.m.trace)
# Check fixed horizontal gate events merged with the thief stream, all heights.
for y in range(48,209):
 q.set('py',(y-48)//4);q.set('phase',(y-48)%4);q.set('dir',2);q.set('anim',4 if y&1 else 0);q.call('drawplayer')
 assert q.get('oldpm')==y and q.get('dli_delay')==y%8
 row=(y-48)//8;rows=[6,7,*range(10,30)];d=S['displaylist']
 gate_rows={4,8,12,16}
 expected={3,rows[row]}|{rows[r] for r in gate_rows if r not in (row+1,row+2)}
 if row!=20:expected.add(rows[21])
 assert {i for i in [3,*rows] if q.m[d+i]&128}==expected,(y,expected)
 pose=q.get('dli_pose');colors=list(q.m[S['thiefcolors']+pose:S['thiefcolors']+pose+8]);assert len(set(colors))==3
 events={3:40,**{off:48+8*r for r,off in enumerate(rows)}}
 for late in (0,1,2):
  p0={};pf2={};c2=0xc6
  for i in sorted(expected):
   start=events[i];line=start-1
   # Simulate a delayed first WSYNC only at the automatic-gate or merged thief interrupts.
   delay=late if i in {rows[r] for r in gate_rows} or i==rows[row] else 0
   if i==rows[row] and row>=19:delay=0 # existing bottom status handling not changed
   writes=irq(start,delay)
   first=True
   for k,v in writes:
    if k==0xd40a:line+=1+(delay if first else 0);first=False
    elif k==0xd012:p0[line]=v
    elif k==0xd017:raise AssertionError('unexpected wall colour write')
    elif k==0xd018:pf2[line]=v
   if late==0:assert line<min([events[j]-1 for j in expected if j>i] or [240]),(y,i,line)
  if late==0:assert [p0[j] for j in range(y,y+8)]==colors,(y,p0,colors)
  for line in range(40,224):
   if line in pf2:c2=pf2[line]
   # Only actual gate pixels and actual coin pixels matter. The preceding
   # two blank lines are intentionally green as a timing guard.
   if line>=216:assert c2==0xc6,(y,late,line,c2)
   elif any(line in (48+r*8+2,48+r*8+3) for r in gate_rows):assert c2==0xc6,(y,late,line,c2)
   elif line>=48 and (line-48)%8 in (6,7):assert c2==0x2c,(y,late,line,c2)
   elif not any(line in (48+r*8,48+r*8+1) for r in gate_rows):assert c2==0x2c,(y,late,line,c2)
print('PASS: 161 thief heights, guarded PF2 bands, nominal P0 colours, simulated gate palette timing delays')
