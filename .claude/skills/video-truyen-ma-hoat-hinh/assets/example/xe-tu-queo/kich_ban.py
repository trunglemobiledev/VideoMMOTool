# -*- coding: utf-8 -*-
"""Xe tự quẹo (thị xã Trà Vinh, 1999): lời kể + phân cảnh A-roll / B-roll + tiếng động."""
from pathlib import Path
from phan_canh import *
from phan_canh import KEYS

TRE_EM.update({"ngan", "ngan_no", "ngoc"})
TITLE = "Xe tự quẹo"
LOCATION = "THỊ XÃ TRÀ VINH — NĂM 1999"
FULL_TITLE = "XE TỰ QUẸO | Chiều nào đúng 5 giờ 15, chiếc xe đạp cũ cũng tự quẹo vô nhà người chết"
VOICES = {"narrator": {"voice": "ngocngan3701", "length_scale": 0.98}, "ngan": {"voice": "ngoc_huyen", "length_scale": 1.2}, "tu": {"voice": "vietthao3886", "length_scale": 1.44},
          "hai": {"voice": "taian2", "length_scale": 1.24}, "bay": {"voice": "mytam2", "length_scale": 1.10}}
LABEL = {"ngan": "Bé Ngân", "tu": "Bà Tư Sương", "hai": "Hai Rỡ", "bay": "Chị Bảy bán nước"}
N = "narrator"; V = ("vignette",); F = ("flicker", "vignette"); W = ("rain", "vignette"); M = ("fog", "vignette"); L = ("leaves", "vignette"); BUI = ("motes", "vignette"); SEP = ("sepia", "vignette")

# ============================================================ MỞ MÀN
seg(N, "Chiếc xe đạp đó, tôi mua có bảy chục ngàn. Chiều nào, đúng năm giờ mười lăm, nó cũng tự quẹo vô một con hẻm.",
    S(1, "xe_ngan_pho", cam="slide_right", at=(.5, .55), sfx=["xich_xe:-17", "chuong_xe@.6:-13"], tr="cut"),
    B(.45, "b_dong_ho", sfx="dong_ho:-9", cam="push_in", at=(.5, .32), amt=2),
    B(.55, "b_pov_re", cam="static", tr="whip", sfx=["thang_xe@1.1:-17", "don_vua@$:-13"]), pause=.6, nhac="nhac_noi_am_anh:-19")
seg("ngan", "Ba ơi, con đâu có bẻ lái. Nó tự quẹo đó ba.",
    noi(2, "ngan", "nha_ngoai_chieu", "scared", look=1, fx=V), pause=.7)
seg(N, "Cuối con hẻm đó, có một người má đang chờ con về ăn cơm. Mà đứa con, chết đã một năm.",
    S(1, "cong_tu_chieu", A("tu", .5, "worried", "hold", look=-1), cam="dolly", focus="tu", fx=L, sfx="la_xao_xac:-20"),
    B(1, "b_anh_tho", sfx="don_sau_tram@$-.4", cam="crash", at=(.5, .42), delay=1.0, amt=.8, fx=F), pause=1.0, id="moc")
seg(N, "Bách Quỷ Dạ Hành. Hôm nay, chúng tôi kể bạn nghe chuyện, Xe tự quẹo.",
    S(2, "duong_xe_bo", cam="push_in", at=(.5, .6), fx=("fog", "moon", "vignette"), tr="black", sfx="gong"), pause=.9, id="ten", nhac="nhac_hang_sau:-19")
seg(N, """Ông bà mình dặn, đồ của người chết bất đắc kỳ tử, thì đừng mua. Nhứt là đồ có bánh. Vì cái gì có bánh, thì nó nhớ đường.""",
    S(.5, "cho", cam="pan_right", fx=BUI), B(.5, "b_nhang_cot", fx=F),
    B(1, "b_banh_dem", cam="static", sfx="banh_quay:-13"), B(1, "b_pov_dem", cam="static", sfx="don_tram@$"))
seg(N, """Tôi tên Tâm, làm thợ hồ, ở thị xã Trà Vinh. Chuyện này xảy ra năm một nghìn chín trăm chín mươi chín.
Có một khúc trong chuyện, tôi giấu suốt hai mươi mấy năm. Bữa nay, tôi kể luôn.""",
    noi(1, "tam_gia", "nha_trong_dem", "neutral", x=.62, look=-1, fx=F),
    S(1, "pho_ngay", cam="pan_left", tr="whip", fx=V),
    B(1, "b_mat_tam", fx=F, cam="push_in"),
    noi(1, "tam_gia", "nha_trong_dem", "sad", x=.44, look=1, size=3.1, top=.09, fx=F, sfx="don_tram@$"), pause=1.1)

# ============================================================ 1
ch("Chiếc xe bảy chục ngàn")
seg(N, """Vợ tôi đi làm trên Sài Gòn, lâu lâu mới về. Nhà còn hai cha con. Con Ngân mười hai tuổi, mới lên lớp Sáu.
Trường mới xa gần ba cây số, ngày nào nó cũng đi bộ.""",
    S(1, "nha_ngoai_ngay", cam="tilt_down", at=(.5, .5), fx=L, sfx="ga_gay:-22", tr="black"),
    S(1, "nha_trong_ngay", A("tam", .4, "happy", look=1), A("ngan", .56, "happy", look=-1), cam="medium", at=(.48, .5), fx=BUI, sfx="muong_chen:-17"),
    noi(1, "ngan", "truong", "happy", x=.46, look=1, fx=V, action="nod"),
    B(.5, "b_chan_ngan", cam="static", sfx="buoc_dat:-15"), S(.5, "pho_ngay", A("ngan", .2, "sleepy", "hold", action="walk", to=.5), cam="slide_right", at=(.5, .55)), nhac="dan_tranh_buon:-20")
seg(N, """Tôi dành dụm hai tháng, được bảy chục ngàn. Tôi dắt nó ra chợ đồ cũ, dưới gốc me, kiếm chiếc xe đạp.""",
    B(1, "b_tien", sfx="lat_giay:-14"),
    S(1, "cho", A("tam", .3, "happy", look=1, action="walk", to=.42), A("ngan", .2, "happy", look=1, action="walk", to=.32), cam="slide_right", at=(.5, .55), fx=BUI))
