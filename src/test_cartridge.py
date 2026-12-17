"""Boot actual cartridge bytes in CPU model with ROM write protection.
This does not emulate OS cartridge detection or physical ROM hardware."""
exec(open('test_title.py').read().split('for pal,fps in')[0])
code,S=assemble((ROOT/'locknchase_cart_engine.asm').read_text())
rom=(ROOT/'locknchase_v1_01.rom').read_bytes()
car=(ROOT/'locknchase_v1_01.car').read_bytes()
assert car[:16]==b'CART'+struct.pack('>III',2,sum(rom),0) and car[16:]==rom
entry,detect,flags,init=struct.unpack_from('<HBBH',rom,0x3ffa)
assert detect==0 and flags==4 and rom[init-0x8000]==0x60
class CartridgeMemory(bytearray):
 def __setitem__(self,k,v):
  if isinstance(k,int):
   assert k<0x8000 or 0xd000<=k<0xd800,('ROM or absent RAM write',hex(k))
  else:
   assert k.stop<=0x8000,('ROM slice write',k)
  super().__setitem__(k,v)
def rawboot(pal=False):
 q=CPU(); mem=bytearray(65536);mem[0x8000:0xc000]=rom
 # Synthetic font ROM, as in previous instruction-level tests.
 q.m=CartridgeMemory(mem);q.m[0xd014]=0 if pal else 14;q.m[0xd01f]=7;q.m[0xd010]=q.m[0xd011]=1;q.m[0x278]=q.m[0x279]=15
 q.pc=entry
 for _ in range(100000):
  if q.pc==S['start']:break
  q.step()
 else:raise AssertionError('cartridge loader timeout')
 assert q.m[0x2000:0x4800]==code[:0x2800]
 assert q.m[0xb400:S['static_end']]==code[0x9400:S['static_end']-0x2000]
 for _ in range(100000):
  if q.pc==S['main']:break
  q.step()
 else:raise AssertionError('game boot timeout')
 check_title(q);assert '1.01' in screen(q,23)
 print('PASS cartridge bootstrap, protected ROM, title', 'PAL' if pal else 'NTSC')
 return q
# Run the complete existing multiplayer test with cartridge boot and symbols.
exec('def turn(q):'+open('test_two_players.py').read().split('def turn(q):',1)[1])
