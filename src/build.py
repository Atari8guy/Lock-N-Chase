#!/usr/bin/env python3
"""Generate data and assemble the self-contained Atari XEX (no dependencies)."""
from pathlib import Path
import re,struct
ROOT=Path(__file__).resolve().parent
from layout import *
# Side passage starts from the Intellivision screenshot.
# Order: blue, yellow, green, red. Leave layout.SPAWNS unchanged to
# preserve the existing coin placement and maze artwork.
COP_STARTS=((34,20),(34,28),(2,28),(2,20))
# tile ids 0 floor,1 wall,2 coin,3/4 gate,5/6 locked gate,7/8 thief,9 closed exit,10 open exit
TILES=[
['00000000']*8,
['11111111']*8,
['00000000','00000000','00000000','00000000','00000000','00000000','00330000','00330000'],
['00000000']*8,
['00000000']*8,
['00000000','00000000','33333333','33333333','00000000','00000000','00000000','00000000'],
['00033000']*8,
['00022000','00222200','02222220','00033000','00222200','02222220','00200200','02000020'],
['00022000','00222200','02222220','00033000','00222200','02222220','00022000','00200200'],
['00000000','00000000','00000000','33333333','33333333','00000000','00000000','00000000'],
['10000001','10000001','10000001','10000001','10000001','10000001','10000001','10000001'],
]
# Bonus tile art (2-bit ANTIC 4 pixels), money bag followed by ten treasures.
LOOT=[
['00022000','02222200','02022000','02222200','00022200','00020200','02222200','00022000'], # dollar sign
['00000000','00222200','00222200','00222200','00333300','02222220','22222222','00000000'], # hat
['00000000','02022020','02222220','02323220','02222220','02222220','03333330','00000000'], # crown
['00000000','00022000','00200200','02222220','02233220','02222220','02222220','00000000'], # case
['00000000','02222220','22000022','00222200','02333220','02222220','22222222','00000000'], # phone
['00022000','00233200','02300320','02320320','02322320','02300320','00233200','00022000'], # clock
['00000000','00022000','02222220','02333320','02322320','02333320','02222220','00000000'], # camera
['00000000','00000000','22200222','23322332','23322332','02200220','00000000','00000000'], # glasses
['00022000','00222200','02222220','23333332','00022000','00022000','00222200','00000000'], # lamp
['00222000','02332000','02332000','00222222','00000222','00000202','00000000','00000000'], # key
['00000000','02200220','22222222','22222222','02222220','00222200','00022000','00000000'], # heart
]
def bytesline(data):return '    .byte '+','.join('$%02X'%v for v in data)+'\n'
def gen():
 s='\n; Generated data (see build.py)\nmaze_data:\n'
 for r in MAZE:s+=bytesline([{' ':0,'#':1,'.':2,'H':3,'V':4,'E':9,'A':22}[c] for c in r])
 s+='maze_end:\n'; s+='initial_coins = '+str(sum(r.count('.') for r in MAZE))+'\n'
 for name,base,stride in [('maprow',0x6000,W),('screenrow',0x4800+80,40)]:
  for part in ['lo','hi']:
   s+=name+'_'+part+':\n'+bytesline([(base+i*stride)>>(8 if part=='hi' else 0)&255 for i in range(H if name=='maprow' else 21)])
 s+='tileleft:\n'+bytesline([(96 if i==3 else 96+i*2)+(128 if i in [5,6,7,8] else 0) for i in range(len(TILES))]+[64+i*2+128 for i in range(len(LOOT))]+[96,118])
 s+='tileright:\n'+bytesline([(97 if i==3 else 97+i*2)+(128 if i in [5,6,7,8] else 0) for i in range(len(TILES))]+[65+i*2+128 for i in range(len(LOOT))]+[97,119])
 s+='glyphs:\n'
 for tile in TILES:
  for half in range(2):s+=bytesline([int(''.join(format(int(c),'02b') for c in r[half*4:half*4+4]),2) for r in tile])
 for half in range(2):s+=bytesline([int(''.join(format(int(c),'02b') for c in r[half*4:half*4+4]),2) for r in ['00000000']*2+['33333333']*2+['00000000']*4])
 s+='glyphs_end:\nlootglyphs:\n'
 for tile in LOOT:
  for half in range(2):s+=bytesline([int(''.join(format(int(c),'02b') for c in r[half*4:half*4+4]),2) for r in tile])
 s+='lootglyphs_end:\n'
 # Score digit glyphs in four unused old thief character slots + six spare slots.
 digits=['111101101101111','010110010010111','111001111100111','111001111001111','101101111001001','111100111001111','111100111101111','111001010010010','111101111101111','111101111001111']
 s+='scoreglyphs:\n'
 for d in digits:
  s+=bytesline([0]+[int(''.join('11' if bit=='1' else '00' for bit in d[y:y+3])+'00',2) for y in range(0,15,3)]+[0,0])
 s+='scorecodes:\n'+bytesline([110,111,112,113,122,123,124,125,126,127])
 assert not set(range(5,16)) & {c for c,_ in glyphs}
 s+='bluehudglyphs:\n'
 for d in digits:
  s+=bytesline([0]+[int(''.join('01' if bit=='1' else '00' for bit in d[y:y+3])+'00',2) for y in range(0,15,3)]+[0,0])
 s+=bytesline([0,0x54,0x44,0x54,0x40,0x40,0,0])

 # Independent static graphics, not indexed by navigation coordinates.
 s+='wallglyphs:\n'
 for code,pattern in glyphs:s+=bytesline([code,*pattern])
 for code,pattern in [(98,[86]*4+[3,0,3,0]),(99,[3,0]*4),(102,[3,0,3,0]+[86]*4)]:
  assert code not in {c for c,_ in glyphs};s+=bytesline([code,*pattern])
 s+='wallglyphs_end:\n'
 s+='wallcount = '+str(len(glyphs)+3)+'\n'
 for name,i in [('vgx',0),('vgy',1),('vgopen0',3),('vgopen1',4),('vgopen2',5),('vgclosed0',6),('vgclosed1',7),('vgclosed2',8),('vgcoinclosed',9)]:
  s+=name+':\n'+bytesline([v[i] for v in vgdata])
 s+='vgaddrlo:\n'+bytesline([v[2]&255 for v in vgdata])
 s+='vgaddrhi:\n'+bytesline([v[2]>>8 for v in vgdata])
 s+='vgcount = '+str(len(vgdata))+'\n'
 s+='autogatex:\n'+bytesline([x for (x,y),k in GATES.items() if k in 'HV'])
 s+='autogatey:\n'+bytesline([y for (x,y),k in GATES.items() if k in 'HV'])
 s+='autogatetype:\n'+bytesline([3 if k=='H' else 4 for k in GATES.values() if k in 'HV'])
 s+='maze_art:\n'
 for i in range(0,len(screen),40):s+=bytesline(screen[i:i+40])
 # 8x8 hardware masks. Blank face/arm details use the black corridor.
 # Direction order: idle, up, down, left, right. Two gait frames each.
 def masks(rows):
  assert len(rows)==8 and all(len(r)==8 and set(r)<=set('.#') for r in rows)
  return [int(r.replace('.','0').replace('#','1'),2) for r in rows]
 def flip(rows):return [r[::-1] for r in rows]
 # The hat moves one scanline independently of the body on the gait cycle.
 # P0 has a per-scanline colour sequence; no extra player is used.
 front=[['.######.','..####..','.######.','..#..#..','.######.','..####..','..#..#..','.##..##.'],
        ['........','.######.','..####..','..#..#..','.######.','..####..','...##...','..#..#..']]
 back=[r[:3]+['..####..']+r[4:] for r in front]
 left=[r[:3]+['..#.##..']+r[4:6]+legs for r,legs in zip(front,[['..#.#...','.#...#..'],['...##...','..#.#...']])]
 poses=front+back+front+left+[flip(r) for r in left]+[
 ['........','..####..','.######.','..#..#..','.######.','..####..','...##...','..#..#..'],
 ['........','........','........','..####..','.######.','..####..','..####..','........'],
 ['........','........','........','........','........','.######.','..####..','.######.']]
 s+='thiefbody:\n'+''.join(bytesline(masks(r)) for r in poses)
 purple,yellow,red=0x6c,0x1e,0x36
 colors=[[purple,purple,purple if i&1 else yellow,yellow,red,yellow,red,purple] for i in range(10)]
 colors += [[purple,purple,yellow,yellow,red,yellow,red,purple],[purple]*8,[purple]*8]
 s+='thiefcolors:\n'+''.join(bytesline(r) for r in colors)
 s+='spawnx:\n'+bytesline([x for x,y in COP_STARTS])
 s+='spawny:\n'+bytesline([y for x,y in COP_STARTS])
 s+='opposite:\n'+bytesline([0,2,1,4,3])
 # Police caps, faces, shoulders and alternating feet. Same masks on all 4 cops.
 pf=[['..####..','.######.','..#..#..','..####..','.######.','.#.##.#.','..#..#..','.##..##.'],
     ['..####..','.######.','..#..#..','..####..','.######.','..####..','...##...','..#..#..']]
 pb=[['..####..','.######.','..####..','..####..','.######.','.#.##.#.','..#..#..','.##..##.'],
     ['..####..','.######.','..####..','..####..','.######.','..####..','...##...','..#..#..']]
 pl=[['..####..','.#####..','..#.#...','..###...','.#####..','..####..','..#.#...','.##.##..'],
     ['..####..','.#####..','..#.#...','..###...','..####..','..###...','...##...','..#.#...']]
 stun=[['........','..####..','.######.','.#.##.#.','.######.','..####..','.#....#.','........'],
       ['..#..#..','..####..','.######.','..#..#..','.######.','..####..','..#..#..','........']]
 # Gaze changes cap/face only. Preserve the two gait/leg masks for each direction.
 cops=[]
 for gaitpair in [pf,pb,pf,pl,[flip(r) for r in pl]]:
  for gaze in [0,1]:
   head=['..####..','.######.','..#.##..','..###...']
   if gaze:head=flip(head)
   for r in gaitpair:cops.append(head+r[4:])
 s+='copbody:\n'+''.join(bytesline(masks(r)) for r in cops+stun)
 def sc(t):return [ord(c)-32 for c in t]
 for name,line in [('hud1','                                        '),('hud2','SCORE 00000       COINS 000    VAULT 1'),('helptext','                                      5 '),('wintext','VAULT OPEN!  EXIT AT TOP OR BOTTOM     '),('capturetext','CAUGHT!  RESETTING POSITIONS'),('gameovertext','GAME OVER!  PRESS START'),('traptext','POLICE TRAPPED! BONUS 0000'),('loottext','             COLLECTED 0000 POINTS')]:
  # Status row uses the mixed ROM/custom charset: punctuation slots 2-15
  # and 26-32 are maze art. Restrict status text to intact glyphs.
  assert all(c in ' ABCDEFGHIJKLMNOPQRSTUVWXY0123456789!' for c in line), (name,line)
  assert len(line)<=40 and (name=='helptext' or not line[38:].strip()), (name,line)
  s+=name+':\n'+bytesline(sc(line.ljust(40)[:40]))
 # Compute the four original-style corner regions on the finer grid.
 nodes={(x,y) for y,r in enumerate(MAZE) for x,c in enumerate(r) if c not in '#E'}
 corners={(4,4),(32,4),(4,36),(32,36)}
 pairs=[]; cells=[]
 for a,b,corner in [((10,4),(4,8),(4,4)),((30,4),(32,8),(32,4)),((10,36),(4,32),(4,36)),((30,36),(32,32),(32,36))]:
  rem=nodes-{a,b}; todo=[corner]; seen={corner}; boundary=set()
  for x,y in todo:
   for xx,yy in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
    if yy in TUNNELS:xx%=W
    n=(xx,yy)
    if n in (a,b):boundary.add(n)
    if n in rem and n not in seen:seen.add(n);todo.append(n)
  assert len(seen)<len(nodes)//2 and boundary=={a,b},(a,b,len(seen),boundary)
  pairs.append((*a,*b,len(cells),len(seen)));cells+=sorted(seen)
 assert len(cells)<256
 s+='trap_pairs = '+str(len(pairs))+'\n'
 for i,name in enumerate(['trapax','trapay','trapbx','trapby','trapoffset','traplength']):s+=name+':\n'+bytesline([p[i] for p in pairs])
 for i,name in enumerate(['trapcellx','trapcelly']):s+=name+':\n'+bytesline([p[i] for p in cells])
 for name,vals in [('trapunits',[0,1,3,1,2]),('trapcolumn',[0,2,2,1,1]),('trapthousands',[16,16,16,17,18]),('traphundreds',[16,17,19,16,16])]:s+=name+':\n'+bytesline(vals)
 # Original thresholds scaled to the current 175-coin maze.
 for name,vals in [('lootthreshold',[92-n for n in [20,30,45,50,65,80,85]]),('loottypes',[1,2,1,2,1,2,1])]:s+=name+':\n'+bytesline(vals)
 values=[500,1000,2000,4000,200,300,500,100,800,1000,2000,400,3000,5000]
 names=['MONEY BAG']*4+['HAT','CROWN','BRIEFCASE','PHONE','CLOCK','CAMERA','EYEGLASSES','LAMP','KEY','HEART']
 for name,vals in [('lootunits',[v//1000 if v>=1000 else v//100 for v in values]),('lootcolumn',[1 if v>=1000 else 2 for v in values]),('lootthousands',[16+v//1000 for v in values]),('loothundreds',[16+v//100%10 for v in values])]:s+=name+':\n'+bytesline(vals)
 for i,n in enumerate(names):s+=f'lootname{i}:\n'+bytesline(sc(n.ljust(12)))
 for part in ['lo','hi']:s+=f'lootname{part}:\n    .byte '+','.join(('<' if part=='lo' else '>')+f'lootname{i}' for i in range(len(names)))+'\n'
 s+='title_records:\n'
 for row,col,line in [(2,11,'ATARI 8-BIT EDITION'),(5,9,'======================'),(6,3,"LOCK 'N' CHASE"),(8,9,'======================'),(10,11,'ESCAPE THE VAULT!'),(12,4,'SPEED:'),(12,23,'SELECT: CHANGE'),(14,8,'HIGH SCORE'),(15,8,'1 PLAYER  OPTION: CHANGE'),(17,7,'PRESS START OR FIRE TO PLAY'),(19,9,'JOYSTICK: MOVE  FIRE: LOCK'),(21,8,'OPTION: RETURN TO TITLE'),(23,13,'VERSION 0.17 ')]:
  text=[ord(c)-32 for c in line]
  if row==6:text=[c|192 for c in text]
  addr=0x4800+40*row+col
  s+=bytesline([addr&255,addr>>8,len(text),*text])
 s+=bytesline([0,0])
 a=s.index('maze_data:\n');b=s.index('maze_end:\n');maze=s[a:b]+'maze_end:\n';s=s[:a]+s[b+len('maze_end:\n'):]
 a=s.index('maze_art:\n');b=s.index('thiefbody:\n');art=s[a:b];s=s[:a]+s[b:]
 a=s.index('title_records:\n'); title=s[a:]; s=s[:a]
 return s+'\nprogram_end:\n    org $9000\n'+maze+art+title+'static_end:\n'
# tiny two-pass assembler: documented subset of NMOS 6502; syntax MADS-compatible.
OPS={
'lda':{'imm':0xa9,'zp':0xa5,'abs':0xad,'absx':0xbd,'absy':0xb9,'indy':0xb1},'ldx':{'imm':0xa2,'zp':0xa6,'abs':0xae,'absy':0xbe},'ldy':{'imm':0xa0,'zp':0xa4,'abs':0xac,'absx':0xbc},
'sta':{'zp':0x85,'abs':0x8d,'absx':0x9d,'absy':0x99,'indy':0x91},'stx':{'zp':0x86,'abs':0x8e},'sty':{'zp':0x84,'abs':0x8c},
'adc':{'absx':0x7d,'imm':0x69,'zp':0x65,'abs':0x6d},'sbc':{'absx':0xfd,'imm':0xe9,'zp':0xe5,'abs':0xed},'and':{'absx':0x3d,'imm':0x29,'zp':0x25,'abs':0x2d},'ora':{'absx':0x1d,'imm':0x09,'zp':0x05,'abs':0x0d},'eor':{'imm':0x49,'zp':0x45,'abs':0x4d},'cmp':{'absy':0xd9,'imm':0xc9,'zp':0xc5,'abs':0xcd,'absx':0xdd},'cpx':{'imm':0xe0,'zp':0xe4,'abs':0xec},'cpy':{'imm':0xc0,'zp':0xc4,'abs':0xcc},'inc':{'zp':0xe6,'abs':0xee,'absx':0xfe},'dec':{'zp':0xc6,'abs':0xce,'absx':0xde},'asl':{'acc':0x0a},'lsr':{'acc':0x4a},
'jmp':{'abs':0x4c},'jsr':{'abs':0x20},'rts':{'imp':0x60},'rti':{'imp':0x40},'clc':{'imp':0x18},'sec':{'imp':0x38},'cld':{'imp':0xd8},'tax':{'imp':0xaa},'tay':{'imp':0xa8},'txa':{'imp':0x8a},'tya':{'imp':0x98},'inx':{'imp':0xe8},'iny':{'imp':0xc8},'dex':{'imp':0xca},'dey':{'imp':0x88},'pha':{'imp':0x48},'pla':{'imp':0x68},'nop':{'imp':0xea},
'beq':{'rel':0xf0},'bne':{'rel':0xd0},'bcc':{'rel':0x90},'bcs':{'rel':0xb0},'bpl':{'rel':0x10},'bmi':{'rel':0x30}}
def assemble(source):
 sym={}; lines=[l.split(';')[0].strip().lower() for l in source.splitlines()]; modes={}; out=bytearray(); origin=0x2000
 def val(expr,passno):
  expr=expr.strip(); part=expr[:1] if expr[:1] in '<>' else ''
  if part:expr=expr[1:]
  expr=re.sub(r'\$([0-9a-f]+)',r'0x\1',expr)
  expr=re.sub(r'(?<![\w])([a-z_][a-z_0-9]*)(?![\w])',lambda m:str(sym.get(m[1],0)) if passno==1 else str(sym[m[1]]),expr)
  v=eval(expr,{'__builtins__':{}},{})
  return (v&255 if part=='<' else v>>8&255 if part=='>' else v)
 for p in [1,2]:
  pc=origin
  def emit(bs):
   nonlocal pc
   if p==2:out.extend(bs)
   pc+=len(bs)
  for n,l in enumerate(lines):
   if not l:continue
   try:
    if l.startswith('org '):
     dest=val(l[4:],p);assert dest>=pc
     if dest>pc:emit(bytes(dest-pc))
     continue
    if l.startswith('run '):continue
    if '=' in l:
     a,b=l.split('=',1);sym[a.strip()]=val(b,p);continue
    if l.endswith(':'):
     if p==1:sym[l[:-1]]=pc
     else:assert sym[l[:-1]]==pc
     continue
    if l.startswith('.byte '):emit([val(v,p)&255 for v in l[6:].split(',')]);continue
    if l.startswith('.word '):emit(b''.join(struct.pack('<H',val(v,p)&65535) for v in l[6:].split(',')));continue
    a,*b=l.split(None,1); arg=b[0] if b else ''; spec=OPS[a]
    if not arg:mode='imp';expr='0'
    elif arg=='a':mode='acc';expr='0'
    elif 'rel' in spec:mode='rel';expr=arg
    elif arg.startswith('#'):mode='imm';expr=arg[1:]
    elif arg.startswith('(') and arg.endswith('),y'):mode='indy';expr=arg[1:-3]
    elif arg.endswith(',x'):mode='absx';expr=arg[:-2]
    elif arg.endswith(',y'):mode='absy';expr=arg[:-2]
    else:
     expr=arg;mode='zp' if 'zp' in spec and val(expr,p)<256 and (expr.startswith('$') or expr in sym) else 'abs'
    if p==1:modes[n]=mode
    else:mode=modes[n]
    code=spec[mode];v=val(expr,p)
    if mode=='rel':
     v=v-pc-2
     if p==2 and not -128<=v<=127:raise ValueError('branch out of range '+str(v))
    emit([code] if mode in ['imp','acc'] else [code,v&255] if mode in ['zp','imm','rel','indy'] else [code,v&255,v>>8&255])
   except Exception as e:raise RuntimeError(f'pass {p} line {n+1}: {l}: {e}') from e
 return bytes(out),sym
def align_display_lists(src):
 # ANTIC increments only the low 10 bits of the display-list pointer.
 # Place each entire list, including its JVB operands, within a 1 KB page.
 for label,end_label in [('displaylist','audio_reset'),('title_list','varied_player')]:
  _,syms=assemble(src)
  start,end=syms[label],syms[end_label]
  assert 0 < end-start < 1024
  if start//1024 != (end-1)//1024:
   pad=1024-(start%1024)
   src=src.replace('\n'+label+':\n','\n; ANTIC page alignment padding\n'+bytesline([0]*pad)+label+':\n',1)
 code,syms=assemble(src)
 for label,end_label in [('displaylist','audio_reset'),('title_list','varied_player')]:
  assert syms[label]//1024 == (syms[end_label]-1)//1024, label
 return src,code,syms
def make_xex(code,syms):
 assert syms['program_end']<=0x4800 and syms['static_end']<=0xa000
 def seg(a,b):return struct.pack('<HH',a,b-1)+code[a-0x2000:b-0x2000]
 return b'\xff\xff'+seg(0x2000,syms['program_end'])+seg(0x9000,syms['static_end'])+struct.pack('<HHH',0x2e0,0x2e1,syms['start'])
if __name__=='__main__':
 src=(ROOT/'engine.asm').read_text()+gen()+'\n    run start\n'
 src,code,syms=align_display_lists(src)
 (ROOT/'locknchase.asm').write_text(src)
 xex=make_xex(code,syms)
 (ROOT/'locknchase_v17.xex').write_bytes(xex)
 print(f'{len(xex)} bytes; start ${syms["start"]:04X}, end ${0x2000+len(code)-1:04X}')
