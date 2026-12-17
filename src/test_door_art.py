"""Test each gate against actual screen/character RAM."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
def pixels(q):
 result=[]
 for y in range(168):
  row=[]
  for x in range(160):
   ch=q.m[0x4850+(y//8)*40+x//4];v=(q.m[0x7000+(ch&127)*8+y%8]>>(6-2*(x%4)))&3
   row.append(4 if v==3 and ch&128 else v)
  result.append(row)
 return result
def setgate(q,p,v):
 q.set('cx',p[0]);q.set('cy',p[1]);q.call('putmap',v);q.call('drawmap')
for p,c in GATES.items():
 if c not in 'HVA':continue
 x,y=p;q=boot();old=pixels(q)
 if c=='V':
  changed={(x*4+3,j) for j in range(y*4-4,y*4+12)};closed,opened=6,4
  assert old[y*4-5][x*4+3]==old[y*4+12][x*4+3]==2,p
 else:
  changed={(i,j) for j in (y*4+2,y*4+3) for i in range(x*4,x*4+8)};closed,opened=(23,22) if c=='A' else (5,3)
  assert old[y*4+2][x*4-1]==old[y*4+2][x*4+8]==2,p
 setgate(q,p,closed);new=pixels(q)
 assert {(i,j) for j in range(168) for i in range(160) if old[j][i]!=new[j][i]}==changed,p
 assert all(new[j][i]==(3 if c=='A' else 4) for i,j in changed),p
 setgate(q,p,opened);assert pixels(q)==old,p
for y in range(4,37,4):
 for x in range(4,33,2):
  if MAZE[y][x]=='#':continue
  if art[y*4-5][x*4+3]==art[y*4+12][x*4+3]==2 and MAZE[y][x-1]!='#' and MAZE[y][x+1]!='#':assert GATES.get((x,y))=='V',(x,y)
  if art[y*4+2][x*4-1]==art[y*4+2][x*4+8]==2 and MAZE[y-1][x]!='#' and MAZE[y+1][x]!='#':assert GATES.get((x,y)) in ('H','A'),(x,y)
print('PASS: 48 manual gates, actual pixel changes and matching wall marks.')
