"use strict";
// Tầng View: chỉ hiển thị và gửi yêu cầu. Mọi quy tắc và quyền đều được máy chủ kiểm tra lại.

const $ = id => document.getElementById(id);
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const so = v => v === null || v === undefined ? "" : v.toFixed(1);
const ngay = s => s ? s.slice(0, 10).split("-").reverse().join("/") : "";
const GVG = "Nhà giáo giảng dạy", GVCT = "Nhà giáo chấm thi", KHOA = "Khoa chuyên môn", PDT = "Phòng ĐT&NCKH";
const TRANG_THAI = [
    ["Khoi_tao", "Nhập điểm TX, ĐK", "Bước 1"], ["Da_xet_dieu_kien", "Đã xét điều kiện thi", "Bước 2"],
    ["Da_ghep_diem_thi", "Đã ghép điểm thi", "Bước 4"], ["Khoa_da_duyet", "Khoa đã ký duyệt", "Bước 5"],
    ["Da_gui_Phong_DTNCKH", "Đã gửi Phòng ĐT&NCKH", "Bước 6"], ["Da_tong_hop", "Đã khóa sổ", "Bước 7"]];
const LOI_DIEM = "Điểm không hợp lệ! Vui lòng nhập số thực từ 0.0 đến 10.0 (tối đa 1 chữ số thập phân).";

let nguoi = null, token = null, ct = null, daSua = false, xemTruoc = null, dangGui = false;

// ---------- Gọi API ----------
class LoiAPI extends Error { constructor(http, d) { super(d.message); this.http = http; this.d = d; } }

async function guiYeuCau(pt, url, than) {
    let r;
    try {
        r = await fetch("/api/v1" + url, {
            method: pt, body: than ? JSON.stringify(than) : undefined,
            headers: { ...(token && { Authorization: "Bearer " + token }), ...(than && { "Content-Type": "application/json" }) }
        });
    } catch {
        throw new LoiAPI(0, { message: "Không thể kết nối đến máy chủ! Dữ liệu chưa được lưu. Vui lòng kiểm tra kết nối và thử lại." });
    }
    if (!r.ok) {
        const d = await r.json().catch(() => ({ message: "Máy chủ gặp lỗi. Vui lòng thử lại." }));
        if (r.status === 401 && token && url !== "/auth/login") {
            // Hết phiên: đăng nhập lại ngay trên màn đang mở để không mất điểm đang gõ, rồi gửi lại yêu cầu
            if (await dangNhapLai(d.message)) return guiYeuCau(pt, url, than);
            if (daSua) d.message = "Chưa lưu vì phiên đăng nhập đã hết. Điểm vừa gõ vẫn còn trên màn hình, bấm lưu lại để đăng nhập.";
            else dangXuat();
        }
        throw new LoiAPI(r.status, d);
    }
    return r;
}
const api = async (pt, url, than) => (await guiYeuCau(pt, url, than)).json();

function dangNhapLai(lyDo) {
    const h = $("hop-dang-nhap-lai");
    $("dnl-ly-do").textContent = `${lyDo} Tài khoản: ${nguoi.ten_dang_nhap}.`;
    $("form-dang-nhap-lai").reset();
    $("dnl-loi").classList.add("hidden");
    h.returnValue = "";
    h.showModal();
    return new Promise(xong => h.addEventListener("close", () => xong(h.returnValue === "xong"), { once: true }));
}
$("dnl-huy").addEventListener("click", () => $("hop-dang-nhap-lai").close());
$("form-dang-nhap-lai").addEventListener("submit", async e => {
    e.preventDefault();
    try {
        const d = await api("POST", "/auth/login", { ten_dang_nhap: nguoi.ten_dang_nhap, mat_khau: $("dnl-mat-khau").value });
        token = d.token;
        sessionStorage.setItem("phien", JSON.stringify({ token, nguoi }));
        $("hop-dang-nhap-lai").close("xong");
    } catch (loi) {
        $("dnl-loi").textContent = loi.message;
        $("dnl-loi").classList.remove("hidden");
    }
});

async function taiTep(url) {
    const r = await guiYeuCau("GET", url), a = document.createElement("a");
    const ten = /filename\*?=(?:UTF-8'')?"?([^";]+)/.exec(r.headers.get("Content-Disposition") || "");
    a.href = URL.createObjectURL(await r.blob());
    a.download = ten ? decodeURIComponent(ten[1]) : "ho_so";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
    return [a.download, r.headers.get("X-Ma-Ho-So")];
}

// ---------- Tiện ích màn hình ----------
function bao(tin, loai = "ok", cuon = true) {
    const o = $("thong-bao");
    o.className = "alert-box alert-" + loai;
    o.textContent = tin;
    if (cuon) o.scrollIntoView({ block: "nearest" });
}
const xoaBao = () => { $("thong-bao").className = "alert-box hidden"; };

function hoi(tieuDe, noiDung, dongY = "Đồng ý", nguyHiem = false) {
    const h = $("hop-thoai");
    $("ht-tieu-de").textContent = tieuDe;
    $("ht-noi-dung").textContent = noiDung;
    $("ht-dong-y").textContent = dongY;
    $("ht-dong-y").className = nguyHiem ? "btn-danger" : "btn-primary";
    h.returnValue = "huy";
    h.showModal();
    return new Promise(xong => h.addEventListener("close", () => xong(h.returnValue === "dong-y"), { once: true }));
}

function hienMan(ten) {
    for (const m of ["man-dang-nhap", "man-danh-sach", "man-phieu", "man-sinh-vien"]) $(m).classList.toggle("hidden", m !== ten);
    $("nguoi-dung").classList.toggle("hidden", !nguoi);
    if (nguoi) {
        $("ten-nguoi-dung").textContent = nguoi.ho_va_ten;
        $("vai-tro").textContent = `${nguoi.vai_tro} (${nguoi.ma_dinh_danh})`;
    }
}
const boThayDoi = () => !daSua || hoi("Có điểm chưa lưu", "Các điểm bạn vừa sửa chưa được lưu. Rời khỏi màn hình này sẽ mất các thay đổi đó.", "Bỏ thay đổi", true);

