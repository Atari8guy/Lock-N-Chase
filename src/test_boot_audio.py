"""Instruction-level dirty-loader test: actual XEX, inherited serial settings.
No analog POKEY model; confirms initialization and channel-4 writes only.
"""
exec(open('test_compatibility.py').read().split("for variant in ('','_dev'):")[0])
for variant in ('','_dev'):
 code,S=assemble((ROOT/('locknchase'+variant+'.asm')).read_text())
 for pal in (True,False):
  for inherited in (0x03,0x13,0x23,0x33,0x73,0xff):
   q=CPU();load_xex(q,ROOT/('locknchase_v1_01'+variant+'.xex'))
   q.m[0xd014]=0 if pal else 14;q.m[0xd01f]=7;q.m[0xd010]=q.m[0xd011]=1;q.m[0x278]=q.m[0x279]=15
   q.m[0xd208]=0x78;q.m[0xd20f]=q.m[0x232]=inherited
   q.pc=q.m[0x2e0]+256*q.m[0x2e1];transitions=[]
   for _ in range(100000):
    if q.pc==S['main']:break
    if q.m[q.pc:q.pc+3]==bytes([0x8d,0x0f,0xd2]):transitions.append(q.a)
    q.step()
   else:raise AssertionError('boot')
   assert transitions==[0,3],transitions
   assert q.m[0xd20f]==q.m[0x232]==3 and q.m[0xd208]==0
   q.m[0xd01f]=6;frame(q);check_real(q);q.m[0xd01f]=7
   for _ in range(40):frame(q)
   assert q.get('audio_id')==0 and q.m[0xd207] in (0xa2,0xa3)
   assert q.m[0xd206] in (53,60,90)
   q.set('lootkind',1);q.call('audio_request',4);assert q.m[0xd207]==0 and q.m[0xd203]!=0
   q.set('lootkind',0)
   for _ in range(10):q.call('audio_tick')
   assert q.get('audio_id')==0 and q.m[0xd207] in (0xa2,0xa3)
   assert q.m[0xd20f]==q.m[0x232]==3
  print('PASS',variant or 'standard','PAL' if pal else 'NTSC','six dirty-loader configurations, music, money and recovery')
