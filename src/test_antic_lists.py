"""Validate ANTIC's actual 1 KB display-list address wrapping, not just CPU pointers."""
from build import *

def scan(code, start, expected):
    mem=bytearray(65536);mem[0x2000:0x2000+len(code)]=code
    pc=start; out=[]
    def fetch():
        nonlocal pc
        v=mem[pc];pc=(pc&0xfc00)|((pc+1)&0x3ff);return v
    for _ in range(100):
        op=fetch();out.append(op)
        if op&15==1:
            dest=fetch()|(fetch()<<8)
            assert op==0x41 and dest==start,(hex(op),hex(dest),hex(start))
            assert out==expected,(out,expected)
            return
        if op&15 and op&0x40:
            addr=fetch()|(fetch()<<8)
            assert 0x4800<=addr<0x4c00,hex(addr)
    raise AssertionError('no JVB')

title=[0x70]*3+[0x42]+[2]*5+[0x47,0x42]+[2]*15+[0x41]
game=[0x70]*3+[0xc4,0x70,0x44]+[4]*19+[0x84,2,0x41]
code,s=assemble((ROOT/'locknchase.asm').read_text())
for label,ops in [('title_list',title),('displaylist',game)]:
    scan(code,s[label],ops)
    print('PASS:',label,hex(s[label]),'ANTIC fetch, LMS addresses, JVB loop')