// ---------- Đăng nhập ----------
function dangXuat() {
    sessionStorage.removeItem("phien");
    nguoi = token = ct = xemTruoc = null;
    daSua = false;
    hienMan("man-dang-nhap");
    $("mat-khau").value = "";
    $("ten-dang-nhap").focus();
}

$("man-dang-nhap").addEventListener("submit", async e => {
    e.preventDefault();
    try {
        const d = await api("POST", "/auth/login", { ten_dang_nhap: $("ten-dang-nhap").value, mat_khau: $("mat-khau").value });
        token = d.token;
        nguoi = d.user;
        sessionStorage.setItem("phien", JSON.stringify({ token, nguoi }));
        $("mat-khau").value = "";
        xoaBao();
        await moDanhSach();
    } catch (loi) { bao(loi.message, "error"); }
});
$("nut-dang-xuat").addEventListener("click", async () => { if (await boThayDoi()) { xoaBao(); dangXuat(); } });
const loiMatKhau = tin => { $("mk-loi").textContent = tin; $("mk-loi").classList.toggle("hidden", !tin); };
$("nut-doi-mat-khau").addEventListener("click", () => { $("form-mat-khau").reset(); loiMatKhau(""); $("hop-mat-khau").showModal(); });
$("mk-huy").addEventListener("click", () => $("hop-mat-khau").close());
$("form-mat-khau").addEventListener("submit", async e => {
    e.preventDefault();
    if ($("mk-moi").value !== $("mk-lai").value) return loiMatKhau("Hai lần nhập mật khẩu mới không giống nhau.");
    try {
        const d = await api("POST", "/auth/doi-mat-khau", { mat_khau_cu: $("mk-cu").value, mat_khau_moi: $("mk-moi").value });
        token = d.token;   // các phiên đăng nhập khác hết hiệu lực, phiên này dùng token mới
        sessionStorage.setItem("phien", JSON.stringify({ token, nguoi }));
        $("form-mat-khau").reset();
        $("hop-mat-khau").close();
        bao(d.message);
    } catch (loi) {
        if (!nguoi) { $("hop-mat-khau").close(); bao(loi.message, "error"); } else loiMatKhau(loi.message);
    }
});
window.addEventListener("beforeunload", e => { if (daSua) e.preventDefault(); });

// ---------- Danh sách phiếu ----------
async function moDanhSach() {
    const { danh_sach: ds } = await api("GET", "/phieu");
    ct = xemTruoc = null;
    daSua = false;
    const dong = ds.map(p => {
        const tt = TRANG_THAI.find(t => t[0] === p.trang_thai);
        const nut = p.ma_phieu
            ? `<button type="button" class="${p.den_luot_toi ? "btn-primary" : "btn-outline"}" data-viec="mo" data-ma="${esc(p.ma_phieu)}">${p.trang_thai === "Khoi_tao" && nguoi.vai_tro === GVG ? "Vào điểm quá trình" : "Mở phiếu"}</button>`
            : `<button type="button" class="btn-primary" data-viec="lap" data-ma="${esc(p.ma_phan_cong)}">Vào điểm quá trình</button>`;
        return `<tr><td class="left">${esc(p.ten_mon)} (${esc(p.ma_mon)})</td><td>${esc(p.ma_lop)}</td><td>${p.si_so}</td>
            <td>HK${p.hoc_ky}, ${esc(p.nam_hoc)}</td><td>${esc(p.ma_phieu || "Chưa lập")}</td>
            <td><span class="badge ${p.is_locked ? "badge-fail" : p.ma_phieu ? "badge-pass" : "badge-wait"}">${esc(tt ? tt[1] : "Chưa lập phiếu")}</span></td>
            <td class="left">${p.den_luot_toi ? '<span class="badge badge-todo">Đến lượt bạn</span> ' : ""}${esc(p.viec_tiep_theo)}${p.nguoi_lam_tiep && !p.den_luot_toi ? ` (${esc(p.nguoi_lam_tiep)})` : ""}</td>
            <td>${nut}</td></tr>`;
    }).join("");
    $("man-danh-sach").innerHTML = `<div class="top-bar"><h2>${nguoi.vai_tro === PDT ? "Phiếu kết quả học tập toàn trường" : "Lớp/Môn học bạn được phân công"}</h2>
        ${nguoi.vai_tro === PDT ? '<button type="button" class="btn-outline" data-viec="sinh-vien">Quản lý sinh viên</button>' : ""}</div>
        <div class="table-responsive"><table><thead><tr><th>Môn học</th><th>Lớp</th><th>Sĩ số</th><th>Học kỳ</th><th>Mã phiếu</th><th>Trạng thái</th><th>Việc tiếp theo</th><th></th></tr></thead>
        <tbody>${dong || '<tr><td colspan="8" class="trong">Bạn chưa được phân công phiếu nào.</td></tr>'}</tbody></table></div>`;
    hienMan("man-danh-sach");
}

// ---------- Quản lý sinh viên (Phòng ĐT&NCKH) ----------
let qlsv = null, svDangSua = null;

