# -*- coding: utf-8 -*-
import shutil, sys
from bia_mau import *
from phan_canh import A
from boi_canh import *
mui = lambda d, w=60, c="#ff2f22": P(d, "none", "#0a0505", w + 26) + P(d, "none", c, w)
D = [("XE TỰ", 230, TRANG), ("QUẸO", 290, VANG)]
ghi = G(P("M-60,1010 Q700,900 1300,950 Q1700,980 2000,910", "none", INK, 108) + P("M-60,1010 Q700,900 1300,950 Q1700,980 2000,910", "none", "#b9c1c3", 80) + P("M-60,986 Q700,876 1300,926 Q1700,956 2000,886", "none", "#f2f5f5", 12), "translate(0,30)")
hem_ = lambda u: hem("dem", u) + toi(.25)
fs = [bia("A", hem_("ba1"), [A("ngoc", .875, "sad", "down", size=4.6, top=.07, glow="#bfe4ff", rim="#dff4ff"), A("ngan", .665, "scared", "down", look=1, size=4.9, top=.2, rim=True)], CAST, D, blur=5, dim=.8, rong=.47),
      bia("B", hem_("bb1") + glow("bg", 1300, 520, 700, .7, "#bfe0ff", False), [A("ngoc", .625, "sad", "hold", size=2.5, top=.1, glow="#dff2ff", look=1)], CAST, D, rong=.45, fg=xe_dap(1390, 1040, 1.62, "#2fc4b2", False, TIME["ngay"]) + mui("M1330,190 Q1640,40 1790,250", 44) + P("M1700,236 L1800,372 L1884,212 Z", "#ff2f22", "#0a0505", 13)),
      bia("C", hem_("bc1") + glow("bg", 1300, 520, 700, .6, "#bfe0ff", False), [A("tam", .7, "scared", "down", look=-1, size=4.2, top=.14, rim=True)], CAST, D, blur=5, dim=.8, rong=.47, fg=G(P("M-50,60 L-900,-500 L-700,-840 L10,-90 Z", "#dfe6e6", INK, 11), "translate(0,0)")[:0] + G(R(-150, -86, 300, 170, "#a9d2d8", INK, 9, 74) + "".join(R(-150 + k * 74, -130 - (k in (1, 2)) * 22, 64, 170, "#a9d2d8", INK, 8, 30) for k in range(4)) + P("M-120,66 L-300,700 L190,700 L130,66 Z", "#e6eeee", INK, 10), "translate(1590,640) rotate(-16) scale(1.25)") + G(no(0, 0, 2.2), "translate(1610,850)"))]
xem_nho(fs)
if len(sys.argv) > 1: shutil.copy(B / f"bia_{sys.argv[1]}.jpg", "thumbnail.jpg"); print("chon", sys.argv[1])
