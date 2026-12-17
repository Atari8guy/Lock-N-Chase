"""Hand traced corridor network from the Intellivision reference; coordinates are
coarse display cells, converted to a four-clock/four-scanline navigation grid.
Artwork uses an independent color-clock raster and character dictionary."""
from itertools import combinations
W,H=37,41
START=(28,38); CENTER=(18,20); TREASURE=(18,28); EXITS=((12,2),(28,38)); TUNNELS=(20,28)
SPAWNS=((4,4),(32,4),(12,12),(28,12))
AUTO=((16,16),(8,24),(16,24),(20,24))
# horizontal runs and vertical connecting passages, all inclusive
horiz=[(2,2,16),(6,2,16),(10,0,4),(10,8,10),(10,14,18),(14,0,18),(18,2,16)]
# isolated center-row x6 and x12 are continuous vertical corridors
vert=[]
for y,xs in [(2,[2,6,10,12,14,16]),(6,[2,6,8,10,12,14]),(10,[2,4,6,8,10,12,14,16]),(14,[2,6,8,10,12,14,16])]:
 for x in xs:vert.append((x,y,y+4))
# rightmost top corridor joins the side passage via the rightward branch
# exit spurs, terminating at the actual gate
vert += [(6,0,2),(14,18,20)]
# In the original upper side tunnel connects through x2/x4 and x14/x16.
# The right side is connected through x14 and bottom side via x16.
grid=[['#']*W for _ in range(H)]
for y,x0,x1 in horiz:
 for x in range(2*x0,2*x1+1):grid[2*y][x]=' '
for x,y0,y1 in vert:
 for y in range(2*y0,2*y1+1):grid[y][2*x]=' '
# Doors placed between coin positions, on straight corridor sections.
# Gate centres traced against the reference screenshot, mapped onto the
# existing navigation geometry. Exclude the two bonus item locations.
V_ROWS={4:(10,22,30),12:(6,14,18,22,26,30),20:(6,30),28:(6,10,14,22,26,30),36:(10,18,26,30)}
H_ROWS={8:(4,12,20,24,28,32),16:(4,12,16,20,24,28),24:(4,8,12,16,20,24,28,32),32:(4,12,16,20,24,28,32)}
GATES={(x,y):'V' for y,xs in V_ROWS.items() for x in xs}
GATES.update({(x,y):'H' for y,xs in H_ROWS.items() for x in xs})
for x,y in AUTO: GATES[x,y]='H'
for x,y in EXITS: GATES[x,y]='E'
for (x,y),c in GATES.items():
 assert grid[y][x]==' ',(x,y,c)
 grid[y][x]=c
# Regular coin positions: every 16 physical pixels horizontally, every 16
# scanlines vertically. Use additional intermediate vertical positions only
# where the original door marker replaces a regular dot. Keep center empty.
coins=[]
for y in range(4,37,4):
 for x in range(4,33,2):
  if grid[y][x]==' ' and (x,y) not in [(18,36),CENTER,*SPAWNS]: coins.append((x,y))