async function moSinhVien(maLop = "") {
    qlsv = await api("GET", "/sinh-vien" + (maLop ? "?ma_lop=" + encodeURIComponent(maLop) : ""));
    const chon = qlsv.lop.map(l => `<option value="${esc(l.ma_lop)}" ${l.ma_lop === qlsv.ma_lop ? "selected" : ""}>${esc(l.ma_lop)}: ${esc(l.ten_lop)} (${l.dang_hoc} đang học)</option>`).join("");
    const dong = qlsv.sinh_vien.map((s, i) => `<tr data-sv="${esc(s.ma_sv)}"><td>${i + 1}</td><td><strong>${esc(s.ma_sv)}</strong></td><td class="left">${esc(s.ho_dem)}</td><td class="left">${esc(s.ten_sv)}</td>
        <td>${ngay(s.ngay_sinh)}</td><td><span class="badge ${s.trang_thai_hoc_tap === "Đang học" ? "badge-pass" : "badge-wait"}">${esc(s.trang_thai_hoc_tap)}</span></td>
        <td><button type="button" class="btn-link" data-viec="sv-sua" data-ma="${esc(s.ma_sv)}">Sửa</button></td></tr>`).join("");
    $("man-sinh-vien").innerHTML = `
        <div class="top-bar"><button type="button" class="btn-outline" data-viec="ve-danh-sach">← Danh sách phiếu</button>
            <button type="button" class="btn-primary" data-viec="sv-them">Thêm sinh viên</button></div>
        <h2>Quản lý sinh viên</h2>
        <div class="top-bar"><select id="chon-lop" aria-label="Chọn lớp">${chon}</select></div>
        <div class="table-responsive"><table><thead><tr><th>TT</th><th>MSSV</th><th>Họ đệm</th><th>Tên</th><th>Ngày sinh</th><th>Trạng thái học tập</th><th></th></tr></thead>
        <tbody>${dong || '<tr><td colspan="7" class="trong">Lớp chưa có sinh viên.</td></tr>'}</tbody></table></div>
        <p class="sub-note">Thay đổi sĩ số chỉ áp dụng cho phiếu chưa chốt danh sách dự thi. Sinh viên nghỉ học thì chuyển sang “Thôi học”, hệ thống không xóa sinh viên.</p>`;
    hienMan("man-sinh-vien");
}

function moHopSinhVien(s) {
    svDangSua = s ? s.ma_sv : null;
    $("form-sinh-vien").reset();
    $("sv-loi").classList.add("hidden");
    $("sv-tieu-de").textContent = s ? "Sửa thông tin sinh viên" : "Thêm sinh viên vào lớp " + qlsv.ma_lop;
    $("sv-ma").value = s ? s.ma_sv : "";
    $("sv-ma").readOnly = !!s;
    $("sv-ho-dem").value = s ? s.ho_dem : "";
    $("sv-ten").value = s ? s.ten_sv : "";
    $("sv-ngay-sinh").value = s ? s.ngay_sinh : "";
    $("sv-khung-tt").classList.toggle("hidden", !s);
    if (s) $("sv-trang-thai").value = s.trang_thai_hoc_tap;
    $("hop-sinh-vien").showModal();
}

$("sv-huy").addEventListener("click", () => $("hop-sinh-vien").close());
$("man-sinh-vien").addEventListener("change", async e => {
    if (e.target.id !== "chon-lop") return;
    xoaBao();
    try { await moSinhVien(e.target.value); } catch (loi) { bao(loi.message, "error"); }
});
$("form-sinh-vien").addEventListener("submit", async e => {
    e.preventDefault();
    const than = { ho_dem: $("sv-ho-dem").value, ten_sv: $("sv-ten").value, ngay_sinh: $("sv-ngay-sinh").value };
    try {
        const d = svDangSua
            ? await api("PUT", "/sinh-vien/" + encodeURIComponent(svDangSua), { ...than, trang_thai_hoc_tap: $("sv-trang-thai").value })
            : await api("POST", "/sinh-vien", { ...than, ma_sv: $("sv-ma").value, ma_lop: qlsv.ma_lop });
        $("hop-sinh-vien").close();
        await moSinhVien(qlsv.ma_lop);
        bao(d.message);
    } catch (loi) {
        if (!nguoi) { $("hop-sinh-vien").close(); return bao(loi.message, "error"); }
        $("sv-loi").textContent = loi.message;
        $("sv-loi").classList.remove("hidden");
    }
});

// ---------- Màn hình phiếu ----------
async function moPhieu(ma) {
    const d = await api("GET", "/phieu/" + encodeURIComponent(ma));
    ct = d;
    daSua = false;
    xemTruoc = null;
    // ô nhập giữ dạng chữ để không mất dữ liệu người dùng đang gõ dở
    for (const s of d.sinh_vien) s.o = { TX: s.tx.map(so), DK: s.dk.map(so), THI_L1: [so(s.thi1)], THI_L2: [so(s.thi2)], ghi_chu: s.ghi_chu };
    vePhieu();
    hienMan("man-phieu");
}

const chuan = t => t.trim().replace(",", ".");
const hopLe = t => t === "" || (/^\d{1,2}(\.\d)?$/.test(t) && Number(t) <= 10);

// TBC = (TX_tb + 2·ĐK_tb) / 3, tính bằng số nguyên (phần mười) để làm tròn giống hệt máy chủ
function tinhTBC(s) {
    const lay = l => s.o[l].filter(t => t !== "");
    const tx = lay("TX"), dk = lay("DK");
    if (!tx.length || !dk.length || ![...tx, ...dk].every(hopLe)) return null;
    const tong = a => a.reduce((x, y) => x + Math.round(Number(y) * 10), 0);
    const tu = tong(tx) * dk.length + 2 * tong(dk) * tx.length, mau = 3 * tx.length * dk.length;
    return Math.floor((2 * tu + mau) / (2 * mau)) / 10;
}

