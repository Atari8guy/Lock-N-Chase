from build import *
engine=(ROOT/'engine.asm').read_text().replace('realframe:\n','realframe:\n    jsr dev_key\n',1).replace('    jsr title_enter\nmain:', '    lda #$ff\n    sta $02fc\n    jsr title_enter\nmain:',1)
# Keep all code/data intact; title version uses same width.
data=gen(); old=bytesline([ord(c)-32 for c in 'VERSION 0.17 ']).strip()
# replace title record text bytes only, preserving its header
needle=','.join('$%02X'%(ord(c)-32) for c in 'VERSION 0.17 ')
replacement=','.join('$%02X'%(ord(c)-32) for c in 'DEV TEST 0.17')
assert needle in data and len(needle)==len(replacement)
data=data.replace(needle,replacement)
src,code,syms=align_display_lists(engine+(ROOT/'dev.asm').read_text()+data+'\n    run start\n')
(ROOT/'locknchase_dev.asm').write_text(src)
xex=make_xex(code,syms)
(ROOT/'locknchase_v17_dev.xex').write_bytes(xex)
print('DEV:',len(xex),'bytes, end',hex(0x2000+len(code)-1))
