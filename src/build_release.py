"""v1.01 maintenance release: POKEY initialization fix, XEX and fixed 16K cartridge.
Cartridge ROM at $8000-$BFFF; code copied to $2000; static data stays in ROM.
"""
from build import *

def title_data(dev=False):
    old=','.join('$%02X'%(ord(c)-32) for c in 'VERSION 0.17 ')
    new=','.join('$%02X'%(ord(c)-32) for c in ('DEV TEST 1.01' if dev else 'VERSION 1.01 '))
    data=gen(); assert old in data
    return data.replace(old,new)

engine=(ROOT/'engine.asm').read_text().replace('compatibility build 0.17','maintenance release 1.01',1)
for dev in (False,True):
    e=engine
    suffix='_dev' if dev else ''
    if dev:
        e=e.replace('realframe:\n','realframe:\n    jsr dev_key\n',1).replace('    jsr title_enter\nmain:', '    lda #$ff\n    sta $02fc\n    jsr title_enter\nmain:',1)+(ROOT/'dev.asm').read_text()
    src,code,syms=align_display_lists(e+title_data(dev)+'\n    run start\n')
    (ROOT/('locknchase'+suffix+'.asm')).write_text(src)
    (ROOT/('locknchase_v1_01'+suffix+'.xex')).write_bytes(make_xex(code,syms))

# No DOS is booted by the cartridge: snapshots fit in $1000-$1BFF/$7400-$7FFF.
e=engine.replace('; Snapshots at $7800-$83ff and $8400-$8fff.', '; Cartridge snapshots at $1000-$1bff and $7400-$7fff.').replace('snapshot_bases:\n    .byte $78,$84','snapshot_bases:\n    .byte $10,$74')
assert 'snapshot_bases:\n    .byte $10,$74' in e
src,code,s=align_display_lists(e+title_data().replace('org $9000','org $B400')+'\n    run start\n')
assert s['start']==0x2000 and s['program_end']<=0x4800 and s['static_end']<=0xbec0
(ROOT/'locknchase_cart_engine.asm').write_text(src)
rom=bytearray([0xff]*0x4000)
# Copy fixed 40 pages into RAM, including harmless padding after the engine.
rom[:0x2800]=code[:0x2800]
rom[0x3400:s['static_end']-0x8000]=code[0x9400:s['static_end']-0x2000]
# ROM bootstrap. No stack or zero-page scratch used during copy.
loader='    org $BEC0\ncart_start:\n    lda #0\n    sta $d40e\n    sta $022f\n    sta $d400\n    ldx #0\ncart_copy:\n'
for page in range(40):
    loader+=f'    lda ${0x8000+page*256:04X},x\n    sta ${0x2000+page*256:04X},x\n'
# Loop too long for relative branch: use short branch and absolute jump.
loader+='    inx\n    beq cart_copied\n    jmp cart_copy\ncart_copied:\n    lda #$40\n    sta $d40e\n    jmp $2000\ncart_init:\n    rts\n'
b,ls=assemble(loader)
assert ls['cart_init']<0xbffa
rom[0x3ec0:ls['cart_init']-0x8000+1]=b[0x9ec0:ls['cart_init']-0x2000+1]
rom[0x3ffa:]=struct.pack('<HBBH',ls['cart_start'],0,4,ls['cart_init'])
assert len(rom)==16384
(ROOT/'cartridge_boot.asm').write_text(loader+'    org $BFFA\n    .word cart_start\n    .byte 0,4\n    .word cart_init\n')
(ROOT/'locknchase_v1_01.rom').write_bytes(rom)
(ROOT/'locknchase_v1_01.car').write_bytes(b'CART'+struct.pack('>III',2,sum(rom),0)+rom)
print('ROM',len(rom),'engine',hex(s['program_end']),'static',hex(s['static_end']),'boot',hex(ls['cart_init']))