seg(N, """Người bán tên Hai Rỡ, thợ sửa xe có tiếng ở đây. Cả dãy xe, chiếc nào cũng sét. Chỉ có một chiếc sơn xanh, mới tinh, dựng khuất trong góc.""",
    noi(1, "hai", "cho", "neutral", x=.56, look=-1, arms="akimbo", fx=BUI, sfx="bua_sat:-19"),
    S(1, "cho", cam="slide_left", at=(.5, .7), fx=BUI, amt=1.2),
    B(1, "b_xe_goc", cam="dolly", at=(.52, .6), amt=1.3, fx=BUI, sfx="don_vua@$:-15"))
seg("hai", "Chiếc đó hả? Anh thích thì lấy đi. Bảy chục thôi.", S(2, "cho", A("tam", .34, "surprised", look=1), A("ngan", .22, "happy", look=1), A("hai", .6, "worried", look=0), cam="medium", at=(.46, .5), fx=BUI), noi(1, "hai", "cho", "worried", x=.56, look=-1, fx=BUI, them=(A("tam", 0.1, look=1, size=3.6, top=.3, blur=9, toi=.5),)))
seg(N, "Đúng y số tiền trong túi tôi. Mà tôi đã nói giá nào đâu.",
    B(1, "b_tien", cam="crash", delay=.6, amt=.8, sfx="tram_sut@.8:-13"), noi(1, "tam", "cho", "surprised", x=.42, look=1, fx=BUI))
seg(N, """Trên tay lái có cái chuông cũ, cột một cái nơ đỏ. Con Ngân đưa tay bấm. Hai Rỡ giật mình, rớt luôn cái cờ lê.""",
    B(1, "b_chuong_im", cam="push_in", at=(.45, .55), fx=BUI),
    B(1, "b_chuong", cam="static", sfx="chuong_xe@$-.35:-8"),
    B(.5, "b_mat_hai", cam="crash", amt=.5, sfx="giat_minh@^.15:-13"), B(.5, "b_co_le", cam="static", sfx="roi_do_sat@.35:-9"), nhac="")
seg(N, "Từ lúc đó, tới lúc tôi dắt xe đi, ảnh không dám ngó cái chuông thêm lần nào.",
    S(1, "cho", A("hai", .62, "scared", "hold", look=1), A("tam", .3, "neutral", look=-1), A("ngan", .2, "happy", look=1), cam="dolly", focus="hai", fx=BUI), nhac="nhac_dieu_tra:-20")
seg("hai", "Anh Tâm. Cái chuông đó hư rồi, về tháo bỏ đi.", noi(2, "hai", "cho", "scared", x=.56, look=-1, size=3.0, top=.1, fx=BUI), pause=.7)
seg(N, "Hư gì đâu. Nó vừa mới kêu mà.", B(2, "b_no", cam="push_in", sfx="don_tram@$"), pause=1.1)

# ============================================================ 2
ch("Năm giờ mười lăm")
seg(N, "Bữa đầu, con Ngân về trễ. Nó đứng ngoài hiên, mồ hôi ướt áo, mặt xanh lè.",
    S(1, "nha_ngoai_chieu", A("tam", .34, "worried", look=1), cam="medium", focus="tam", fx=L, tr="black"),
    S(1, "nha_ngoai_chieu", A("ngan", .62, "scared", "hold", look=-1, action="tremble"), A("tam", .36, "surprised", look=1), cam="dolly", focus="ngan", fx=L))
seg("ngan", "Ba, chiếc xe kỳ lắm. Tới ngã ba cây vú sữa, nó tự quẹo vô hẻm à.", noi(1, "ngan", "nha_ngoai_chieu", "scared", x=.54, look=-1, arms="hold", fx=V), S(1, "hem_dau_chieu", cam="push_in", at=(.56, .6), fx=L, amt=1.4, sfx="gio_rit:-20"))
seg(N, "Tôi nói tại cổ xe lệch. Tôi lấy đồ ra siết lại, rồi chạy thử một vòng. Thẳng băng.",
    noi(1, "tam", "nha_ngoai_chieu", "smirk", x=.44, look=1, fx=V),
    B(.5, "b_siet_oc", sfx=["xich_xe:-20", "bua_sat@.2:-20"]), S(.5, "xe_tam_pho", cam="slide_right", at=(.5, .55), sfx="xich_xe:-17"),
    B(1, "b_pov", cam="static", sfx="chuong_xe@.3:-15"))
seg(N, """Bữa sau, nó quẹo nữa. Bữa sau nữa, cũng vậy. Buổi sáng đi học thì không sao, chỉ có buổi chiều đi về.
Con Ngân để ý đồng hồ ở tiệm thuốc. Lần nào, cũng đúng năm giờ mười lăm.""",
    B(1, "b_pov_re", cam="static", tr="whip", sfx="thang_xe@1:-18"), B(1, "b_banh_chieu", cam="static", tr="whip", sfx="xich_xe:-16"), 
    S(.5, "truong", A("ngan", .3, "neutral", "hold", action="walk", to=.6), cam="slide_right", at=(.5, .55), fx=L), S(.5, "xe_ngan_pho", cam="dolly", at=(.55, .55), sfx="xich_xe:-19"),
    B(1, "b_mat_ngan", cam="push_in"), B(1, "b_dong_ho", cam="crash", at=(.5, .32), delay=.7, amt=.9, sfx=["dong_ho:-9", "don_cang@^.95:-12"]))
seg(N, "Con nhỏ sợ quá, xuống dắt bộ, hai tay ghì chặt ghi đông. Vậy mà cái bánh trước vẫn từ từ, từ từ, quay về phía con hẻm.",
    S(1, "xe_dat_hem", cam="dolly", at=(.45, .6), fx=L, sfx="buoc_dat:-18"), B(1, "b_co_re", cam="push_in", at=(.5, .55), sfx=["cua_cot_ket@.8:-15", "don_tram@$"]), nhac="nhac_hanh_lang_hep:-19")