function oDiem(i, loai, j, sua) {
    const s = ct.sinh_vien[i], v = s.o[loai][j];
    if (loai.startsWith("THI") && s.dat === false) return '<input class="score-input banned" value="Cấm thi" disabled aria-label="Cấm thi">';
    const ten = { TX: "thường xuyên", DK: "định kỳ", THI_L1: "thi Lần 1", THI_L2: "thi Lần 2" }[loai];
    return `<input class="score-input${hopLe(v) ? "" : " loi"}" inputmode="decimal" maxlength="5" value="${esc(v)}" data-i="${i}" data-loai="${loai}" data-j="${j}"
        ${sua ? "" : "disabled"} aria-label="Điểm ${ten}${loai.length === 2 ? " " + (j + 1) : ""}, ${esc(s.ho_va_ten)}">`;
}

function oXetThi(s) {
    const tbc = s.dat === null ? tinhTBC(s) : s.tbc, dat = s.dat === null ? (tbc === null ? null : tbc >= 5) : s.dat;
    return [`<strong>${tbc === null ? "—" : so(tbc)}</strong>`,
        dat === null ? '<span class="badge badge-wait">Chưa xét</span>' : dat ? '<span class="badge badge-pass">Đạt</span>' : '<span class="badge badge-fail">KĐ (Cấm thi)</span>'];
}

/** Vì sao người đang xem chưa (hoặc không còn) nhập được điểm, và phải chờ ai. */
function lyDoKhoa() {
    const { phieu: p, quyen: q } = ct, tt = p.trang_thai;
    if (p.is_locked || q.nhap_qua_trinh || q.nhap_thi.length) return "";
    if (nguoi.vai_tro === GVCT) {
        if (tt === "Khoi_tao") return "Chưa nhập được điểm thi: Nhà giáo giảng dạy chưa chốt danh sách dự thi (Bước 2).";
        if (tt === "Da_ghep_diem_thi") return "Không sửa được điểm thi: Nhà giáo giảng dạy đã tổng hợp kết quả Môn học. Chỉ sửa được khi Khoa chuyên môn trả lại phiếu.";
        return "Không sửa được điểm thi: Khoa chuyên môn đã ký duyệt phiếu.";
    }
    if (nguoi.vai_tro === GVG) {
        const goc = "Phiếu điểm đã được nộp/khóa sổ, không thể chỉnh sửa: danh sách dự thi đã chốt nên điểm thường xuyên và định kỳ chỉ còn xem.";
        return tt === "Da_xet_dieu_kien" ? goc + " Đang chờ Nhà giáo chấm thi ghép điểm thi." : goc;
    }
    if (nguoi.vai_tro === KHOA && !q.duyet && ["Khoi_tao", "Da_xet_dieu_kien", "Da_ghep_diem_thi"].includes(tt))
        return "Chưa ký duyệt được: Nhà giáo giảng dạy chưa ký xác nhận gửi phiếu lên Khoa chuyên môn.";
    if (nguoi.vai_tro === PDT && !q.khoa_so) return "Chưa khóa sổ được: Nhà giáo giảng dạy chưa bàn giao phiếu bản gốc (Bước 6).";
    return "";
}

