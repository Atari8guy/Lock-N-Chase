"""Load real XEX segments into an instruction-level 40 KiB RAM model.
Not an OS, ANTIC, GTIA, POKEY or DOS emulator. ROM font is synthetic.
Reject accesses to absent RAM and writes to ROM, and reserve RAM < $2000
for OS/DOS (except OS shadows, CPU stack, and private zero-page state).
"""
exec(open('test_title.py').read().split('for pal,fps in')[0])
import struct
class RestrictedMemory(bytearray):
 def __getitem__(self,key):
  if isinstance(key,int) and 0xa000<=key<0xd000:
   raise AssertionError(('read outside 40K RAM',hex(key)))
  return super().__getitem__(key)
 def __setitem__(self,key,value):
  if isinstance(key,int):
   assert key<0xa000 or 0xd000<=key<0xd800,('write outside RAM/I/O',hex(key))
   assert key<0x300 or key>=0x2000,('write to resident DOS',hex(key))
  return super().__setitem__(key,value)
def load_xex(q,path):
 blob=path.read_bytes(); assert blob[:2]==b'\xff\xff'; i=2; segments=[]
 q.m=RestrictedMemory(65536)
 while i<len(blob):
  a,b=struct.unpack_from('<HH',blob,i);i+=4; n=b-a+1
  assert n>0 and i+n<=len(blob)
  assert (a,b)==(0x2e0,0x2e1) or 0x2000<=a<=b<0xa000
  assert all(b<c or a>d for c,d in segments)
  q.m[a:b+1]=blob[i:i+n];i+=n;segments.append((a,b))
 assert i==len(blob) and len(segments)==3
 assert segments[0][1]<0x4800 and segments[1][0]==0x9000
 return segments
for variant in ('','_dev'):
 code,S=assemble((ROOT/('locknchase'+variant+'.asm')).read_text())
 for pal,fps in ((True,50),(False,60)):
  q=CPU(); seg=load_xex(q,ROOT/('locknchase_v1_01'+variant+'.xex'))
  q.m[0xd014]=0 if pal else 14;q.m[0xd01f]=7;q.m[0xd010]=q.m[0xd011]=1;q.m[0x278]=q.m[0x279]=15
  q.pc=q.m[0x2e0]+256*q.m[0x2e1];assert q.pc==S['start']==0x2000
  for _ in range(100000):
   if q.pc==S['main']:break
   q.step()
  else:raise AssertionError('boot')
  check_title(q);assert '1.01' in screen(q,23)
  q.m[0xd01f]=3;frame(q);q.m[0xd01f]=7;frame(q) # select two players
  assert q.get('players_mode')==1
  q.m[0xd01f]=6;frame(q);check_real(q)
  q.m[0xd01f]=7;q.m[0x278]=14
  for _ in range(fps*3):frame(q)
  q.call('capturehit')
  for _ in range(45):frame(q)
  assert q.get('active_player')==1
  q.call('capturehit')
  for _ in range(45):frame(q)
  assert q.get('active_player')==0
  q.m[0xd01f]=3;frame(q);check_title(q)
  print('PASS',variant or 'standard',fps,'Hz, actual XEX segments, restricted memory, title/game/player switch/title',[(hex(a),hex(b)) for a,b in seg])