seg(N, "Tối đó, nó hỏi tôi một câu.", S(1, "nha_trong_dem", A("ngan", .58, "worried", look=-1), A("tam", .38, look=1), cam="medium", at=(.48, .55), fx=F))
seg("ngan", "Ba ơi, hồi trước, chiếc xe này của ai vậy?", noi(1, "ngan", "nha_trong_dem", "worried", x=.56, look=-1, fx=F, them=(A("tam", 0.1, look=1, size=3.6, top=.3, blur=9, toi=.5),)), pause=.6)
seg(N, "Tôi không biết trả lời sao.", noi(1, "tam", "nha_trong_dem", "worried", x=.46, look=1, fx=F, size=3.0, top=.1), pause=1.0)
seg(N, "Nửa đêm, tôi nghe tiếng chuông ngoài hiên. Một tiếng thôi.",
    B(1, "b_trang", cam="push_in", at=(.5, .45), tr="black", sfx="cho_tru@.2:-21"), B(1, "b_mat_tam", cam="crash", amt=.4, delay=.1, fx=F, sfx="chuong_xe_xa@-.9:-11"), nhac="")
seg(N, """Tôi rọi đèn ra. Chiếc xe dựng y chỗ cũ, không có ai. Nhưng cái bánh trước, đang quay.""",
    S(1, "nha_ngoai_dem", cam="static", fx=("torch", "vignette"), torch=[.2, .6, .62, .72], sfx=["cua_cot_ket_2:-15"]),
    S(1, "nha_ngoai_dem", A("tam", .26, "scared", look=1), cam="dolly", at=(.6, .66), fx=V, amt=1.3, sfx="tim_dap_cham@.4:-12"),
    B(1, "b_banh_dem", cam="push_in", at=(.47, .45), sfx=["banh_quay:-8", "don_sau_tram@$-.3"]), pause=1.0)
seg(N, """Tôi ngồi xuống coi. Dưới lớp sơn xanh, là một lớp sơn trắng. Tôi lấy con dao, cạo thêm một chút.
Lòi ra mấy chữ khắc bằng mũi com pa. Ngọc, chín A.""",
    S(1, "nha_ngoai_dem", A("tam", .5, "worried", "hold", look=1, pose="sit"), cam="medium", focus="tam", fx=V, sfx="muoi_vo_ve:-22"),
    B(1, "b_troc_son", cam="push_in", fx=F), B(1, "b_cao_son", cam="static", fx=F, sfx="cao_son@.3:-10"),
    B(1, "b_ten_ngoc", cam="push_in", fx=F, sfx="don_vua@^.8:-13"), B(1, "b_ten_ngoc", cam="crash", delay=.1, amt=.7, fx=F, tr="cut", sfx="hoi_tho_ma@.4:-15"), nhac="nhac_noi_am_anh:-19")
seg(N, "Tên của một đứa học trò. Con nhà ai, mà bán xe đi?", noi(1, "tam", "nha_ngoai_dem", "worried", x=.54, look=-1, fx=V), S(1, "nha_ngoai_dem", cam="pull_out", at=(.62, .7), fx=("fog", "vignette"), sfx="cu_keu:-19"), pause=1.1)

# ============================================================ 3
ch("Con hẻm cây vú sữa")
seg(N, "Chiều hôm sau, tôi cho con Ngân ở nhà. Tôi tự mình cưỡi chiếc xe đó, đi đúng con đường nó đi học về.",
    S(1, "nha_ngoai_chieu", A("ngan", .3, "worried", "hold", look=1), A("tam", .5, "neutral", look=-1), cam="medium", at=(.42, .55), fx=L, tr="black"),
    S(1, "xe_tam_pho", cam="slide_right", at=(.5, .55), sfx="xich_xe:-15"), nhac="dan_day_cang:-18")
seg(N, "Năm giờ mười ba. Năm giờ mười bốn. Tới ngã ba, tôi nắm chặt tay lái.",
    B(1, "b_dong_ho13", at=(.5, .32), amt=1.6, sfx="dong_ho:-8"), B(1, "b_dong_ho14", at=(.5, .32), amt=2.0, sfx="dong_ho:-7"),
    B(.5, "b_pov", cam="static", sfx="tim_dap_nhanh:-12"), noi(.5, "tam", "pho_chieu", "worried", x=.5, arms="hold", fx=V, handheld=True))
seg(N, "Rồi tôi thấy lạnh. Có một bàn tay, nhỏ xíu, ướt nhẹp, đặt lên tay tôi. Nó bẻ qua phải.",
    B(1, "b_mat_tam", cam="crash", amt=.5, sfx="hut_nguoc@$:-14"), B(1, "b_tay_ma", cam="push_in", at=(.52, .55), sfx="hoi_tho_ma@.3:-12"), B(1, "b_pov_re", cam="static", tr="whip", sfx=["thang_xe@.7:-14", "don_cang@^.9"]), pause=.8)
seg(N, "Chiếc xe quẹo vô hẻm. Tôi không đạp, mà hai cái bàn đạp vẫn tự quay.",
    S(1, "xe_tam_hem", cam="slide_right", at=(.5, .55), fx=L, sfx="xich_xe:-14"), B(1, "b_ban_dap", cam="static", sfx="xich_xe:-11"))
seg(N, "Hai bên hẻm, người ta đang ngồi nói chuyện. Thấy chiếc xe, ai nấy im bặt.",
    S(1, "hem_chieu", A("bay", .7, "happy", look=-1), A("xom_nam", .82, "happy", look=-1, pose="sit"), A("xom_nu", .2, "happy", look=1), cam="slide_left", at=(.5, .55), fx=L),
    S(1, "hem_chieu", A("bay", .7, "scared", look=-1), A("xom_nam", .82, "surprised", look=-1, pose="sit"), A("xom_nu", .2, "scared", look=1), cam="crash", focus="bay", amt=.7, delay=.2, tr="cut", fx=L, sfx="tram_sut@.2:-12"), nhac="")
