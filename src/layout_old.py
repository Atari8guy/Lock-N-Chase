"""Hand traced corridor network from the Intellivision reference; coordinates are
coarse display cells, converted to a four-clock/four-scanline navigation grid.
Artwork uses an independent color-clock raster and character dictionary."""
from itertools import combinations
W,H=37,41
START=(18,36); CENTER=(18,20); EXITS=((12,2),(28,38)); TUNNELS=(20,28)
SPAWNS=((4,4),(32,4),(12,12),(28,12))
AUTO=((16,24),(20,24))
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
GATES={(8,4):'V',(4,8):'H',(28,4):'V',(32,8):'H',
       (8,36):'V',(4,32):'H',(28,36):'V',(32,32):'H',
       (16,12):'V',(24,12):'V',(16,28):'V',(24,28):'V',
       (12,16):'H',(24,16):'H',(8,24):'H',(28,24):'H'}
for x,y in AUTO: GATES[x,y]='A'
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
  if grid[y][x]==' ' and (x,y) not in [START,CENTER,*SPAWNS]: coins.append((x,y))
# Center coin is deliberately retained under the bonus, matching old engine.
coins.append(CENTER)
# Prefer regular positions; supplement vertical passages at 8-scanline intervals.
print('regular coins',len(coins)) if __name__=='__main__' else None
extra=[(x,y) for y in range(6,36,4) for x in range(4,33,2) if grid[y][x]==' ' and (x,y) not in coins and (x,y) not in [START,*SPAWNS]]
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
# Continuous highlights on the outer ring and along the horizontal blocks.
# Only mark blue pixels, so highlights never obstruct/alter navigation.
for y in range(168):
 for x in range(152):
  if art[y][x]!=1:continue
  if (x in (11,140) and 4<=y<164) or y in (4,163):art[y][x]=2
  elif y in (37,69,101,133) and 16<=x<136:art[y][x]=2
# At the far tunnel ends the inactive doorway uses a full blue tile overlay.
# Character codes not used by HUD, scores, or dynamic art. Static art is
# independently dictionary compressed to ANTIC 4 tiles.
FREE=[86,87,88,89,90,91,92,93,94,95,120,121,60,61,62,63]+list(range(27,33))+list(range(2,14))
patterns={bytes(8):0}; glyphs=[]; screen=[]
for y in range(21):
 for x in range(40):
  b=bytes(sum(art[y*8+yy][x*4+xx]<<(6-2*xx) for xx in range(4)) for yy in range(8))
  if b not in patterns:
   assert len(glyphs)<len(FREE),(len(glyphs),b)
   code=FREE[len(glyphs)];patterns[b]=code;glyphs.append((code,b))
  screen.append(patterns[b])
if __name__=='__main__':
 print('patterns',len(glyphs),'coins',len(coins),'nodes',sum(c!='#' for r in MAZE for c in r))
 for r in MAZE:print(r)
