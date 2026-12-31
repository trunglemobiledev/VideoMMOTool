// Kho miếng: chạy đủ mọi khuôn trong mieng.js với một sản phẩm khác (kem đánh răng tưởng tượng) để thấy chỉ cần thay lời và vật.
// Chép thư mục này ra ngoài rồi: dung_phim.py xem <bản sao> [--ban sp-truoc] --moi 4
const SP = { ve: 'hop', ten: 'KEM|SẠCH', mau: '#1c4fa3', rong: 300, cao: 318 };
window.PHIM = {
  giong: { ke: ['taian2', 1.0], man: ['ngoc_huyen', 1.02] }, nguoi: { ba: 'bac' }, noi_vong: 'quat_len',
  canh: [
    MO.cam_mua({ id: 'cam_mua', loi: 'Đừng mua *hộp này…*|nếu nhà bạn|*sợ chói mắt!*', sp: SP, lat: { ve: 'am', soi: 1 }, nhan: 'CHÓI LẮM!' }),
    MO.nham({ id: 'nham', ai: 'ba', loi: 'Bác Ba tưởng đây là|*hộp trà!*', sp: SP, tuong: { ve: 'am', co: .7 }, vao: 'quat_len' }),
    MO.bi_mat({ id: 'bi_mat', loi: 'Cái này|nhà nào cũng cần|mà *không ai nhắc!*', sp: SP, vao: 'chop' }),
    MO.bi_mat({ id: 'bi_mat_lo', loi: 'Mở ra coi|*là gì nào!*', sp: SP, lo: true, vao: 'cat' }),
    MO.danh_ngon({ id: 'danh_ngon', loi: 'Đừng bao giờ khinh thường|một bông hoa chưa nở…|à nhầm, *ấm trà!*', lat: { ve: 'am', soi: 1 }, vao: 'quat_trai' }),
    MO.var_({ id: 'var_', loi: 'Khoan!|Pha này|phải *check VAR!*', vao: 'chop', them: { nv: { man: { x: 210, y: 1830, noi: false, co: 1, lam: [[0, { mat: 'soc', tay: 'xoe' }], ['cụm:2', { mat: 'nghi' }]] } } } }),
    MO.hoi_dap({ id: 'hoi_dap', loi: '2016 hỏi:|sau này mình giàu chưa?|2026 trả lời:|*giàu… mì ly!*', lat: { ve: 'mi_ly' }, nam: ['2016', '2026'], nhan: 'GIÀU MÌ', vao: 'quat_len' }),
    MO.dung_hinh({ id: 'dung_hinh', loi: 'Đây là anh Tý.|Nhìn vậy thôi…|*hết pin rồi!*', nhan: 'HẾT PIN!', vao: 'chop' }),
    MIENG.do_toi({ id: 'do_toi', loi: 'Chị đổ tại anh.|Anh đổ tại… *cái ấm!*', vat_: { ve: 'am' }, vao: 'quat_trai' }),
    MIENG.sai_chu({ id: 'sai_chu', nguoi: 'man', ai: ['man', 'ba'], loi: 'Bác ơi,|bác đọc sai *một chữ!*', sai: 'TRÀ', dung: 'KEM', duoi: 'BẠC HÀ', vao: 'quat_len' }),
    MIENG.the_phat({ id: 'the_phat', loi: 'Thẻ đỏ…|cho *cái ấm!*', vat_: { ve: 'am', soi: 1 }, nhan: 'TẠI SÔI TO', vao: 'quat_trai' }),
    MIENG.tua_lai({ id: 'tua_lai', loi: 'Tua lại *sáng nay.*' }),
    RA_SP.tu_vat({ id: 'tu_vat', loi: 'Vậy thì đánh răng đi.|Như [Kem Sạch] này nè.', sp: SP, nhan: 'KEM SẠCH' }),
    RA_SP.goi_lai({ id: 'goi_lai', loi: 'Vẫn là|*hộp hồi nãy:*|[Kem Sạch].', sp: SP, nhan: 'KEM SẠCH', vao: 'quat_trai' }),
    RA_SP.keo_khan({ id: 'keo_khan', loi: 'Dưới khăn|là [Kem Sạch] đó!', sp: SP, nhan: 'KEM SẠCH' }),
  ],
  ban: { 'sp-truoc': { canh: ['cam_mua', 'tua_lai', 'do_toi', 'goi_lai'] }, 'sp-giau': { canh: ['bi_mat', 'do_toi', 'keo_khan'] }, 'sp-sau': { canh: ['danh_ngon', 'do_toi', 'tu_vat'] } },
};
