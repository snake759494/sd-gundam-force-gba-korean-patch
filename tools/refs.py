import struct,sys
from capstone import *
d=open('jp.gba','rb').read()
a=struct.unpack('<%dI'%(len(d)//4),d)
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
r={}
for i,v in enumerate(a):
    if 0x8000000+lo<=v<0x8000000+hi: r.setdefault(v-0x8000000,[]).append(i*4)
for k in sorted(r): print(hex(k),[hex(x) for x in r[k][:6]],len(r[k]),d[k:k+8].hex())
