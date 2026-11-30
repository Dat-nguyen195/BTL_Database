import {api, code} from './services/api.js';
const $ = selector => document.querySelector(selector);
let user;
const keys = new Map();
function value(id) { return Object.fromEntries(new FormData($(id))); }
const labels={MaPhien:'Mã phiên',MaMay:'Máy',MaNguoiChoi:'Hội viên',MaDonHang:'Mã đơn',MaPhieuKho:'Mã phiếu',MaDichVu:'Mã dịch vụ',TenDichVu:'Dịch vụ',SoLuong:'Số lượng',DonGiaBan:'Đơn giá',ThanhTien:'Thành tiền',TongTien:'Tổng tiền',SoDuVi:'Số dư ví',SoDuKhaDung:'Có thể chi',TienGiuCho:'Tiền giờ giữ chỗ',CanUseUntil:'Hạn dùng',PhiHienTai:'Tiền giờ hiện tại',TrangThaiPhien:'Trạng thái phiên',TrangThaiPhucVu:'Phục vụ',TrangThaiThanhToan:'Thanh toán',TrangThaiPhieu:'Trạng thái phiếu',ThoiDiemBatDau:'Bắt đầu',ThoiDiemKetThuc:'Kết thúc',ThoiDiemThanhToan:'Đã thu lúc',TongDoanhThu:'Tổng doanh thu',LoaiDoanhThu:'Nguồn thu',TongTienGio:'Tiền giờ',TienNhan:'Tiền nhận',TienHoan:'Tiền hoàn',DonGiaGioApDung:'Giá giờ',TienNapTruoc:'Tiền nạp trước',TongTienTamTinh:'Tiền giờ tích lũy',TenMay:'Tên máy',TenDangNhap:'Tài khoản',KenhDat:'Kênh đặt',HinhThucDangNhap:'Loại phiên',HinhThucThanhToan:'Cách thanh toán',SoLuongTon:'Tồn kho',TonHienTai:'Tồn hiện tại',TongNhap:'Nhập kho',TongXuatHuy:'Xuất hủy',TongBan:'Đã bán',BienDongRong:'Thay đổi tồn',ChenhLechKiemKe:'Lệch kiểm kê',SoLuongSoSach:'Tồn sổ sách',SoLuongThucTe:'Đếm thực tế',SoLuongChenhLech:'Chênh lệch',DonGiaVon:'Giá vốn',GhiChuLyDo:'Lý do',LoaiPhieu:'Loại phiếu',SoTien:'Số tiền',PhuongThucGD:'Phương thức',Ngay:'Ngày',Kenh:'Kênh',SoGiaoDich:'Số giao dịch',Lines:'Chi tiết',BienLai:'Biên lai',ChiTiet:'Chi tiết',Phien:'Phiên',Don:'Đơn',MaNhanVienXuLy:'Nhân viên',MaNhanVienThu:'Người thu',ThoiDiemLap:'Lập lúc',ThoiDiemDat:'Đặt lúc',ThoiDiemGhiSo:'Ghi sổ lúc',ThoiDiemGD:'Giao dịch lúc',MaGiaoDich:'Mã giao dịch',TrangThaiGD:'Trạng thái',LoaiGiaoDich:'Giao dịch',MaBienLai:'Mã biên lai',TrangThaiBienLai:'Trạng thái biên lai',FromDate:'Từ ngày',ToDate:'Đến ngày',STTDong:'Dòng',MaNhanVien:'Nhân viên',MaCa:'Mã ca',TenCa:'Ca',ChongGio:'Chồng giờ',MaKhuVuc:'Khu vực',TenKhuVuc:'Tên khu',GhiChuNhiemVu:'Nhiệm vụ'};
Object.assign(labels,{ThuTienMay:'Thu tiền máy',ThuDichVu:'Thu dịch vụ',HoanDichVu:'Hoàn dịch vụ',DoanhThuRong:'Doanh thu ròng'});
function readable(data,depth=0){
  const pad='  '.repeat(depth);
  if(Array.isArray(data)) return data.length?data.map((x,i)=>`${pad}${i+1}.\n${readable(x,depth+1)}`).join('\n'):`${pad}Chưa có dữ liệu.`;
  if(data && typeof data==='object') return Object.entries(data).filter(([k,v])=>v!==null && k!=='MaYeuCau').map(([k,v])=>typeof v==='object'?`${pad}${labels[k]||k}:\n${readable(v,depth+1)}`:`${pad}${labels[k]||k}: ${typeof v==='boolean'?(v?'Có':'Không'):v}`).join('\n');
  return pad+String(data);
}
function show(id,data){$(id).textContent=readable(data);}
function notice(message, error=false) { $('#notice').textContent=message; $('#notice').dataset.error=error; }
function stable(form,payload,prefix) {
  const serialized=JSON.stringify(payload);
  const saved=keys.get(form);
  if (!saved || saved.serialized!==serialized) keys.set(form,{serialized,key:code(prefix),request:'nap:'+crypto.randomUUID()});
  return keys.get(form);
}
function feedback(origin, message, error=false) {
  const element = origin && $(origin);
  const panel = element?.closest('section');
  let status = panel?.querySelector(':scope > .status');
  if (!status && element) {
    const form = element.closest('form') || element;
    status = form.nextElementSibling?.matches('.status') ? form.nextElementSibling : document.createElement('p');
    status.className='status';
    status.setAttribute('role','status');
    if (!status.isConnected) form.after(status);

  }
  if (status) { status.textContent=message; status.dataset.error=error; }
  notice(message,error);
}
async function run(action, origin) {
  try { await action(); } catch(error) {
    feedback(origin,error instanceof TypeError ? 'Không kết nối được web. Kiểm tra Flask và mạng.' : error.message,true);
  }
}
function bind(id,action) {
  $(id).addEventListener('submit',event=>{
    event.preventDefault();
    const button=event.submitter;
    run(async()=>{
      if (button) button.disabled=true;
      try { await action(value(id)); }
      finally { if (button) button.disabled=false; syncLineButtons(); }
    },id);
  });
}
function result(id,response) {
  show(id,response.data);
  feedback(id,response.meta.replayed?'Yêu cầu đã được xử lý trước đó.':'Thao tác thành công.');
}
function option(select,items,label) {
  const old=select.value;select.replaceChildren();
  for(const [key,title] of items) {const opt=document.createElement('option');opt.value=key;opt.textContent=title;select.append(opt);}
  if(select.tagName==='SELECT' && [...select.options].some(x=>x.value===old))select.value=old;
}
async function refresh() {
  const member = isMemberOnly();
  const sessionPath = member ? '/sessions?TrangThaiPhien=DangHoatDong' : '/sessions';
  const [services, sessions, orders] = await Promise.all(['/services', sessionPath, '/orders'].map(path => api(path)));
  option($('#available-orders'), orders.data.map(x => [x.MaDonHang, x.TrangThaiPhucVu]));
  const menu = services.data.map(x => [x.MaDichVu, `${x.TenDichVu} · ${money(x.GiaBanHienHanh)}`]);
  option($('#order-service'), menu);
  if (member) {
    const {data: wallet} = await api('/wallets/' + encodeURIComponent(user.MaTaiKhoan));
    const active = sessions.data[0];
    $('#member-wallet').textContent = `Số dư ví ${money(wallet.SoDuVi)} · Có thể chi ${money(wallet.SoDuKhaDung)}`;
    $('#member-session').textContent = active
      ? `Phiên ${active.MaPhien} · Máy ${active.MaMay} · Đang hoạt động`
      : 'Bạn chưa có phiên chơi đang hoạt động.';
    $('#order-session-id').value = active?.MaPhien || '';
    $('#member-order-status').hidden = Boolean(active);
    $('#order-form').hidden = !active;
    return;
  }
  const machines = await api('/workstations');
  const table=document.createElement('table');
  for(const fields of [['Máy','Trạng thái','Khu vực'],...machines.data.map(x=>[x.TenMay,x.TrangThaiMay,x.TenKhuVuc])]) {
    const row=table.insertRow();for(const field of fields) row.insertCell().textContent=field;
  }
  $('#machines').replaceChildren(table);
  option($('#machine-select'),machines.data.filter(x=>x.TrangThaiMay==='AVAILABLE').map(x=>[x.MaMay,x.TenMay]));
  for(const id of ['#order-service','#inventory-service','#line-form [name=MaDichVu]'])option($(id),services.data.map(x=>[x.MaDichVu,`${x.TenDichVu} · ${x.GiaBanHienHanh.toLocaleString('vi-VN')}đ · tồn ${x.SoLuongTon}`]));

  show('#overview',{Phien:sessions.data,Don:orders.data});
}
async function signedIn(identity) {
  user=identity;$('#login-panel').hidden=true;$('#dashboard').hidden=false;$('#logout').hidden=false;
  $('#account').textContent=`${user.TenDangNhap} · ${user.roles.join(', ')}`;
  for(const element of document.querySelectorAll('[data-staff]')) element.hidden=!element.dataset.staff.split(',').some(x=>user.roles.includes(x));
  for(const opt of document.querySelectorAll('option[hidden]')) opt.disabled=true;
  $('#open-member').hidden = !isMemberOnly();
  if (isMemberOnly()) {
    $('#order-session-id').readOnly = true;
    $('#open-lines').textContent = 'Đơn của tôi';
  }
  $('#report-form [name=report]').value=user.roles.includes('QuanLy')?'revenue-daily':'stock';
  await showPage();
  if (!isMemberOnly()) await refresh();
  notice('Đã đăng nhập.');
}
function canEdit() { return user?.roles.some(x=>['ThuNgan','QuanLy'].includes(x)); }