function vePhieu() {
    const { phieu: p, sinh_vien: ds, quyen: q, thong_ke: tk } = ct;
    const vt = TRANG_THAI.findIndex(t => t[0] === p.trang_thai);
    const thang = TRANG_THAI.map(([ma, ten, buoc], i) => `<li class="fsm-step ${i < vt ? "done" : i === vt ? (p.is_locked ? "locked-final" : "active") : ""}"
        ${i === vt ? 'aria-current="step"' : ""}>${buoc}: ${esc(ten)}<small>${ma}</small></li>`).join("");

    const dong = ds.map((s, i) => {
        const [tbc, xet] = oXetThi(s), thi = q.nhap_thi;
        return `<tr class="${s.dat === false ? "row-banned" : ""}" data-sv="${esc(s.ma_sv)}"><td>${i + 1}</td><td><strong>${esc(s.ma_sv)}</strong></td><td class="name-col">${esc(s.ho_va_ten)}</td>
            <td><div class="multi-score">${[0, 1].map(j => oDiem(i, "TX", j, q.nhap_qua_trinh)).join("")}</div></td>
            <td><div class="multi-score">${[0, 1, 2, 3].map(j => oDiem(i, "DK", j, q.nhap_qua_trinh)).join("")}</div></td>
            <td class="o-tbc">${tbc}</td><td class="o-xet">${xet}</td>
            <td>${oDiem(i, "THI_L1", 0, thi.includes(1))}</td><td>${oDiem(i, "THI_L2", 0, thi.includes(2))}</td>
            <td><strong>${so(s.tong_ket) || "—"}</strong></td><td><strong class="${s.diem_chu === "F" ? "diem-f" : ""}">${s.diem_chu || "—"}</strong></td><td>${so(s.thang_4) || "—"}</td>
            <td class="left">${thi.length && s.dat ? `<input class="note-input" list="goi-y-ghi-chu" maxlength="255" value="${esc(s.o.ghi_chu)}" data-i="${i}" data-loai="ghi_chu" aria-label="Ghi chú, ${esc(s.ho_va_ten)}">` : esc(s.ghi_chu)}</td></tr>`;
    }).join("");

    const the = c => `<div class="stat-card">Loại ${c}<b>${tk ? tk["loai_" + c].so_luong : "—"}</b>${tk ? tk["loai_" + c].ty_le : "Chưa tổng hợp"}</div>`;
    const ky = (ten, ai, luc, cho) => `<div><strong>${ten}</strong><br>${esc(ai)}<br>${luc ? `<span class="da-ky">✓ ${luc}</span>` : `<span class="chua-ky">${cho}</span>`}</div>`;

    $("man-phieu").innerHTML = `
        <div class="top-bar"><button type="button" class="btn-outline" data-viec="ve-danh-sach">← Danh sách phiếu</button>
            <span>Việc tiếp theo: <strong>${esc(ct.viec_tiep_theo)}</strong>${ct.nguoi_lam_tiep ? ` (${esc(ct.nguoi_lam_tiep)})` : ""}</span></div>
        <div class="class-info"><span>Mã phiếu: <b>${esc(p.ma_phieu)}</b></span><span>Môn học: <b>${esc(p.ten_mon)} (${esc(p.ma_mon)}), ${p.so_tin_chi} tín chỉ</b></span>
            <span>Lớp: <b>${esc(p.ma_lop)}</b></span><span>Học kỳ: <b>${p.hoc_ky}, ${esc(p.nam_hoc)}</b></span><span>Khoa: <b>${esc(p.ten_khoa)}</b></span>
            <span>Nhà giáo giảng dạy: <b>${esc(p.ten_gvg)}</b></span></div>
        <ol class="fsm-bar">${thang}</ol>
        ${p.is_locked ? `<div class="locked-banner"><span>ĐÃ KHÓA SỔ VĨNH VIỄN (READ-ONLY): ${esc(p.ten_chuyen_vien)}, Phòng ĐT&NCKH, chốt ngày ${ngay(p.ngay_tong_hop)}.</span>
            <button type="button" class="btn-outline" data-viec="thu-sua">Thử sửa sau khóa sổ</button></div>` : ""}
        ${p.bi_tra_lai && !p.da_xac_nhan_gvg ? `<div class="alert-box alert-warn">Khoa chuyên môn trả lại phiếu để rà soát. Lý do: “${esc(p.y_kien_khoa_duyet)}”</div>` : ""}
        ${lyDoKhoa() ? `<div class="alert-box alert-info" id="ly-do-khoa">${lyDoKhoa()}</div>` : ""}
        <h2>Phiếu ghi kết quả học tập (BM/QLĐ/ĐTNCKH/03)</h2>
        <div class="table-responsive"><table><thead>
            <tr><th rowspan="2">TT</th><th rowspan="2">MSSV</th><th rowspan="2">Họ và tên</th><th rowspan="2">Điểm KT thường xuyên<small>Hệ số 1</small></th><th rowspan="2">Điểm KT định kỳ<small>Hệ số 2</small></th>
                <th rowspan="2">Điểm TBC<small>Hệ số 0,4</small></th><th rowspan="2">Điều kiện<br>dự thi</th><th colspan="2">Điểm thi kết thúc<small>Hệ số 0,6</small></th>
                <th rowspan="2">Điểm TK<small>Thang 10</small></th><th rowspan="2">Điểm<br>chữ</th><th rowspan="2">Thang 4</th><th rowspan="2">Ghi chú</th></tr>
            <tr class="sub-head"><th>Lần 1</th><th>Lần 2</th></tr></thead><tbody>${dong || '<tr><td colspan="13" class="trong">Lớp chưa có sinh viên.</td></tr>'}</tbody></table></div>
        <datalist id="goi-y-ghi-chu"><option value="Vắng thi"><option value="Thi lại Lần 2"></datalist>
        <p class="sub-note">TBC = (TX trung bình + 2 × ĐK trung bình) / 3, từ 5.0 trở lên được dự thi. Điểm TK = 0,4 × TBC + 0,6 × điểm thi (ưu tiên Lần 2). Nhấn Tab hoặc Enter để chuyển ô.</p>
        <div id="khung-viec"></div>
        <div class="stats-panel"><h3>% Xếp hạng theo điểm chữ</h3><div class="stats-grid">${[..."ABCDF"].map(the).join("")}<div class="stat-card">Tổng số<b>${ds.length}</b>sinh viên</div></div>
            <div class="signatures">${ky(GVG, p.ten_gvg, p.ngay_gvg_xac_nhan && "Đã ký xác nhận " + ngay(p.ngay_gvg_xac_nhan), "Chưa ký xác nhận")}
                ${ky(KHOA, p.ten_nguoi_duyet, p.ngay_khoa_duyet && "Đã ký duyệt " + ngay(p.ngay_khoa_duyet), "Chưa ký duyệt")}
                ${ky(esc(PDT), p.ten_chuyen_vien, p.is_locked && "Đã khóa sổ " + ngay(p.ngay_tong_hop), "Chưa khóa sổ")}</div></div>
        <div class="bottom-grid"><section class="sub-card"><h3>Hồ sơ lưu trữ BM/03 (tối thiểu 10 năm)</h3><div class="table-responsive cuon"><table><thead><tr><th>Mã hồ sơ</th><th>Định dạng</th><th>Người xuất</th><th>Ngày xuất</th><th></th></tr></thead>
                <tbody>${ct.ho_so.map(h => `<tr><td>${esc(h.ma_ho_so)}</td><td>${h.dinh_dang}</td><td>${esc(h.vai_tro_xuat)}</td><td>${ngay(h.ngay_xuat)} ${h.ngay_xuat.slice(11, 16)}</td>
                    <td>${nguoi.vai_tro === GVCT ? "" : `<button type="button" class="btn-link" data-viec="tai-lai" data-ma="${esc(h.ma_ho_so)}">Tải lại</button>`}</td></tr>`).join("") || '<tr><td colspan="5" class="trong">Chưa có hồ sơ nào được xuất.</td></tr>'}</tbody></table></div></section>
            <section class="sub-card"><h3>Nhật ký thao tác</h3><div class="table-responsive cuon"><table><thead><tr><th>Thời gian</th><th>Người thực hiện</th><th>Bước</th><th>Hành động</th></tr></thead>
                <tbody>${ct.nhat_ky.map(n => `<tr><td>${ngay(n.thoi_gian)} ${n.thoi_gian.slice(11, 16)}</td><td class="left">${esc(n.vai_tro)} (${esc(n.ten_dang_nhap)})</td><td class="left">${esc(n.buoc_quy_trinh)}</td>
                    <td class="left">${esc(n.hanh_dong)}${n.ghi_chu ? `<br><small>${esc(n.ghi_chu)}</small>` : ""}</td></tr>`).join("") || '<tr><td colspan="4" class="trong">Chưa có thao tác nào.</td></tr>'}</tbody></table></div></section></div>`;
    veKhungViec();
}