seg("bay", "Trời đất ơi. Xe của con Ngọc!", noi(2, "bay", "hem_chieu", "scared", x=.5, look=-1, fx=V), pause=.7)
seg(N, "Tới một cái cổng có giàn bông giấy, chiếc xe chạy chậm lại, rồi dừng. Cái chuông tự kêu.",
    S(1, "cong_tu_chieu", cam="push_in", at=(.5, .6), fx=L, sfx="thang_xe@1.8:-19"), B(1, "b_chuong", cam="static", sfx="chuong_xe@.4:-7"), nhac="nhac_noi_am_anh:-20")
seg(N, "Cửa mở liền, như có người đứng sẵn phía sau. Một người đàn bà bước ra, hai tay còn dính nước vo gạo.",
    B(1, "b_cua_mo", cam="push_in", at=(.5, .5), sfx="cua_cot_ket@.2:-12"), S(1, "cong_tu_chieu", A("tu", .5, "happy", "hold", look=-1), A("tam", .2, "surprised", look=1), cam="dolly", focus="tu", fx=L))
seg("tu", "Ngọc về hả con? Bữa nay về đúng giờ dữ.", noi(2, "tu", "cong_tu_chieu", "happy", x=.56, look=-1, fx=V, them=(A("tam", 0.1, look=1, size=3.6, top=.3, blur=9, toi=.5),)), pause=.9)
seg(N, "Bà không nói với tôi. Bà nói với cái yên sau lưng tôi. Mà sau lưng tôi, đâu có ai.",
    noi(1, "tam", "cong_tu_chieu", "scared", x=.4, look=1, fx=V), B(1, "b_yen_sau", cam="dolly", at=(.45, .5), sfx="hoi_tho_ma@.2:-13"),
    B(1, "b_yen_sau", cam="crash", at=(.45, .5), amt=.8, delay=.5, tr="cut", sfx="don_sau_tram@^.7"), pause=1.3)

# ============================================================ 4
ch("Người má chờ cơm")
seg(N, "Bà tên Tư Sương. Ngọc là con gái một, học lớp Chín. Rằm tháng Tám năm ngoái, nó đạp xe đi mua lồng đèn, cho mấy đứa nhỏ trong xóm.",
    noi(1, "tu", "nha_tu_chieu", "sad", x=.58, look=-1, fx=BUI), B(1, "b_anh_tho", cam="push_in", at=(.5, .42), fx=F, sfx="mo_tung:-20"),
    S(.5, "xe_ngoc_pho", cam="slide_right", at=(.5, .5), fx=SEP, sfx="xich_xe:-19"), B(.5, "b_long_den", cam="push_in", fx=F), nhac="nhac_piano_ma:-19")
seg(N, "Trời mưa. Nó không về nữa. Người ta kiếm được nó dưới mé ruộng, ngoài bìa thị xã. Xe đụng, rồi bỏ chạy.",
    B(1, "b_mai_mua", cam="static"), B(1, "b_hai_chen", cam="push_in", fx=F), S(1, "duong_mua", cam="dolly", at=(.6, .7), fx=W, sfx="sam_mua:-15"), B(1, "b_den_xe", cam="push_in", fx=W, sfx="ba_gac_may:-15"))
seg(N, "Người đụng, không ai biết là ai. Còn chiếc xe đạp trắng của nó, cũng mất luôn.",
    S(1, "duong_mua", A("nguoi_la", .3, sil=True, action="walk_out_left"), cam="pan_left", fx=W), noi(1, "tam", "nha_tu_chieu", "worried", x=.42, look=1, fx=BUI))
seg(N, "Tới bữa cơm nào, bà cũng dọn hai cái chén.", B(1, "b_hai_chen", cam="crash", at=(.62, .5), amt=.5, delay=.8, fx=F, sfx="muong_chen@.3:-13"), pause=.9)
seg("tu", "Kiếm được người ta, tôi cũng không chửi đâu. Tôi chỉ muốn hỏi một câu. Lúc đó, con tôi còn nói được gì không?",
    noi(1, "tu", "nha_tu_chieu", "sad", x=.58, look=-1, fx=BUI, them=(A("tam", 0.12, look=1, size=3.6, top=.3, blur=9, toi=.5),)), noi(1, "tu", "nha_tu_chieu", "sad", x=.5, look=0, size=3.2, top=.08, fx=BUI), noi(1, "tu", "nha_tu_chieu", "crying", x=.5, look=0, size=3.5, top=.05, fx=BUI), pause=1.3)
seg(N, "Tôi định trả chiếc xe cho bà, rồi đi về. Nhưng nó không chịu đứng yên. Cái bánh trước quay qua, chỉ vô cuối hẻm.",
    S(1, "cong_tu_toi", A("tam", .3, "sad", look=1), A("tu", .62, "sad", "hold", look=-1), cam="medium", at=(.46, .55), fx=V), S(1, "cong_tu_toi", cam="dolly", at=(.36, .7), fx=("leaves", "vignette"), sfx="gio_rit:-17"),
    B(1, "b_co_re", cam="push_in", at=(.5, .55), sfx="cua_cot_ket@.6:-13"), nhac="nhac_hanh_lang_hep:-19")
seg("tu", "Nó chưa muốn về. Nó còn chỗ phải ghé.", noi(2, "tu", "cong_tu_toi", "worried", x=.5, look=1, size=3.0, top=.1, fx=V, sfx="don_sau_tram@$-.2"), pause=1.3)

# ============================================================ 5
ch("Căn nhà cuối hẻm")
seg(N, "Tôi dắt chiếc xe đi. Thiệt ra, là nó dắt tôi. Tới căn nhà cuối cùng, nó dừng.",
    S(1, "hem_toi", A("tam", .3, "worried", "hold", look=1, action="walk", to=.48), cam="slide_right", at=(.5, .55), fx=M), B(1, "b_chan_tam", cam="static", sfx="buoc_dat:-13"), S(1, "tiem_hai_toi", cam="tilt_down", fx=M, sfx="don_tram@$"))
seg(N, "Đó là một tiệm sửa xe, cửa đóng kín. Trên bảng có hai chữ. Hai Rỡ.",
    S(1, "tiem_hai_toi", A("tam", .24, "neutral", look=1), cam="medium", at=(.42, .5), fx=M, sfx="cho_sua:-20"), B(1, "b_bang_hieu", cam="push_in", at=(.5, .5), sfx="cua_cot_ket_2:-16"), B(1, "b_bang_hieu", cam="crash", amt=.8, tr="cut", sfx="don_cang@^.25"), pause=.8)
