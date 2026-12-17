"""Verify split bonus positions and the new bottom entrance spawn."""
exec(open('test.py').read().split('q=boot();assert q.pos()')[0])
q=boot();assert q.pos()==START==(28,38) and q.map(*START)==9
for direction in (2,3,4):
 q.move(direction);assert q.pos()==START and q.get('phase')==0
q.move(1);assert q.pos()==(28,37)
q.move(1);assert q.pos()==(28,36)
q.move(2);assert q.pos()==(28,36) # no return through a closed gate
q.call('resetactors');assert q.pos()==START
q.set('remaining',0);q.call('openexits');q.call('resetactors');q.move(1);q.move(1);assert q.get('vault')==1
q.move(2);q.move(2);assert q.get('vault')==2 and q.pos()==START
print('PASS: bottom-gate spawn on new game, respawn and next vault; inward entry, closed gate blocks re-entry and open gate permits exit.')
def screenaddr(p):return 0x4850+(p[1]//2)*40+p[0]
def tile(q,p):a=screenaddr(p);return bytes(q.m[a:a+2])
def glyph(q,n):return bytes([arr(q,'tileleft',n),arr(q,'tileright',n)])
assert TREASURE==(18,28) and CENTER==(18,20)
assert all(c!='#' for c in MAZE[28]) and all('#' in MAZE[y] for y in range(21,28))
q=boot();q.set('lootindex',7);original={p:tile(q,p) for p in (CENTER,TREASURE)}
assert all(q.map(*p)==2 for p in original)
for kind,correct,wrong,artid,points in [(1,CENTER,TREASURE,11,500),(2,TREASURE,CENTER,12,200)]:
 q=boot();q.set('lootindex',7);q.set('lootkind',kind);q.set('loottime',80);q.call('lootpaint')
 assert tile(q,correct)==glyph(q,artid) and tile(q,wrong)==original[wrong]
 place(q,wrong);q.call('lootupdate');assert score(q)==0 and q.get('lootkind')==kind
 place(q,correct);q.call('lootupdate');assert score(q)==points and q.get('lootkind')==0
 assert all(tile(q,p)==original[p] for p in original)
 # Real movement onto the bonus collects the underlying coin as well.
 q=boot();q.set('lootindex',7);q.set('lootkind',kind);q.set('loottime',80);q.call('lootpaint')
 for d in route(q,correct):q.move(d)
 before=score(q);assert q.map(*correct)==0 and tile(q,correct)==glyph(q,artid)
 q.call('lootupdate');assert score(q)==before+points and tile(q,correct)==glyph(q,0)
# Replace an active money bonus with a treasure and then expire it.
q=boot();q.set('lootindex',0);q.set('remaining',arr(q,'lootthreshold',0));q.call('lootupdate')
assert tile(q,CENTER)==glyph(q,11)
q.set('remaining',arr(q,'lootthreshold',1));q.call('lootupdate')
assert tile(q,CENTER)==original[CENTER] and tile(q,TREASURE)==glyph(q,12)
q.set('lootindex',7);q.set('loottime',1);q.set('lootclock',4);q.call('lootupdate')
assert q.get('lootkind')==0 and all(tile(q,p)==original[p] for p in original)
print('PASS: distinct money and treasure locations, no pickup at wrong location, coin preservation, replacement and expiration.')