function veKhungViec() {
    const q = ct.quyen, p = ct.phieu, coLoi = !!document.querySelector("#man-phieu .loi");
    const nut = (viec, chu, lop = "btn-primary", tat = false) => `<button type="button" class="${lop}" data-viec="${viec}" ${tat ? "disabled" : ""}>${chu}</button>`;
    const khung = [];
    if (q.nhap_qua_trinh) khung.push(["Bước 1 và 2: Nhập điểm, xét điều kiện thi",
        (xemTruoc ? `<p>Tổng số <b>${xemTruoc.tong_so_sv}</b> sinh viên: <span class="badge badge-pass">${xemTruoc.so_luong_dat} Đạt</span> <span class="badge badge-fail">${xemTruoc.so_luong_khong_dat} Không đạt</span></p>` : "") +
        `<div class="btn-group">${nut("luu-diem", "Lưu bảng điểm", "btn-primary", coLoi)}${nut("xet-thi", "Tính TBC &amp; Xét điều kiện thi", "btn-outline", coLoi)}
        ${nut("chot", "Xác nhận chốt danh sách dự thi", "btn-success", !xemTruoc || daSua)}</div>`]);
    if (q.nhap_thi.length) khung.push(["Bước 4: Ghép điểm thi kết thúc", `<p>Sinh viên vắng thi ghi 0.0 và ghi chú “Vắng thi”. Ô “Cấm thi” không nhập được.</p><div class="btn-group">${nut("ghep", "Lưu điểm thi kết thúc", "btn-primary", coLoi)}</div>`]);
    if (q.tong_hop) khung.push(["Bước 4 và 5: Tổng hợp kết quả, ký xác nhận",
        `<div class="btn-group">${nut("tong-hop", p.da_tong_hop_mon ? "Tổng hợp lại" : "Tổng hợp kết quả Môn học", p.da_tong_hop_mon ? "btn-outline" : "btn-primary")}${nut("xac-nhan", "Ký xác nhận, gửi Khoa chuyên môn", "btn-success", !q.xac_nhan)}</div>`]);
    if (q.duyet) khung.push(["Bước 5: Ký duyệt điểm Môn học", `<label for="y-kien">Ý kiến của Khoa chuyên môn (bắt buộc khi trả lại phiếu)</label><textarea id="y-kien" rows="2" maxlength="2000"></textarea>
        <div class="btn-group">${nut("duyet", "Ký duyệt", "btn-success")}${nut("tra-lai", "Trả lại phiếu", "btn-danger")}</div>`]);
    if (q.ban_giao) khung.push(["Bước 6: Nhập điểm Môn học", `<p>Khoa chuyên môn đã ký duyệt ngày ${ngay(p.ngay_khoa_duyet)}. Nộp phiếu bản gốc về Phòng ĐT&amp;NCKH rồi xác nhận.</p><div class="btn-group">${nut("ban-giao", "Xác nhận bàn giao bản gốc về Phòng ĐT&amp;NCKH", "btn-success")}</div>`]);
    if (q.khoa_so) khung.push(["Bước 7: Tổng hợp điểm", `<p>Nhà giáo giảng dạy đã bàn giao bản gốc ngày ${ngay(p.ngay_gui_phong_dtnckh)}. Đối soát bảng điểm với bản gốc trước khi khóa sổ.</p><div class="btn-group">${nut("khoa-so", "Tổng hợp điểm &amp; Khóa sổ vĩnh viễn", "btn-danger")}</div>`]);
    const xuat = [];
    if (nguoi.vai_tro !== GVCT) for (const [d, t] of [["excel", "Excel"], ["pdf", "PDF"]]) xuat.push(`<button type="button" class="btn-primary" data-viec="xuat" data-ma="xuat-${d}" ${q.xuat_bm03 ? "" : 'disabled title="Cần Khoa chuyên môn ký duyệt trước"'}>Xuất BM/03 ${t}</button>`);
    if (q.xuat_du_thi) for (const [d, t] of [["excel", "Excel"], ["pdf", "PDF"]]) xuat.push(`<button type="button" class="btn-outline" data-viec="xuat" data-ma="danh-sach-du-thi-${d}">Danh sách dự thi ${t}</button>`);
    if (q.xuat_so_tay) for (const b of ["BM01", "BM02"]) for (const [d, t] of [["excel", "Excel"], ["pdf", "PDF"]]) xuat.push(`<button type="button" class="btn-outline" data-viec="xuat" data-ma="xuat-${d}" data-bm="${b}">${b.replace("BM", "BM/")} ${t}</button>`);
    if (xuat.length) khung.push([nguoi.vai_tro === GVCT ? "In danh sách" : "Bước 10: Lưu trữ, xuất biểu mẫu", `<div class="btn-group">${xuat.join("")}</div>`]);
    const cu = $("y-kien")?.value;
    $("khung-viec").innerHTML = khung.map(([t, n]) => `<section class="step-panel"><h3>${t}</h3>${n}</section>`).join("");
    if (cu && $("y-kien")) $("y-kien").value = cu;
}

