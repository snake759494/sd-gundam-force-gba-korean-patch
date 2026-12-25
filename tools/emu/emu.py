# 헤드리스 libretro 프런트엔드 (mGBA) - 창 없이 백그라운드 실행
import ctypes as C, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
class GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]
class MemDesc(C.Structure):
    _fields_ = [("flags", C.c_uint64), ("ptr", C.c_void_p), ("offset", C.c_size_t), ("start", C.c_size_t),
                ("select", C.c_size_t), ("disconnect", C.c_size_t), ("len", C.c_size_t), ("addrspace", C.c_char_p)]
class MemMap(C.Structure):
    _fields_ = [("descriptors", C.POINTER(MemDesc)), ("num", C.c_uint)]
ENV_CB = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VID_CB = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUD_CB = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDB_CB = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL_CB = C.CFUNCTYPE(None)
STATE_CB = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
KEY = {'B':0,'SELECT':2,'START':3,'UP':4,'DOWN':5,'LEFT':6,'RIGHT':7,'A':8,'L':10,'R':11}
class Emu:
    def __init__(self, rom):
        self.lib = L = C.CDLL(os.path.join(HERE, "mgba_libretro.dll"))
        self.fmt = 0; self.frame = None; self.keys = set(); self.maps = []
        self._sysdir = C.c_char_p(HERE.encode())
        def env(cmd, data):
            cmd &= 0xffff
            if cmd == 10: self.fmt = C.cast(data, C.POINTER(C.c_int))[0]; return True
            if cmd in (9, 31): C.cast(data, C.POINTER(C.c_char_p))[0] = self._sysdir.value; return True
            if cmd == 3: C.cast(data, C.POINTER(C.c_bool))[0] = True; return True
            if cmd == 36:
                mm = C.cast(data, C.POINTER(MemMap)).contents
                for i in range(mm.num):
                    d = mm.descriptors[i]
                    if d.ptr: self.maps.append((d.start, d.len, d.ptr + d.offset))
                return True
            return False
        def vid(data, w, h, pitch):
            if data: self.frame = (C.string_at(data, pitch*h), w, h, pitch)
        def state(port, dev, idx, id_):
            return 1 if (port == 0 and dev == 1 and id_ in self.keys) else 0
        self._cbs = [ENV_CB(env), VID_CB(vid), AUD_CB(lambda l, r: None), AUDB_CB(lambda d, n: n), POLL_CB(lambda: None), STATE_CB(state)]
        for n, cb in zip(['environment','video_refresh','audio_sample','audio_sample_batch','input_poll','input_state'], self._cbs):
            getattr(L, 'retro_set_'+n)(cb)
        L.retro_init()
        data = open(rom, 'rb').read(); self._rom = C.create_string_buffer(data, len(data))
        gi = GameInfo(None, C.cast(self._rom, C.c_void_p), len(data), None)
        assert L.retro_load_game(C.byref(gi)), "load fail"
        L.retro_serialize_size.restype = C.c_size_t
        L.retro_serialize.argtypes = [C.c_void_p, C.c_size_t]; L.retro_serialize.restype = C.c_bool
        L.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]; L.retro_unserialize.restype = C.c_bool
    def run(self, n=1, keys=()):
        self.keys = {KEY[k] for k in keys}
        for _ in range(n): self.lib.retro_run()
        self.keys = set()
    def press(self, k, hold=4, after=20):
        self.run(hold, [k] if isinstance(k, str) else k); self.run(after)
    def mem(self, addr, n):
        for s, l, p in self.maps:
            if s <= addr < s + l: return C.string_at(p + addr - s, min(n, s + l - addr))
        raise KeyError(hex(addr))
    def poke(self, addr, bs):
        for s, l, p in self.maps:
            if s <= addr < s + l: C.memmove(p + addr - s, bs, len(bs)); return
        raise KeyError(hex(addr))
    def img(self, scale=1):
        data, w, h, pitch = self.frame
        if self.fmt == 1: im = Image.frombuffer('RGBA', (w, h), data, 'raw', 'BGRA', pitch, 1).convert('RGB')
        else: im = Image.frombuffer('RGB', (w, h), data, 'raw', 'BGR;16', pitch, 1)
        return im.resize((w*scale, h*scale), Image.NEAREST) if scale != 1 else im
    def shot(self, path, scale=2): im = self.img(scale); im.save(path); return im
    def save(self, path):
        n = self.lib.retro_serialize_size(); b = C.create_string_buffer(n)
        assert self.lib.retro_serialize(b, n); open(path, 'wb').write(b.raw)
    def load(self, path):
        d = open(path, 'rb').read(); self._lb = C.create_string_buffer(d, len(d))
        assert self.lib.retro_unserialize(C.cast(self._lb, C.c_void_p), len(d))
    def close(self): self.lib.retro_unload_game(); self.lib.retro_deinit()