function isMemberOnly() {
  return user.roles.includes('NguoiChoi') && !user.roles.includes('NhanVien');
}

async function showPage() {
  if (!user) return;
  const links = [...document.querySelectorAll('.panel-nav a')];
  const player = isMemberOnly();
  const home = user.roles.includes('QuanLy') ? $('#open-areas') : player ? $('#open-member') : $('#open-lines');
  const active = links.find(link => !link.hidden && link.hash === location.hash) || home;
  if (location.hash !== active.hash) history.replaceState(null, '', active.hash);
  for (const link of links) {
    if (link === active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  for (const page of document.querySelectorAll('[data-page]')) {
    page.hidden = page.dataset.page !== active.hash.slice(2);
  }
  document.title = active.textContent + ' · Quản lý quán Net';
  window.scrollTo(0, 0);
  if (player) await refresh();
  if (active === $('#open-areas')) await loadAreas();
}
window.addEventListener('hashchange', () => run(showPage));
bind('#login-form',async data=>signedIn((await api('/auth/login',data)).data));
$('#logout').onclick=()=>run(async()=>{await api('/auth/logout',{});history.replaceState(null,'',location.pathname);location.reload();});
$('#refresh-member').onclick=()=>run(refresh,'#refresh-member');
$('#refresh').onclick=()=>run(refresh,'#refresh');
function dataTable(headers, rows) {
  const table=document.createElement('table');
  const head=table.createTHead().insertRow();
  for (const title of headers) {
    const th=document.createElement('th');th.textContent=title;head.append(th);
  }
  const body=table.createTBody();
  for(const fields of rows) {
    const row=body.insertRow();
    for (const field of fields) {
      const cell=row.insertCell();
      if (field instanceof Node) cell.append(field); else cell.textContent=field;
    }
  }
  return table;
}
async function loadAreas() {
  const {data}=await api('/areas');
  const rows=data.map(area=>{
    const pick=document.createElement('button');
    pick.type='button';pick.className='pick';pick.textContent=area.MaKhuVuc;
    pick.onclick=()=>{
      for(const key of ['MaKhuVuc','TenKhuVuc','MoTaViTri']) $('#area-form').elements[key].value=area[key] || '';
      feedback('#area-form','Đã chọn '+area.MaKhuVuc+'.');
    };
    return [pick,area.TenKhuVuc,area.MoTaViTri];
  });
  $('#areas-list').replaceChildren(dataTable(['Chọn mã','Tên khu vực','Vị trí'],rows));
}
async function changeArea(method) {
  const data=value('#area-form');
  const key=data.MaKhuVuc;
  const path=method==='POST'?'/areas':'/areas/'+encodeURIComponent(key);
  if(method!=='POST') delete data.MaKhuVuc;
  await api(path,method==='DELETE'?{}:data,method);
  if(method==='DELETE') $('#area-form').reset();
  await loadAreas();
  feedback('#area-form',({POST:'Đã thêm ',PATCH:'Đã cập nhật ',DELETE:'Đã xóa '})[method]+key+'.');
}
$('#areas-refresh').onclick=()=>run(loadAreas,'#area-form');
bind('#area-form',()=>changeArea('POST'));
$('#area-update').onclick=()=>run(()=>changeArea('PATCH'),'#area-form');
$('#area-delete').onclick=()=>run(()=>changeArea('DELETE'),'#area-form');
let currentOrder;
let readSequence=0;
const money=n=>Number(n).toLocaleString('vi-VN')+' ₫';
const states={MoiDat:'Mới đặt',DaTiepNhan:'Đã tiếp nhận',DangCheBien:'Đang chế biến',DaGiao:'Đã giao',DaHuy:'Đã hủy',ChuaThanhToan:'Chưa thanh toán',DaThanhToan:'Đã thanh toán'};
function editableOrder() {
  return currentOrder && currentOrder.MaDonHang===$('#read-key').value.trim() && canEdit()
    && currentOrder.TrangThaiPhucVu==='MoiDat' && currentOrder.TrangThaiThanhToan==='ChuaThanhToan';
}
function syncLineButtons() {
  for(const b of $('#line-form').querySelectorAll('button')) b.disabled=!editableOrder();
}
async function readOrder(key) {
  const sequence=++readSequence;
  if (currentOrder?.MaDonHang !== key) $('#action-result').hidden=true;
  $('#read-key').value=key;
  currentOrder=null;syncLineButtons();
  $('#line-result').textContent='Đang đọc đơn '+key+'…';
  let data;
  try { ({data}=await api('/orders/'+encodeURIComponent(key))); }
  catch(error) {
    if(sequence!==readSequence) return;
    $('#line-result').textContent='Chưa tải được chi tiết đơn.';
    throw error;
  }
  if(sequence!==readSequence || key!==$('#read-key').value.trim()) return;
  currentOrder=data;
  $('#action-order-id').value=key;
  const title=document.createElement('strong');
  title.textContent=key+' · '+(states[data.TrangThaiPhucVu]||data.TrangThaiPhucVu)+' · '+(states[data.TrangThaiThanhToan]||data.TrangThaiThanhToan);
  const table=dataTable(['Mã món','Tên món','Số lượng','Đơn giá','Thành tiền'],data.Lines.map(x=>[x.MaDichVu,x.TenDichVu,x.SoLuong,money(x.DonGiaBan),money(x.ThanhTien)]));
  const total=document.createElement('p');total.className='total';total.textContent='Tổng tiền đơn '+money(data.TongTien);
  $('#line-result').replaceChildren(title,table,total);
  syncLineButtons();
  const reason=!canEdit()?'Vai trò hiện tại chỉ được xem chi tiết.':(!editableOrder()?'Đơn đã khóa. Chỉ sửa được đơn mới đặt và chưa thanh toán.':'Đã đọc chi tiết từ MySQL.');
  feedback('#read-form',reason);
}
$('#read-key').oninput=()=>{++readSequence;currentOrder=null;syncLineButtons();$('#line-result').textContent='Bấm Đọc đơn để xem mã đã chọn.';};
bind('#read-form',data=>readOrder(data.MaDonHang.trim()));
async function editLine(method) {
  if(!editableOrder()) return;
  const {MaDichVu,SoLuong}=value('#line-form');
  const key=currentOrder.MaDonHang;
  await api('/orders/'+encodeURIComponent(key)+'/lines/'+encodeURIComponent(MaDichVu),method==='DELETE'?{}:{SoLuong:Number(SoLuong)},method);
  await readOrder(key);
  feedback('#line-form','Đã cập nhật dòng '+MaDichVu+' và đọc lại tổng đơn.');
}
bind('#line-form',()=>editLine('POST'));
$('#line-update').onclick=()=>run(()=>editLine('PATCH'),'#line-form');
$('#line-delete').onclick=()=>run(()=>editLine('DELETE'),'#line-form');
for(const button of document.querySelectorAll('[data-new]'))button.onclick=()=>{keys.delete('#'+button.dataset.new);notice('Đã tạo ngữ cảnh yêu cầu mới.');};
bind('#session-form',async data=>{
  data.MaNguoiChoi=data.MaNguoiChoi||null;data.TienNapTruoc=Number(data.TienNapTruoc);
  data.MaPhien=stable('#session-form',data,'P').key;
  const response=await api('/sessions',data);result('#session-result',response);
  $('#close-session-id').value=data.MaPhien;$('#order-session-id').value=data.MaPhien;await refresh();
});
bind('#close-form',async data=>{
  const key=data.MaPhien;delete data.MaPhien;data.TienNhan=Number(data.TienNhan);
  const response=await api('/sessions/'+encodeURIComponent(key)+'/close',data);result('#close-result',response);await refresh();
});
bind('#topup-form',async data=>{
  data.SoTien=Number(data.SoTien);const stableKey=stable('#topup-form',data,'G');
  const response=await api('/wallet/topups',{...data,MaGiaoDich:stableKey.key,MaYeuCau:stableKey.request});result('#wallet-result',response);await refresh();
});
bind('#order-form',async data=>{
  const payload={KenhDat:data.KenhDat,MaPhien:data.KenhDat==='TaiMay'?data.MaPhien:null,Lines:[{MaDichVu:data.MaDichVu,SoLuong:Number(data.SoLuong)}]};
  payload.MaDonHang=stable('#order-form',payload,'O').key;
  const response=await api('/orders',payload);result('#order-result',response);location.hash=$('#open-lines').hash;await readOrder(response.data.MaDonHang);await refresh();
});
$('#accept-order').onclick=()=>run(async()=>{const key=$('#action-order-id').value;$('#action-result').hidden=false;result('#action-result',await api('/orders/'+encodeURIComponent(key)+'/accept',{}));if(currentOrder?.MaDonHang===key) await readOrder(key);await refresh();},'#order-action-form');
bind('#order-action-form', async data => {
  const key = data.MaDonHang;
  const sequence = readSequence;
  await api('/orders/' + encodeURIComponent(key) + '/pay', {
    HinhThucThanhToan: data.HinhThucThanhToan
  });
  if (keys.get('#order-form')?.key === key) keys.delete('#order-form');
  if (sequence === readSequence && $('#action-order-id').value === key) {
    ++readSequence;
    currentOrder = null;
    for (const form of ['#read-form', '#line-form', '#order-action-form']) $(form).reset();
    $('#action-result').hidden = true;
    $('#line-result').textContent = 'Chọn đơn để xem chi tiết.';
    syncLineButtons();
    feedback('#read-form', 'Đã thanh toán đơn ' + key + '. Chọn đơn tiếp theo hoặc mở Đặt dịch vụ để tạo đơn.');
    $('#read-key').focus();
  }
  await refresh();
});
bind('#inventory-form',async data=>{
  const line={MaDichVu:data.MaDichVu,DonGiaVon:Number(data.DonGiaVon),[data.LoaiPhieu==='KiemKe'?'SoLuongThucTe':'SoLuong']:Number(data.SoLuong)};
  const payload={LoaiPhieu:data.LoaiPhieu,GhiChuLyDo:data.GhiChuLyDo||null,Lines:[line]};payload.MaPhieuKho=stable('#inventory-form',payload,'K').key;
  const response=await api('/inventory-documents',payload);result('#inventory-result',response);$('#post-document-id').value=payload.MaPhieuKho;await refresh();
});
bind('#post-form',async data=>{result('#inventory-result',await api('/inventory-documents/'+encodeURIComponent(data.MaPhieuKho)+'/post',{}));await refresh();});
bind('#report-form',async data=>{const query=data.report==='stock'?'':('?'+new URLSearchParams({FromDate:data.FromDate,ToDate:data.ToDate}));const response=await api('/reports/'+data.report+query);
  if(data.report==='revenue-daily') {
    const fields=['ThuTienMay','ThuDichVu','HoanDichVu','DoanhThuRong'];
    $('#report-result').replaceChildren(dataTable(['Ngày',...fields.map(x=>labels[x])],response.data.map(r=>[r.Ngay,...fields.map(x=>money(r[x]))])));
    feedback('#report-form','Đã đọc '+response.data.length+' ngày.');
  } else result('#report-result',response);});
$('#report-form [name=FromDate]').value='2026-10-20';$('#report-form [name=ToDate]').value='2026-10-22';
run(async()=>{try {await signedIn((await api('/auth/me')).data);}catch(error){if(!error.message.startsWith('UNAUTHENTICATED'))throw error;}});