// ---------- Nhập điểm kiểu bảng tính ----------
$("man-phieu").addEventListener("input", e => {
    const { i, loai, j } = e.target.dataset;
    if (i === undefined) return;
    const s = ct.sinh_vien[i];
    daSua = true;
    if (loai === "ghi_chu") { s.o.ghi_chu = e.target.value; return; }
    s.o[loai][j] = chuan(e.target.value);
    e.target.classList.remove("thieu");
    e.target.classList.toggle("loi", !hopLe(s.o[loai][j]));
    if (loai === "TX" || loai === "DK") {
        xemTruoc = null;
        const tr = e.target.closest("tr"), [tbc, xet] = oXetThi(s);
        tr.querySelector(".o-tbc").innerHTML = tbc;
        tr.querySelector(".o-xet").innerHTML = xet;
        tr.classList.toggle("row-banned", xet.includes("badge-fail"));
    }
    veKhungViec();
    if (document.querySelector("#man-phieu .loi")) bao(LOI_DIEM, "error", false);
    else if ($("thong-bao").textContent === LOI_DIEM) xoaBao();
});
$("man-phieu").addEventListener("focusin", e => { if (e.target.matches(".score-input")) e.target.select(); });
$("man-phieu").addEventListener("change", e => {   // 8 thành 8.0, 7,5 thành 7.5
    const { i, loai, j } = e.target.dataset;
    if (i === undefined || loai === "ghi_chu") return;
    const o = ct.sinh_vien[i].o[loai];
    if (o[j] !== "" && hopLe(o[j])) o[j] = Number(o[j]).toFixed(1);
    e.target.value = o[j];
});
$("man-phieu").addEventListener("keydown", e => {
    if (!e.target.matches(".score-input, .note-input") || !["Enter", "ArrowDown", "ArrowUp"].includes(e.key)) return;
    if (e.target.matches(".note-input") && e.key !== "Enter") return;
    e.preventDefault();
    const { i, loai, j } = e.target.dataset, buoc = e.key === "ArrowUp" ? -1 : 1;
    for (let k = Number(i) + buoc; k >= 0 && k < ct.sinh_vien.length; k += buoc) {
        const o = document.querySelector(`#man-phieu input[data-i="${k}"][data-loai="${loai}"]${j === undefined ? "" : `[data-j="${j}"]`}:not(:disabled)`);
        if (o) return o.focus();
    }
});

// Chỉ gửi ô đã sửa, kèm điểm lúc mở phiếu (diem_cu) để máy chủ phát hiện người khác vừa đổi ô đó
const soHoacNull = v => v === "" ? null : Number(v);
const diemGoc = (s, l) => ({ TX: s.tx, DK: s.dk, THI_L1: [s.thi1], THI_L2: [s.thi2] })[l];
const dauDiem = (s, l, j) => ({ ma_sv: s.ma_sv, loai_diem: l, lan_kiem_tra: j + 1, diem_so: soHoacNull(s.o[l][j]), diem_cu: diemGoc(s, l)[j] });
const thuDiem = (s, ds) => ds.flatMap(l => s.o[l].map((_, j) => dauDiem(s, l, j))).filter(d => d.diem_so !== d.diem_cu);

const luuQuaTrinh = () => api("PUT", "/nha-giao-giang-day/diem-thuong-xuyen-dinh-ky", { ma_phieu: ct.phieu.ma_phieu, danh_sach_dau_diem: ct.sinh_vien.flatMap(s => thuDiem(s, ["TX", "DK"])) });

function danhDauThieu(ds, loai) {
    for (const ma of ds) for (const l of loai) {
        const o = document.querySelector(`tr[data-sv="${CSS.escape(ma)}"] input[data-loai="${l}"]`);
        if (o && !ct.sinh_vien[o.dataset.i].o[l].some(v => v !== "")) o.classList.add("thieu");
    }
    document.querySelector(".thieu")?.focus();
}