seg(N, "Người bán xe cho tôi, ở cách nhà bà Tư, có mười mấy căn.", S(1, "hem_toi", cam="pull_out", at=(.5, .5), fx=M, sfx="tram_sut@.2:-13"))
seg(N, "Tôi gõ cửa. Bên trong có tiếng động, rồi im. Qua khe cửa, có một con mắt đang nhìn ra. Nó không nhìn tôi. Nó nhìn chiếc xe.",
    B(1, "b_then", cam="static", sfx="go_cua@.15:-8"), noi(1, "tam", "tiem_hai_toi", "worried", x=.44, look=1, fx=M, sfx="roi_do_sat@.4:-17"), B(1, "b_mat_khe", cam="push_in", sfx="tim_dap_cham@.3:-12"),
    noi(1, "tam", "tiem_hai_toi", "scared", x=.5, look=1, size=3.1, top=.09, fx=M), B(1, "b_mat_khe", cam="crash", amt=.7, tr="cut", sfx="don_cang@^.3"), nhac="")
seg("hai", "Tôi bán rồi, tôi không nhận lại! Anh đem nó đi xa xa giùm tôi. Đi đi!", B(1, "b_mat_khe", cam="static", sfx="dap_cua:-14"), S(1, "tiem_hai_toi", A("tam", .26, "scared", look=1), cam="medium", at=(.42, .5), fx=M), B(1, "b_mat_hai", cam="crash", amt=.5, sfx="cua_sap@$-.1:-9"), pause=.7)
seg(N, "Tôi ra quán nước đầu hẻm, hỏi chị Bảy.", S(1, "hem_dau_dem", A("tam", .36, "worried", look=1), A("bay", .58, "neutral", look=-1), cam="medium", at=(.48, .55), fx=F, sfx="rot_nuoc@.5:-16"), nhac="nhac_dieu_tra:-20")
seg("bay", "Ổng hồi trước nhậu dữ lắm. Từ rằm tháng Tám năm ngoái, bỏ rượu cái rụp. Tối nào ổng cũng đem nhang, ra cắm ngoài cột điện, chỗ đường ruộng.",
    noi(1, "bay", "hem_dau_dem", "neutral", x=.58, look=-1, fx=F, them=(A("tam", 0.12, look=1, size=3.6, top=.3, blur=9, toi=.5),)), B(1, "b_chai_ruou", fx=F, sfx="chen_vo@$-.4:-15"), S(.5, "duong_dem", A("hai", .62, sil=True, look=-1), cam="dolly", at=(.62, .6), fx=M), B(.5, "b_nhang_cot", cam="push_in", fx=F))
seg(N, "Tôi nghe tới đó, lạnh sống lưng. Rằm tháng Tám. Trời mưa. Đường ruộng.",
    noi(1, "tam", "hem_dau_dem", "scared", x=.46, look=1, fx=F), B(1, "b_trang", cam="crash", amt=.4, at=(.5, .45), tr="flash", sfx="don_vua@^.2:-14"), B(1, "b_mai_mua", cam="static", tr="flash", sfx="don_vua@^.2:-13"), S(1, "duong_mua", cam="crash", at=(.6, .7), amt=.6, tr="flash", fx=W, sfx="don_cang@^.2:-11"), nhac="")
seg(N, "Tôi biết con đường đó. Nhưng tôi không nói với chị Bảy, vì sao tôi biết.", B(1, "b_mat_mua", cam="push_in", fx=F), noi(1, "tam", "hem_dau_dem", "sad", x=.5, look=0, size=3.3, top=.07, fx=F, sfx="don_sau_tram@$-.1"), pause=1.5, id="giau")

# ============================================================ 6
ch("Đêm rằm tháng Tám")
seg(N, "Hai bữa sau, đúng rằm tháng Tám, trời lại mưa. Từ sáng, tôi đã khóa chiếc xe sau nhà, biểu con Ngân đi bộ.",
    S(1, "nha_ngoai_mua", cam="push_in", at=(.5, .55), fx=W, tr="black", sfx="sam_mua:-13"), B(1, "b_o_khoa", cam="push_in", sfx="chia_khoa@.4:-13"), nhac="nhac_hang_sau:-19")
seg(N, "Năm giờ mười lăm. Năm rưỡi. Sáu giờ. Con tôi chưa về.",
    B(1, "b_dong_ho", at=(.5, .32), amt=1.4, sfx="dong_ho:-8"), S(1, "nha_trong_dem", A("tam", .5, "worried", action="walk", to=.62, tieng=0), cam="medium", at=(.52, .5), fx=F), B(1, "b_dong_ho6", cam="crash", at=(.5, .32), amt=.8, sfx="dong_ho_go:-14"), noi(1, "tam", "nha_trong_dem", "scared", x=.46, look=1, fx=F))
seg(N, "Tôi chạy ra sau nhà. Ổ khóa nằm dưới đất, còn nguyên. Chiếc xe, biến mất.",
    S(1, "nha_ngoai_mua", A("tam", .24, "scared", action="run", to=.6), cam="slide_right", at=(.5, .55), fx=W, sfx="buoc_nuoc:-13"), B(1, "b_khoa_dat", cam="crash", at=(.5, .6), amt=.6, fx=W, sfx="don_cang@^.35"), S(1, "nha_ngoai_mua", A("tam", .56, "scared", look=1), cam="crash", focus="tam", amt=.5, fx=W, sfx="sam_mua@-1.6:-11"))
seg(N, "Tôi chạy dưới mưa, kêu tên con. Tới đầu hẻm, tôi thấy một vệt bánh xe trên bùn. Nó đi thẳng một đường, tới cuối hẻm.",
    S(1, "hem_dau_mua", A("tam", .2, "scared", action="run", to=.6), cam="slide_right", at=(.5, .55), fx=W, handheld=True, sfx="buoc_nuoc:-12"), B(1, "b_vet_banh", cam="tilt_up", fx=W, sfx="don_tram@$"), S(1, "hem_mua", A("tam", .34, "scared", action="run", to=.5), cam="dolly", at=(.5, .45), fx=W, amt=1.4, sfx="chay_dat:-14"), nhac="nhac_bong_toi:-18")
