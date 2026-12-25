import sys,struct
from capstone import *
d=open(sys.argv[3] if len(sys.argv)>3 else 'jp.gba','rb').read()
a,b=int(sys.argv[1],16),int(sys.argv[2],16)
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB); md.skipdata=True
for i in md.disasm(d[a:b],0x8000000+a):
    s=''
    if i.mnemonic=='ldr' and 'pc' in i.op_str:
        try:
            im=int(i.op_str.split('#')[1].rstrip(']'),0); p=((i.address+4)&~3)+im; s=' ; =%08x'%struct.unpack_from('<I',d,p-0x8000000)[0]
        except Exception: pass
    print(f'{i.address-0x8000000:x}: {i.mnemonic} {i.op_str}{s}')