// ---------- Các việc theo nút bấm ----------
const VIEC = {
    mo: b => moPhieu(b.dataset.ma),
    lap: async b => moPhieu((await api("POST", "/nha-giao-giang-day/lap-phieu", { ma_phan_cong: b.dataset.ma })).ma_phieu),
    "ve-danh-sach": async () => { if (await boThayDoi()) { await moDanhSach(); } },
    "sinh-vien": () => moSinhVien(),
    "sv-them": () => moHopSinhVien(null),
    "sv-sua": b => moHopSinhVien(qlsv.sinh_vien.find(s => s.ma_sv === b.dataset.ma)),
    "luu-diem": () => lam(async () => (await luuQuaTrinh()).message),
    "xet-thi": async () => {
        if (daSua) { await luuQuaTrinh(); await moPhieu(ct.phieu.ma_phieu); }
        try {
            xemTruoc = await api("POST", "/nha-giao-giang-day/xet-dieu-kien-thi", { ma_phieu: ct.phieu.ma_phieu, chi_xem_truoc: true });
            veKhungViec();
            bao(`Đã tính TBC: ${xemTruoc.so_luong_dat} Đạt, ${xemTruoc.so_luong_khong_dat} Không đạt. Kiểm tra lại rồi xác nhận chốt danh sách dự thi.`, "info");
        } catch (loi) { bao(loi.message, "error"); danhDauThieu(loi.d.danh_sach_thieu || [], ["TX", "DK"]); }
    },
    chot: async () => {
        if (await hoi("Chốt danh sách dự thi", "Bạn có chắc chắn muốn chốt danh sách dự thi? Sau khi chốt, điểm quá trình sẽ được khóa và danh sách sẽ được chuyển sang khâu thi kết thúc môn.", "Chốt danh sách"))
            await lam(async () => (await api("POST", "/nha-giao-giang-day/xet-dieu-kien-thi", { ma_phieu: ct.phieu.ma_phieu })).message);
    },
    ghep: () => lam(async () => {
        const loai = ct.quyen.nhap_thi.map(l => "THI_L" + l);
        const ds = ct.sinh_vien.filter(s => s.dat).flatMap(s => {
            const doi = thuDiem(s, loai);
            if (s.o.ghi_chu === s.ghi_chu) return doi;
            return (doi.length ? doi : [dauDiem(s, loai[0], 0)]).map(d => ({ ...d, ghi_chu: s.o.ghi_chu }));
        });
        return (await api("PUT", "/nha-giao-cham-thi/ghep-diem-thi", { ma_phieu: ct.phieu.ma_phieu, danh_sach_dau_diem_thi: ds })).message;
    }),
    "tong-hop": async () => {
        try { await lam(async () => (await api("POST", "/nha-giao-giang-day/tong-hop-ket-qua-hoc-tap", { ma_phieu: ct.phieu.ma_phieu })).message); }
        catch (loi) { bao(loi.message, "error"); danhDauThieu(loi.d?.danh_sach_thieu || [], ["THI_L1"]); }
    },
    "xac-nhan": async () => {
        if (await hoi("Ký xác nhận, gửi Khoa chuyên môn", "Sau khi ký xác nhận, phiếu được chuyển lên Khoa chuyên môn để ký duyệt.", "Ký xác nhận"))
            await lam(async () => (await api("POST", "/nha-giao-giang-day/xac-nhan-gui-khoa", { ma_phieu: ct.phieu.ma_phieu, xac_nhan_gvg: true })).message);
    },
    duyet: async () => {
        const y = $("y-kien").value;
        if (await hoi("Ký duyệt điểm Môn học", `Khoa chuyên môn ký duyệt phiếu ${ct.phieu.ma_phieu}?`, "Ký duyệt"))
            await lam(async () => (await api("PUT", "/khoa-chuyen-mon/phe-duyet", { ma_phieu: ct.phieu.ma_phieu, xac_nhan: true, y_kien_khoa_duyet: y })).message);
    },
    "tra-lai": async () => {
        const o = $("y-kien");
        try { await lam(async () => (await api("PUT", "/khoa-chuyen-mon/phe-duyet", { ma_phieu: ct.phieu.ma_phieu, xac_nhan: false, y_kien_khoa_duyet: o.value })).message); }
        catch (loi) { bao(loi.message, "error"); o.focus(); }
    },
    "ban-giao": async () => {
        if (await hoi("Bàn giao phiếu bản gốc", "Xác nhận bạn đã nộp Phiếu kết quả học tập bản gốc, có đủ chữ ký của Khoa chuyên môn, về Phòng ĐT&NCKH?", "Xác nhận bàn giao"))
            await lam(async () => (await api("POST", "/nha-giao-giang-day/gui-phieu-ve-phong-dtnckh", { ma_phieu: ct.phieu.ma_phieu, ghi_chu_ban_giao: "Đã nộp phiếu bản gốc có đủ chữ ký." })).message);
    },
    "khoa-so": async () => {
        if (await hoi("Khóa sổ vĩnh viễn", `CẢNH BÁO: Sau khi chốt tổng hợp, phiếu ${ct.phieu.ma_phieu} sẽ bị khóa sổ vĩnh viễn và không ai có thể chỉnh sửa nữa. Bạn chắc chắn muốn chốt?`, "Khóa sổ", true))
            await lam(async () => (await api("POST", "/phong-dtnckh/tong-hop-diem-len-phan-mem", { ma_phieu: ct.phieu.ma_phieu, xac_nhan_khoa_so: true })).message);
    },
    "thu-sua": async () => {   // minh họa AC-10: gửi một yêu cầu sửa thật để máy chủ từ chối
        const m = { ma_phieu: ct.phieu.ma_phieu };
        const [pt, url, them] = {
            [GVG]: ["PUT", "/nha-giao-giang-day/diem-thuong-xuyen-dinh-ky", { danh_sach_dau_diem: [] }],
            [GVCT]: ["PUT", "/nha-giao-cham-thi/ghep-diem-thi", { danh_sach_dau_diem_thi: [] }],
            [KHOA]: ["PUT", "/khoa-chuyen-mon/phe-duyet", { xac_nhan: false, y_kien_khoa_duyet: "Thử sửa" }],
            [PDT]: ["POST", "/phong-dtnckh/tong-hop-diem-len-phan-mem", { xac_nhan_khoa_so: true }]
        }[nguoi.vai_tro];
        try { await api(pt, url, { ...m, ...them }); } catch (loi) { bao(`${loi.http}: ${loi.message}`, "error"); }
    },
    xuat: async b => {
        const [ten, ma] = await taiTep(`/ho-so/${b.dataset.ma}?ma_phieu=${encodeURIComponent(ct.phieu.ma_phieu)}${b.dataset.bm ? "&bieu_mau=" + b.dataset.bm : ""}`);
        if (ma && !daSua) await moPhieu(ct.phieu.ma_phieu);
        bao(`Đã xuất ${ten}${ma ? ` và lưu vào hồ sơ ${ma} (10 năm)` : ""}.`);
    },
    "tai-lai": async b => bao(`Đã tải lại ${(await taiTep("/ho-so/tai-lai/" + encodeURIComponent(b.dataset.ma)))[0]}.`)
};

/** Thực hiện một thao tác ghi rồi nạp lại phiếu từ máy chủ. */
async function lam(viec) {
    const tin = await viec();
    daSua = false;
    await moPhieu(ct.phieu.ma_phieu);
    bao(tin);
}

document.addEventListener("click", async e => {
    const b = e.target.closest("[data-viec]");
    if (!b || dangGui) return;
    dangGui = true;
    if (b.dataset.viec !== "ve-danh-sach") xoaBao();
    try {
        await VIEC[b.dataset.viec](b);
        if (["mo", "lap", "ve-danh-sach"].includes(b.dataset.viec)) { xoaBao(); window.scrollTo(0, 0); }
    } catch (loi) { bao(loi.message, "error"); } finally { dangGui = false; }
});

// ---------- Khởi động ----------
(async () => {
    const phien = JSON.parse(sessionStorage.getItem("phien") || "null");
    if (!phien) return hienMan("man-dang-nhap");
    ({ token, nguoi } = phien);
    try { await moDanhSach(); } catch (loi) { if (nguoi) hienMan("man-danh-sach"); bao(loi.message, "error"); }
})();