seg(N, "Cửa tiệm Hai Rỡ hé mở. Chiếc xe đạp nằm dưới đất. Hai Rỡ đứng trên nó, tay cầm cây búa. Còn con Ngân, ngồi co ro trong góc.",
    S(1, "tiem_hai_mua", cam="push_in", at=(.56, .6), fx=W, amt=1.4, sfx="cua_cot_ket@.3:-12"), S(1, "trong_tiem", A("hai", .56, "angry", "hold", look=-1), A("ngan", .14, "scared", "hold", look=1, pose="sit"), cam="slide_left", at=(.5, .6), fx=F, sfx="sam_mua@-1.5:-13"),
    B(1, "b_bua", cam="tilt_up", fx=F, sfx="don_tram@^.6"), noi(1, "ngan", "trong_tiem", "crying", x=.42, look=1, fx=F, action="tremble"))
seg("ngan", "Ba ơi! Chú Hai nói chuyện với chiếc xe!", noi(2, "ngan", "trong_tiem", "scared", x=.46, look=1, size=3.1, top=.1, fx=F, action="tremble"), pause=.4)
seg("hai", "Mày theo tao hoài! Tao đốt cho mày biết bao nhiêu nhang rồi. Mày còn muốn gì nữa hả, Ngọc?",
    noi(1, "hai", "trong_tiem", "angry", x=.56, look=-1, fx=F, handheld=True), noi(1, "hai", "trong_tiem", "crying", x=.5, look=-1, size=3.1, top=.09, fx=F, handheld=True), S(1, "trong_tiem", A("hai", .56, "crying", "point", look=-1), A("tam", .86, "scared", look=-1), A("ngan", .14, "scared", "hold", look=1, pose="sit"), cam="dutch", at=(.55, .5), fx=F), nhac="dan_day_cang:-17")
seg(N, "Ảnh giơ búa lên. Cái chuông kêu.", B(.99, "b_bua_gio", cam="crash", amt=.5, fx=F, sfx="hut_nguoc@$-.05:-11"), B(1.01, "b_chuong", cam="static", tr="cut", sfx="chuong_xe@.35:-5"), pause=1.0, nhac="", id="leng1")
seg(N, "Không ai đụng vô nó hết. Tiếng thứ hai. Ngọn đèn tắt.",
    noi(1, "hai", "trong_tiem", "scared", x=.52, look=-1, fx=F, action="tremble", sfx="tim_dap_nhanh@.2:-10"), B(1, "b_chuong", cam="crash", amt=.4, sfx="chuong_xe@.5:-5"), B(1, "b_den_tat", cam="static", sfx=["den_chop:-15", "tram_sut@1.6:-9"]), pause=1.1)
seg(N, "Tiếng thứ ba.", B(1, "b_toi_den", cam="static", tr="cut", sfx="chuong_xe_ma@.5:-7"), pause=1.8, id="leng3")
seg(N, "Lúc đèn sáng lại, sau lưng Hai Rỡ, có một đứa con gái. Áo dài trắng, ướt sũng. Hai bím tóc, cột nơ đỏ.",
    S(1, "trong_tiem", A("ngoc", .74, "sad", "down", look=0, size=1.4, glow=True, fade=[0, .97, .7], gesture=False), A("hai", .5, "scared", "hold", look=-1), cam="dolly", focus="ngoc", fx=("flicker", "fog", "vignette"), tr="flash", sfx=["giat_minh@^.75:-7", "dan_rit@^1.4:-13"]),
    B(1, "b_ao_uot", cam="tilt_up", fx=V, sfx="giot_nuoc:-13"), noi(1, "ngoc", "trong_tiem", "sad", x=.5, look=0, arms="down", fx=("fog", "vignette"), glow=True, rim=False, sfx="hoi_tho_ma@.3:-12"), nhac="rung_ron_dai_1:-20")
seg(N, "Nó không nhìn ảnh. Nó nhìn tấm bạt, trong góc nhà.", noi(1, "ngoc", "trong_tiem", "sad", x=.44, look=1, arms="down", fx=("fog", "vignette"), glow=True, rim=False), S(1, "trong_tiem", A("ngoc", .66, "sad", "point", look=1, size=1.4, glow=True), cam="slide_right", at=(.7, .6), fx=("flicker", "fog", "vignette")))
seg(N, "Tấm bạt tự tuột xuống. Bên dưới, là một chiếc ba gác máy, móp đầu. Kẹt trong đó, còn nửa cái lồng đèn ông sao.",
    B(1, "b_ba_gac", cam="static", fx=F, sfx=["la_xao_xac@.3:-13", "ton_do@1.5:-15"]), B(1, "b_ba_gac_mop", cam="push_in", at=(.55, .5), fx=F, sfx="don_tram@^.6"), B(1, "b_nua_den", cam="crash", amt=.5, delay=.9, fx=F, sfx="don_sau_tram@^1.1:-7"), pause=1.4, id="bang_chung")
seg("hai", "Bữa đó tôi say. Tôi mượn xe chở đồ. Trời mưa quá, tôi chỉ nghe cái rầm.",
    noi(1, "hai", "trong_tiem", "crying", x=.54, look=-1, fx=F), B(1, "b_pov_ba_gac", cam="static", fx=W, tr="flash", sfx="ba_gac_may:-12"), B(1, "b_loa_den", cam="crash", amt=.5, delay=.6, fx=W, sfx=["coi_xe@.2:-15", "va_cham@$-.9:-7"]), pause=.8, nhac="nhac_piano_ma:-20")
seg("hai", "Nó nằm dưới ruộng, còn với tay bấm chuông. Ba tiếng. Nó kêu tôi. Mà tôi sợ quá, tôi bỏ chạy.",
    B(1, "b_tay_ngoc", cam="push_in", at=(.5, .5), fx=W), B(1, "b_tay_bam", cam="static", fx=W, sfx="chuong_xe_xa@-.1:-9"), noi(1, "hai", "trong_tiem", "crying", x=.5, look=0, size=3.2, top=.08, fx=F), S(1, "duong_mua", A("hai", .5, sil=True, action="run", to=1.1), cam="static", fx=W, sfx="buoc_nuoc:-13"), pause=1.0)