# Center coin is deliberately retained under the bonus, matching old engine.
coins.append(CENTER)
# Prefer regular positions; supplement vertical passages at 8-scanline intervals.
print('regular coins',len(coins)) if __name__=='__main__' else None
extra=[(x,y) for y in range(6,36,4) for x in range(4,33,2) if grid[y][x]==' ' and (x,y) not in coins and (x,y) not in [(18,36),*SPAWNS]]
# spread extras across the board, not only one side
if len(coins)<92:
 n=92-len(coins)
 assert n<=len(extra)
 coins += [extra[(i*len(extra))//n] for i in range(n)]
if len(coins)>92:
 # remove the least regular dots on spawn-adjacent corridors first
 candidates=[p for p in coins if p!=CENTER]
 n=len(coins)-92
 for p in sorted(candidates,key=lambda p:min(abs(p[0]-s[0])+abs(p[1]-s[1]) for s in SPAWNS))[:n]:coins.remove(p)
assert len(set(coins))==92
for x,y in coins:grid[y][x]='.'
MAZE=[''.join(r) for r in grid]
# Distinct static raster: 160 color clocks by 168 scanlines. 0 black,
# 1 blue, 2 highlight. Render walls as continuous rectangles, not map cells.
art=[[0]*160 for _ in range(168)]
for y in range(168):
 for x in range(152):
  if 8<=x<144 or 56<=y<128:art[y][x]=1
# Carve horizontal and vertical corridors. Actor anchors are top-left;
# center offset is 4 color clocks / 4 scanlines. A 16-line horizontal
# corridor has plenty of clearance for an eight-line sprite.
def rect(x0,y0,x1,y1,c):
 for yy in range(max(0,y0),min(168,y1)):
  for xx in range(max(0,x0),min(160,x1)):art[yy][xx]=c
for y,a,b in horiz:rect(a*8,y*8-4,b*8+8,y*8+12,0)
for x,a,b in vert:rect(x*8,a*8,x*8+8,b*8+8,0)
# Thin inset lines trace wall shapes. Join the outer corners precisely,
# terminate at the vault exits, and link the interior vertical pillars.
# No black corridor pixel is ever altered.
def hline(y,x0,x1):
 for x in range(x0,x1+1):
  if art[y][x]==1:art[y][x]=2
def vline(x,y0,y1):
 for y in range(y0,y1+1):
  if art[y][x]==1:art[y][x]=2
hline(4,11,140); hline(163,11,140)
vline(11,4,163); vline(140,4,163)
# Full horizontal wall centre lines, interrupted only by the corridors.
for y in (34,66,98,130):
 hline(y,0,151)
# Connect the long pillars, avoiding false door marks on unpaired edges.
for x in (43,59,91,107):vline(x,66,98)
vertical_gates=sorted(p for p,c in GATES.items() if c=='V')
# One colour clock inside the logical gate tile: x*4+3, not x*4-3.
# Trace each mark back to the next horizontal wall line.
for x,y in vertical_gates:
 xx=x*4+3; yy=y*4
 for edge,step in ((yy-5,-1),(yy+12,1)):
  assert art[edge][xx]!=0,(x,y,edge)
  for k in range(17):
   j=edge+step*k
   if not 4<=j<=163 or art[j][xx]==0:break
   if art[j][xx]==2:break
   art[j][xx]=2
# H/A gates use the same two physical scanlines as their wall markings.
for (x,y),c in GATES.items():
 if c not in ('H','A'):continue
 yy=y*4+2
 for edge,step in ((x*4-1,-1),(x*4+8,1)):
  assert art[yy][edge]!=0,(x,y,edge)
  for k in range(8):
   xx=edge+k*step
   if not 0<=xx<152 or art[yy][xx]==0:break
   art[yy][xx]=2
# At the far tunnel ends the inactive doorway uses a full blue tile overlay.
# Character codes not used by HUD, scores, or dynamic art. Static art is
# independently dictionary compressed to ANTIC 4 tiles.
# Dictionary uses only safe non-HUD slots; tunnel cap glyphs are fixed.
FREE=[86,87,88,89,92,94,95,120,121,60,61,62,63]+list(range(27,33))+list(range(2,16))+[98,99,102,103,104,105,109,7,8,9,10,11,12,13,14,15]
FREE=list(dict.fromkeys(FREE))
from layout_old import glyphs as oldglyphs
fixed={c:b for c,b in oldglyphs if c in (90,91,93)}
patterns={bytes(8):0,**{p:c for c,p in fixed.items()}};glyphs=list(fixed.items());screen=[]
def intern(b):
 if b not in patterns:
  assert len(glyphs)-len(fixed)<len(FREE),(len(glyphs),b)
  code=FREE[len(glyphs)-len(fixed)];patterns[b]=code;glyphs.append((code,b))
 return patterns[b]
def encode(pix):return bytes(sum(v<<(6-2*k) for k,v in enumerate(line)) for line in pix)
for y in range(21):
 for x in range(40):screen.append(intern(encode([art[y*8+j][x*4:x*4+4] for j in range(8)])))
vgdata=[]
for x,y in vertical_gates:
 col=x; row=y//2; xx=x*4+3; yy=y*4
 opened=[];closed=[]
 for r in (row-1,row,row+1):
  opened.append(screen[r*40+col]);pix=[art[r*8+j][col*4:col*4+4] for j in range(8)]
  for j in range(8):
   if yy-4<=r*8+j<yy+12:
    assert pix[j][xx%4]==0,(x,y,r,j)
    pix[j][xx%4]=3
  closed.append(intern(encode(pix))|128)
  # Overlay uses its own gate cell, not the adjacent coin cell.
  assert (x,r*2) not in coins,(x,y,r)
 vgdata.append((x,y,0x4850+(row-1)*40+col,*opened,*closed,closed[1]))
if __name__=='__main__':
 print('patterns',len(glyphs),'coins',len(coins),'nodes',sum(c!='#' for r in MAZE for c in r))
 for r in MAZE:print(r)