seg("hai", "Lúc tôi quay lại, nó im rồi. Tôi giấu chiếc xe, sơn lại, đem bán. Mà bán cho ai, sáng ra nó cũng về nằm trước cửa nhà tôi.",
    S(1, "duong_mua", A("hai", .34, sil=True), cam="dolly", at=(.62, .74), fx=W, sfx="sam_mua:-15"), B(1, "b_son_xe", cam="static", fx=F, sfx="cao_son:-15"), S(1, "tiem_hai_xe", cam="dolly", at=(.4, .75), fx=("fog", "vignette"), sfx="ga_gay:-20"))
seg("hai", "Anh là người đầu tiên, nó chịu ở lại.", noi(1, "hai", "trong_tiem", "scared", x=.54, look=-1, size=3.0, top=.1, fx=F), pause=.9, id="dau_tien")
seg(N, "Ngoài cửa, có tiếng chén bể.", B(1, "b_chen_be", cam="crash", amt=.3, tr="cut", fx=V, sfx="chen_vo@.5:-6"), nhac="")
seg(N, "Bà Tư đứng dưới mưa. Bà bưng chén chè cúng con, đi ngang. Bà nghe hết rồi.", S(1, "tiem_hai_mua", A("tu", .4, "crying", "down", look=1), cam="dolly", focus="tu", fx=W, sfx="sam_mua@-1.4:-13"), B(1, "b_chen_be", cam="push_in", fx=V), noi(1, "tu", "tiem_hai_mua", "crying", x=.48, look=1, arms="down", fx=W), nhac="nhac_piano_ma:-19")
seg("tu", "Nó bấm chuông ba tiếng hả, chú Hai? Vậy là, lúc đó con tôi còn sống.", noi(1, "tu", "tiem_hai_mua", "crying", x=.44, look=1, arms="down", size=3.0, top=.1, fx=W, them=(A("hai", 0.9, look=-1, size=3.6, top=.3, blur=9, toi=.5),)), noi(1, "tu", "tiem_hai_mua", "crying", x=.5, look=0, arms="down", size=3.6, top=.04, fx=W, sfx="don_sau_tram@$"), pause=1.9, id="con_song")
seg(N, "Hai Rỡ quỳ xuống, không nói được nữa. Sáng hôm sau, ảnh tự đi tới công an.", S(1, "trong_tiem", A("hai", .5, "crying", "pray", look=-1, pose="sit"), A("tu", .24, "crying", "down", look=1), cam="pull_out", at=(.45, .6), fx=F), S(1, "pho_ngay", A("hai", .4, "sad", "down", action="walk", to=.62), cam="wide", fx=V), pause=1.4)

# ============================================================ 7
ch("Nó chọn người")
seg(N, "Ai cũng nói, vậy là xong rồi. Nhưng tối đó, tôi ngồi một mình với chiếc xe. Tôi biết, là chưa.",
    S(1, "hem_chieu", A("bay", .6, "sad", look=-1), A("xom_nu", .44, "sad", look=1), A("xom_nam", .28, "sad", look=1), cam="pan_right", fx=L, tr="black"), S(1, "nha_ngoai_dem", A("tam", .34, "sad", look=1, pose="sit"), cam="dolly", at=(.5, .62), fx=V), noi(1, "tam", "nha_ngoai_dem", "sad", x=.5, look=1, fx=V), nhac="nhac_noi_am_anh:-20")
seg(N, "Bán cho ai, nó cũng quay về. Chỉ có tôi, là nó chịu ở lại. Hai Rỡ ở đâu, nó biết từ đầu rồi. Nó đâu cần kiếm ảnh.",
    B(1, "b_banh_dem", cam="static", sfx="banh_quay:-15"), B(1, "b_no", cam="push_in"), S(1, "tiem_hai_toi", cam="push_in", at=(.56, .55), fx=M), noi(1, "tam", "nha_ngoai_dem", "worried", x=.48, look=0, size=3.0, top=.1, fx=V))
seg(N, "Nó kiếm tôi.", B(1, "b_mat_mua", cam="crash", amt=.4, sfx="don_sau_tram@^.8:-7"), pause=1.8, nhac="", id="kiem_toi")
seg(N, "Đêm rằm năm ngoái, tôi đi làm về, chạy ngang con đường ruộng đó. Trời mưa lớn. Tôi nghe tiếng chuông xe đạp, ở dưới ruộng. Ba tiếng.",
    S(1, "duong_mua_tam", cam="slide_right", at=(.5, .55), fx=W, tr="flash", sfx="xe_may_qua@.2:-17"), B(1, "b_mai_mua", cam="static"), B(1, "b_tai", cam="push_in", at=(.5, .5), fx=W, sfx="tram_sut@.3:-13"), B(1, "b_tay_bam", cam="static", fx=W, sfx="chuong_xe_xa@-.2:-8"), nhac="dan_day_cang:-20")
seg(N, "Tôi thắng lại. Tôi đứng đó, chắc được mười giây. Rồi tôi nghĩ, chắc ai giỡn chơi. Con mình đang chờ cơm. Tôi chạy đi luôn.",
    S(1, "duong_mua", A("tam_mua", .26, "worried", look=1), cam="medium", focus="tam_mua", fx=W, sfx="thang_xe:-19"), noi(1, "tam_mua", "duong_mua", "worried", x=.44, look=1, arms="down", fx=W, sfx="dong_ho:-11"), noi(1, "tam_mua", "duong_mua", "neutral", x=.5, look=-1, arms="down", fx=W), B(1, "b_hai_chen", cam="push_in", fx=F), S(1, "duong_mua", A("tam_mua", .3, "worried", action="walk", to=-.1, tieng=0), cam="pull_out", at=(.6, .7), fx=W, sfx=["xe_may_qua:-16", "chuong_xe_xa@.9:-16"]), pause=1.2)
seg(N, "Nếu tôi bước xuống, mười mấy bước thôi, có khi Ngọc còn sống. Chiếc xe không chọn đường. Nó chọn người.",
    noi(1, "tam_gia", "nha_trong_dem", "crying", x=.5, look=0, size=3.1, top=.09, fx=F), B(1, "b_pov_mua", cam="static", fx=W, sfx="xich_xe:-18"), B(1, "b_tay_ma", cam="crash", amt=.5, delay=.2, sfx="don_sau_tram@^.5:-7"), pause=1.7, id="chon", nhac="nhac_piano_ma:-19")
seg(N, "Tôi kể hết với bà Tư. Tôi quỳ trước bàn thờ, chờ bà đuổi. Bà im lâu lắm. Rồi bà bới thêm một chén cơm, để trước mặt tôi.",
    S(1, "nha_tu_dem", A("tam", .42, "sad", look=1), A("tu", .62, "neutral", look=-1), cam="medium", at=(.5, .55), fx=F), S(1, "nha_tu_dem", A("tam", .4, "crying", "pray", look=1, pose="sit"), A("tu", .66, "sad", "down", look=-1), cam="dolly", at=(.4, .65), fx=F, sfx="mo_tung:-21"), noi(1, "tu", "nha_tu_dem", "sad", x=.54, look=-1, arms="down", fx=F, sfx="dong_ho:-10"), B(1, "b_ba_chen", cam="push_in", at=(.5, .55), fx=F, sfx="muong_chen@1:-12"))
seg("tu", "Vậy là có người nghe thấy nó. Nó đâu có nằm đó một mình. Thôi, ăn đi con, cơm nguội rồi.", noi(1, "tu", "nha_tu_dem", "sad", x=.58, look=-1, fx=F, them=(A("tam", 0.12, look=1, size=3.6, top=.3, blur=9, toi=.5),)), noi(1, "tu", "nha_tu_dem", "crying", x=.5, look=0, size=3.1, top=.09, fx=F), S(1, "nha_tu_dem", A("tam", .4, "crying", "hold", look=1, pose="sit"), A("tu", .6, "happy", "hold", look=-1, pose="sit"), cam="pull_out", at=(.5, .6), fx=F), pause=1.7)
seg(N, "Tôi cạo hết lớp sơn xanh, sơn trắng lại như cũ, rồi dựng chiếc xe trước cổng nhà bà. Năm giờ mười lăm chiều hôm đó, cái chuông kêu một tiếng.",
    B(.5, "b_son_trang", cam="static", sfx="cao_son:-16"), S(.5, "cong_tu_trang", A("tam", .74, "happy", look=-1), cam="medium", at=(.52, .58), fx=L), B(.45, "b_dong_ho", at=(.5, .32), sfx="dong_ho:-10"), B(.55, "b_chuong_sang", cam="static", sfx="chuong_xe@.5:-7"), nhac="dan_tranh_buon:-18")
seg("tu", "Ừ, má thấy rồi. Vô ăn cơm đi con.", S(1, "cong_tu_trang", A("tu", .56, "happy", look=-1), A("ngoc_sang", .36, "happy", "wave", look=1, size=1.35, op=.75, glow="#fff2c8", fade=[.8, .75]), cam="dolly", at=(.46, .55), fx=("motes", "warm", "vignette")), noi(1, "tu", "cong_tu_trang", "happy", x=.54, look=-1, fx=("motes", "warm", "vignette")), pause=1.2)
seg(N, "Từ bữa đó, chiếc xe không quẹo nữa. Cái nơ đỏ, bà Tư cho con Ngân. Còn tôi, hễ đi đường ban đêm, nghe tiếng gì lạ, tôi cũng dừng lại.",
    S(1, "cong_tu_trang", cam="pull_out", at=(.4, .7), fx=L), noi(1, "ngan_no", "cong_tu_chieu", "happy", x=.5, look=0, fx=("motes", "warm", "vignette")), S(1, "duong_dem", A("tam_gia", .34, "neutral", look=1), cam="dolly", at=(.4, .6), fx=("fog", "moon", "vignette"), sfx="ech_nhai:-22"), pause=1.8)
seg(N, "Còn bạn. Nếu đêm đó, giữa đường vắng, trời mưa, bạn nghe ba tiếng chuông dưới ruộng, bạn có quay lại không? Trả lời thiệt lòng, ở phần bình luận nhé.",
    noi(1, "tam_gia", "nha_trong_dem", "neutral", x=.5, look=0, fx=F), B(1, "b_pov_mua", cam="static", fx=W, sfx="chuong_xe_xa@$-3.2:-11"), S(1, "duong_mua", cam="pull_out", at=(.6, .7), fx=W), id="hoi", nhac="nhac_noi_am_anh:-20")
seg(N, "Còn nếu gặp người bị nạn giữa đường, thì đừng bỏ đi. Gọi cấp cứu, rồi ngồi lại với họ. Nhiều khi, họ chỉ cần biết là có người nghe thấy.",
    S(1, "duong_dem", cam="push_in", at=(.6, .6), fx=M), noi(1, "tam_gia", "nha_trong_dem", "sad", x=.56, look=-1, fx=F), B(1, "b_no", cam="push_in"), pause=1.0)
seg(N, """Cảm ơn bạn đã nghe hết chuyện Xe tự quẹo. Nếu bạn từng gặp chuyện kỳ lạ ở quê mình, hoặc có câu chuyện muốn gửi, hãy kể lại cho Bách Quỷ Dạ Hành,
qua địa chỉ email đang hiện trên màn hình, hoặc để lại ở phần bình luận. Biết đâu, chuyện của bạn sẽ là tập tiếp theo.""",
    S(1, "pho_dem", cam="pan_left", fx=V), S(.5, "xe_ngoc_dem", cam="slide_right", at=(.5, .55), fx=("fog", "moon", "vignette"), sfx="xich_xe:-19"), S(.5, "cong_tu_trang", cam="pull_out", at=(.4, .7), fx=("motes", "vignette")), S(1, "duong_xe_bo", cam="pull_out", at=(.5, .6), fx=("fog", "moon", "vignette"), sfx="chuong_xe_xa@$-3:-13"), pause=2.5, id="cam_on")

if __name__ == "__main__":
    xuat(Path(__file__).with_name("script.json"), script(TITLE, LOCATION, VOICES, LABEL))
