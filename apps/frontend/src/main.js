import {api, code, fetchApiJson, requestId} from './services/api.js';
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
  if (!saved || saved.serialized!==serialized) keys.set(form,{serialized,key:code(prefix),request:'nap:'+requestId()});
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
  let submitting = false;
  $(id).addEventListener('submit',event=>{
    event.preventDefault();
    if (submitting) return;
    submitting = true;
    const button=event.submitter;
    run(async()=>{
      if (button) button.disabled=true;
      try { await action(value(id)); }
      finally { submitting=false; if (button) button.disabled=false; syncLineButtons(); }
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
let activeSessions = [];
let menuItems = new Map();
let orderPage = 1;
const cart = new Map();

async function readCollection(path, options) {
  const read = url => api(url, undefined, "GET", options);
  const first = await read(path);
  const rows = [...first.data];
  for (let page = 2; rows.length < first.meta.total; page++) {
    const next = (await read(path + '&page=' + page)).data;
    if (!next.length) break;
    rows.push(...next);
  }
  return rows;
}

async function loadOrders() {
  const {data, meta} = await api('/orders?page=' + orderPage);
  option($('#available-orders'), data.map(x => [x.MaDonHang, x.TrangThaiPhucVu]));
  if (!isMemberOnly()) return data;
  option($('#member-order-list'), [['', 'Chọn đơn'], ...data.map(x => [
    x.MaDonHang, `${x.MaDonHang} · ${states[x.TrangThaiPhucVu]} · ${money(x.TongTien)}`
  ])]);
  const currentKey = currentOrder?.MaDonHang;
  if (data.some(order => order.MaDonHang === currentKey)) $('#member-order-list').value = currentKey;
  $('#member-orders-prev').disabled = orderPage === 1;
  $('#member-orders-next').disabled = orderPage * meta.pageSize >= meta.total;
  return data;
}

async function refresh() {
  const member = isMemberOnly();
  const [services, sessions, orders] = await Promise.all([readCollection('/services?pageSize=100'), readCollection('/sessions?TrangThaiPhien=DangHoatDong&pageSize=100'), loadOrders()]);
  activeSessions = sessions.filter(s => s.CoTheSuDung !== false);
  menuItems = new Map(services.map(x => [x.MaDichVu, x]));
  const menu = services.filter(x => x.TrangThaiKinhDoanh === 'DangKinhDoanh')
    .map(x => [x.MaDichVu, `${x.TenDichVu} · ${money(x.GiaBanHienHanh)}`]);
  option($('#order-service'), menu);
  if (member) {
    const {data: wallet} = await api('/wallets/' + encodeURIComponent(user.MaTaiKhoan));
    const active = activeSessions[0];
    $('#member-wallet').textContent = `Số dư ví ${money(wallet.SoDuVi)} · Có thể chi ${money(wallet.SoDuKhaDung)}`;
    $('#member-session').textContent = active
      ? `${active.TenMay} (${active.MaMay}) · Phiên ${active.MaPhien} · Đang hoạt động`
      : 'Bạn chưa có phiên chơi đang hoạt động. Vui lòng liên hệ thu ngân.';
    $('#member-menu').hidden = !active;
    $('#member-order-status').hidden = Boolean(active);
    $('#order-form').hidden = !active;
  } else {
    const machines = await readCollection('/workstations?pageSize=100');
    const rows = machines.map(x => [x.TenMay, x.TrangThaiMay, x.TenKhuVuc]);
    $('#machines').replaceChildren(dataTable(['Máy','Trạng thái','Khu vực'], rows));
    option($('#machine-select'), machines.filter(x=>x.TrangThaiMay==='AVAILABLE').map(x=>[x.MaMay,x.TenMay]));
    option($('#order-machine'), [['', 'Chọn máy'], ...activeSessions.map(x => [
      x.MaPhien, `${x.TenMay} (${x.MaMay}) · ${x.MaNguoiChoi ? 'Hội viên' : 'Vãng lai'} · ${x.MaPhien}`
    ])]);
    for(const id of ['#inventory-service','#line-form [name=MaDichVu]']) option($(id), menu);
    show('#overview', {Phien:sessions, Don:orders});
  }
  syncOrderSession();
  renderCart();
}
async function signedIn(identity) {
  user=identity;$('#login-panel').hidden=true;$('#dashboard').hidden=false;$('#logout').hidden=false;
  $('#account').textContent=`${user.TenDangNhap} · ${user.roles.join(', ')}`;
  for(const element of document.querySelectorAll('[data-staff]')) element.hidden=!element.dataset.staff.split(',').some(x=>user.roles.includes(x));
  for(const opt of document.querySelectorAll('option[hidden]')) opt.disabled=true;
  syncLineButtons();
  $('#open-member').hidden = !isMemberOnly();
  if (isMemberOnly()) {
    $('#read-form').hidden = true;
    $('#member-orders').hidden = false;
    $('#order-action-form [name=MaDonHang]').closest('label').hidden = true;
    $('#open-lines').textContent = 'Đơn của tôi';
    $('#order-lines-screen h2').textContent = 'Đơn của tôi';
  }
  $('#report-form [name=report]').value=user.roles.includes('QuanLy')?'revenue-daily':'stock';
  syncReportFilters();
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
  if (active === $('#open-lines') && canEdit()) startPendingQueue();
  else stopPendingQueue();
  document.title = active.textContent + ' · Quản lý quán Net';
  window.scrollTo(0, 0);
  if (player || active === $('#open-create')) await refresh();
  if (active === $('#open-areas')) await loadAreas();
}
window.addEventListener('hashchange', () => run(showPage));
bind('#login-form',async data=>signedIn((await api('/auth/login',data)).data));
$('#logout').onclick = () => run(async () => {
  const resumeQueue = pendingQueueActive;
  stopPendingQueue();
  try {
    await api('/auth/logout', {});
  } catch (error) {
    if (resumeQueue && location.hash === $('#open-lines').hash) startPendingQueue();
    throw error;
  }
  history.replaceState(null, '', location.pathname);
  location.reload();
});
$('#member-menu').onclick = () => { location.hash = $('#open-create').hash; };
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
const acceptingOrders = new Set();
const orderTime = new Intl.DateTimeFormat('vi-VN', {
  timeZone: 'Asia/Ho_Chi_Minh', dateStyle: 'short', timeStyle: 'medium'
});
let pendingQueueActive = false;
let pendingRequest;
let pendingTimer;
let pendingRows = [];

function syncPendingSelection() {
  for (const row of $('#pending-orders').querySelectorAll('tbody tr')) {
    const selected = row.dataset.order === currentOrder?.MaDonHang;
    row.dataset.selected = selected;
    row.querySelector('.pick').setAttribute('aria-pressed', String(selected));
    row.querySelector('[data-pending-accept]').disabled = acceptingOrders.has(row.dataset.order);
  }
}

function displayPendingOrders(rows) {
  if (JSON.stringify(rows) === JSON.stringify(pendingRows)) return;
  pendingRows = rows;
  const container = $('#pending-orders');
  const focused = document.activeElement;
  const focusedKey = container.contains(focused) && focused.closest('tr')?.dataset.order;
  const focusSelector = focused?.matches('[data-pending-accept]') ? '[data-pending-accept]' : '.pick';
  const table = dataTable(['Mã đơn', 'Giờ đặt', 'Kênh đặt', 'Máy', 'Tổng tiền', 'Thao tác'], rows.map(order => {
    const details = document.createElement('button');
    details.type = 'button';
    details.className = 'pick';
    details.textContent = order.MaDonHang;
    details.onclick = () => run(() => readOrder(order.MaDonHang), '#read-form');
    const accept = document.createElement('button');
    accept.type = 'button';
    accept.dataset.pendingAccept = '';
    accept.textContent = 'Tiếp nhận';
    accept.setAttribute('aria-label', 'Tiếp nhận ' + order.MaDonHang);
    accept.onclick = () => acceptOrder(order.MaDonHang, true);
    return [details, orderTime.format(new Date(order.ThoiDiemDat)),
      order.KenhDat === 'TaiMay' ? 'Tại máy' : 'Tại quầy', order.MaMay || '—',
      money(order.TongTien), accept];
  }));
  [...table.tBodies[0].rows].forEach((row, index) => {
    const key = rows[index].MaDonHang;
    row.dataset.order = key;
    row.onclick = event => {
      if (!event.target.closest('button')) run(() => readOrder(key), '#read-form');
    };
  });
  container.replaceChildren(...(rows.length ? [table] : []));
  syncPendingSelection();
  if (focusedKey) {
    [...table.tBodies[0].rows].find(row => row.dataset.order === focusedKey)?.querySelector(focusSelector).focus();
  }
}

function stopPendingQueue() {
  pendingQueueActive = false;
  clearTimeout(pendingTimer);
  pendingRequest?.abort();
  pendingRequest = undefined;
}

function startPendingQueue() {
  if (pendingQueueActive) return;
  pendingQueueActive = true;
  loadPendingQueue();
}

async function loadPendingQueue() {
  if (!pendingQueueActive) return;
  clearTimeout(pendingTimer);
  pendingRequest?.abort();
  const request = new AbortController();
  pendingRequest = request;
  const timeout = setTimeout(() => request.abort(), 4000);
  const status = $('#pending-load-status');
  try {
    const rows = await readCollection('/orders/queue/pending?pageSize=100', {signal:request.signal, cache:'no-store'});
    if (pendingRequest !== request) return;
    displayPendingOrders(rows);
    status.textContent = rows.length ? '' : 'Chưa có đơn chờ tiếp nhận';
    status.dataset.error = false;
  } catch (error) {
    if (pendingRequest !== request) return;
    const reason = error.name === 'AbortError' ? 'Máy chủ phản hồi quá lâu.' :
      error instanceof TypeError ? 'Không kết nối được web.' : error.message;
    status.textContent = 'Không tải được danh sách đơn chờ. ' + reason;
    status.dataset.error = true;
  } finally {
    clearTimeout(timeout);
    if (pendingRequest === request) pendingTimer = setTimeout(loadPendingQueue, 2000);
  }
}

function editableOrder() {
  return currentOrder && currentOrder.MaDonHang===$('#read-key').value.trim() && canEdit()
    && currentOrder.TrangThaiPhucVu==='MoiDat' && currentOrder.TrangThaiThanhToan==='ChuaThanhToan';
}
function syncLineButtons() {
  for (const button of $('#line-form').querySelectorAll('button')) button.disabled = !editableOrder();
  $('#action-order-id').value = currentOrder?.MaDonHang || '';
  syncOrderActions();
  syncPendingSelection();
}

function renderOrder(data) {
  const key = data.MaDonHang;
  currentOrder = data;
  $('#read-key').value = key;
  if (isMemberOnly() && [...$('#member-order-list').options].some(o => o.value === key)) $('#member-order-list').value = key;
  const title = document.createElement('strong');
  title.textContent = key + ' · ' + (states[data.TrangThaiPhucVu] || data.TrangThaiPhucVu)
    + ' · ' + (states[data.TrangThaiThanhToan] || data.TrangThaiThanhToan);
  const table = dataTable(['Mã món','Tên món','Số lượng','Đơn giá','Thành tiền'],
    data.Lines.map(line => [line.MaDichVu,line.TenDichVu,line.SoLuong,money(line.DonGiaBan),money(line.ThanhTien)]));
  const total = document.createElement('p');
  total.className = 'total';
  total.textContent = 'Tổng tiền đơn ' + money(data.TongTien);
  $('#line-result').replaceChildren(title,table,total);
  syncLineButtons();
  const reason = canEdit() && !editableOrder()
    ? 'Đơn đã khóa. Chỉ sửa được đơn mới đặt và chưa thanh toán.'
    : 'Đã đọc chi tiết từ MySQL.';
  feedback('#read-form', reason);
}

async function readOrder(key) {
  const sequence = ++readSequence;
  if (currentOrder?.MaDonHang !== key) $('#action-result').hidden = true;
  $('#read-key').value = key;
  currentOrder = null;
  syncLineButtons();
  $('#line-result').textContent = 'Đang đọc đơn ' + key + '…';
  try {
    const {data} = await api('/orders/' + encodeURIComponent(key));
    if (sequence === readSequence) renderOrder(data);
  } catch (error) {
    if (sequence !== readSequence) return;
    $('#line-result').textContent = 'Chưa tải được chi tiết đơn.';
    throw error;
  }
}

$('#read-key').oninput = () => {
  ++readSequence;
  currentOrder = null;
  $('#action-result').hidden = true;
  $('#line-result').textContent = 'Bấm Đọc đơn để xem mã đã chọn.';
  syncLineButtons();
};
bind('#read-form',data=>readOrder(data.MaDonHang.trim()));
async function editLine(method) {
  if(!editableOrder()) return;
  const {MaDichVu,SoLuong}=value('#line-form');
  const key=currentOrder.MaDonHang;
  const sequence = readSequence;
  await api('/orders/'+encodeURIComponent(key)+'/lines/'+encodeURIComponent(MaDichVu),method==='DELETE'?{}:{SoLuong:Number(SoLuong)},method);
  if (sequence === readSequence) {
    await readOrder(key);
    feedback('#line-form','Đã cập nhật dòng '+MaDichVu+' và đọc lại tổng đơn.');
  }
  if (pendingQueueActive) loadPendingQueue();
}
bind('#line-form',()=>editLine('POST'));
$('#line-update').onclick=()=>run(()=>editLine('PATCH'),'#line-form');
$('#line-delete').onclick=()=>run(()=>editLine('DELETE'),'#line-form');
function installMemberPicker(id) {
  const picker = $(id);
  picker.append($('#member-picker').content.cloneNode(true));
  const query = picker.querySelector('.member-query');
  const matches = picker.querySelector('.member-matches');
  const output = picker.querySelector('.selected-member');
  const selected = picker.querySelector('[name=MaNguoiChoi]');
  let searchSequence = 0;
  query.oninput = () => {
    searchSequence++;
    matches.replaceChildren();
    selected.value = '';
    output.textContent = 'Chưa chọn hội viên.';
  };
  picker.querySelector('.member-find').onclick = () => run(async () => {
    const sequence = ++searchSequence;
    const {data} = await api('/members?' + new URLSearchParams({q: query.value.trim()}));
    if (sequence !== searchSequence) return;
    matches.replaceChildren();
    if (!data.length) matches.textContent = 'Không tìm thấy hội viên đang hoạt động.';
    for (const member of data) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'secondary';
      button.textContent = `${member.MaNguoiChoi} · ${member.HoTen} (${member.TenDangNhap})`;
      button.onclick = () => {
        selected.value = member.MaNguoiChoi;
        output.textContent = 'Đã chọn ' + button.textContent;
        matches.replaceChildren();
      };
      matches.append(button);
    }
  }, id);
}
installMemberPicker('#session-member-picker');
installMemberPicker('#wallet-member-picker');
bind('#member-create', async data => {
  const {data: member} = await api('/members', data);
  $('#member-create').reset();
  $('#member-created').textContent = `Đã tạo ${member.HoTen} · ${member.MaNguoiChoi} · Số dư ${money(member.SoDuVi)}`;
});

function syncSessionOwner() {
  const guest = $('#session-owner').value === 'guest';
  const form = $('#session-form').elements;
  $('#session-member-picker').hidden = guest;
  form.TienNapTruoc.closest('label').hidden = !guest || form.HinhThucDangNhap.value !== 'TraTruoc';
}
$('#session-owner').onchange = syncSessionOwner;
$('#session-form [name=HinhThucDangNhap]').onchange = syncSessionOwner;
syncSessionOwner();

for (const button of document.querySelectorAll('[data-new]')) button.onclick = () => {
  keys.delete('#'+button.dataset.new);
  if (button.dataset.new === 'order-form') { cart.clear(); renderCart(); }
  notice('Đã tạo ngữ cảnh yêu cầu mới.');
};

bind('#session-form', async data => {
  const guest = $('#session-owner').value === 'guest';
  if (!guest && !data.MaNguoiChoi) throw new Error('Tìm và chọn hội viên trước khi mở phiên.');
  data.MaNguoiChoi = guest ? null : data.MaNguoiChoi;
  data.TienNapTruoc = guest && data.HinhThucDangNhap === 'TraTruoc' ? Number(data.TienNapTruoc) : 0;
  data.MaPhien = stable('#session-form', data, 'P').key;
  const response = await api('/sessions', data);
  result('#session-result', response);
  $('#close-session-id').value = data.MaPhien;
  $('#close-form [name=HinhThucThanhToan]').value = data.HinhThucDangNhap === 'MienPhi'
    ? 'MienPhi' : guest ? 'TienMat' : 'TruVi';
  await refresh();
  $('#order-machine').value = data.MaPhien;
  syncOrderSession();
});
bind('#close-form',async data=>{
  const key=data.MaPhien;delete data.MaPhien;data.TienNhan=Number(data.TienNhan);
  const response=await api('/sessions/'+encodeURIComponent(key)+'/close',data);result('#close-result',response);await refresh();
});
bind('#topup-form', async data => {
  if (!data.MaNguoiChoi) throw new Error('Tìm và chọn hội viên trước khi nạp ví.');
  data.SoTien = Number(data.SoTien);
  const key = stable('#topup-form', data, 'G');
  const {data: tx, meta} = await api('/wallet/topups', {...data, MaGiaoDich:key.key, MaYeuCau:key.request});
  const {data: wallet} = await api('/wallets/' + encodeURIComponent(data.MaNguoiChoi));
  $('#wallet-result').textContent = `${tx.MaGiaoDich} · Đã nạp ${money(tx.SoTien)} · Số dư ví ${money(wallet.SoDuVi)}`;
  feedback('#topup-form', meta.replayed ? 'Đã đọc lại giao dịch nạp.' : 'Đã nạp ví.');
});

function syncOrderSession() {
  if (!user) return;
  const member = isMemberOnly();
  const atMachine = $('#order-form [name=KenhDat]').value === 'TaiMay';
  const session = atMachine && (member ? activeSessions[0] : activeSessions.find(x => x.MaPhien === $('#order-machine').value));
  $('#order-machine-label').hidden = member || !atMachine;
  $('#order-session-id').value = session?.MaPhien || '';
  $('#order-session-summary').textContent = session
    ? `${session.TenMay} · Phiên ${session.MaPhien} · ${session.MaNguoiChoi || 'Khách vãng lai'}`
    : atMachine && !member ? 'Chọn máy đang có phiên để đặt tại máy.' : '';
}
$('#order-form [name=KenhDat]').onchange = syncOrderSession;
$('#order-machine').onchange = syncOrderSession;

function quantity(value) {
  const n = Number(value);
  if (!Number.isInteger(n) || n < 1 || n > 2147483647) throw new Error('Số lượng phải là số nguyên dương hợp lệ.');
  return n;
}
function menuLine() {
  const fields = $('#order-form').elements;
  if (!fields.MaDichVu.value) throw new Error('Chọn món.');
  return {MaDichVu: fields.MaDichVu.value, SoLuong: quantity(fields.SoLuong.value)};
}
function renderCart() {
  let total = 0;
  const rows = [];
  for (const [id, count] of cart) {
    const item = menuItems.get(id);
    const price = item?.GiaBanHienHanh || 0;
    total += price * count;
    const input = document.createElement('input');
    input.type = 'number';
    input.min = 1;
    input.max = 2147483647;
    input.setAttribute('aria-label', 'Số lượng ' + id);
    input.value = count;
    input.onchange = () => {
      try { cart.set(id, quantity(input.value)); renderCart(); }
      catch (error) { input.value = count; feedback('#order-form', error.message, true); }
    };
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'secondary';
    remove.textContent = 'Bỏ ' + id;
    remove.onclick = () => { cart.delete(id); renderCart(); };
    rows.push([item?.TenDichVu || id, money(price), input, money(price * count), remove]);
  }
  $('#cart-lines').replaceChildren(...(rows.length ? [dataTable(['Món','Đơn giá','Số lượng','Thành tiền',''], rows)] : []));
  if (!rows.length) {
    const fields = $('#order-form').elements;
    const selected = menuItems.get(fields.MaDichVu.value);
    const count = Number(fields.SoLuong.value);
    total = selected && Number.isInteger(count) && count > 0 ? selected.GiaBanHienHanh * count : 0;
  }
  $('#cart-total').textContent = 'Tạm tính ' + money(total);
}
$('#order-service').onchange = renderCart;
$('#order-form [name=SoLuong]').oninput = renderCart;
$('#cart-add').onclick = () => run(async () => {
  const {MaDichVu, SoLuong} = menuLine();
  cart.set(MaDichVu, quantity((cart.get(MaDichVu) || 0) + SoLuong));
  renderCart();
}, '#order-form');

bind('#order-form', async data => {
  if (data.KenhDat === 'TaiMay' && !data.MaPhien) throw new Error('Cần phiên đang hoạt động để đặt tại máy.');
  const lines = cart.size ? [...cart].sort().map(([MaDichVu, SoLuong]) => ({MaDichVu, SoLuong})) : [menuLine()];
  const payload = {KenhDat:data.KenhDat, MaPhien:data.KenhDat === 'TaiMay' ? data.MaPhien : null, Lines:lines};
  payload.MaDonHang = stable('#order-form', payload, 'O').key;
  const response = await api('/orders', payload);
  result('#order-result', response);
  location.hash = $('#open-lines').hash;
  await readOrder(response.data.MaDonHang);
  await refresh();
});

function syncOrderActions() {
  if (!user) return;
  const member = isMemberOnly();
  const status = currentOrder?.TrangThaiPhucVu;
  const key = currentOrder?.MaDonHang;
  $('#accept-order').disabled = status !== 'MoiDat' || acceptingOrders.has(key);
  $('#order-method-label').hidden = member || !canEdit();
  const payable = currentOrder?.TrangThaiThanhToan === 'ChuaThanhToan' &&
    ['DaTiepNhan', 'DangCheBien', 'DaGiao'].includes(status);
  $('#pay-order').disabled = !payable;
  if (member) {
    $('#pay-order').textContent = 'Thanh toán bằng ví';
  } else {
    const method = $('#order-action-form [name=HinhThucThanhToan]');
    method.options[0].disabled = Boolean(currentOrder && !currentOrder.MaNguoiChoi);
    if (method.options[0].disabled && method.value === 'TruVi') method.value = 'TienMat';
  }
}
function clearMemberOrder() {
  ++readSequence;
  currentOrder = null;
  $('#line-result').textContent = 'Chọn đơn để xem chi tiết.';
  $('#action-result').hidden = true;
  syncLineButtons();
}
$('#member-order-list').onchange = () => {
  const key = $('#member-order-list').value;
  if (key) run(() => readOrder(key), '#line-result');
  else clearMemberOrder();
};
for (const [id, step] of [['prev',-1], ['next',1], ['refresh',0]]) {
  $('#member-orders-' + id).onclick = () => run(async () => {
    const key = currentOrder?.MaDonHang || $('#member-order-list').value;
    orderPage += step;
    if (step) clearMemberOrder();
    await loadOrders();
    if (!step && key) await readOrder(key);
  }, '#line-result');
}
async function acceptOrder(key, fromQueue) {
  if (!key || acceptingOrders.has(key)) return;
  const status = $('#pending-action-status');
  const report = (message, error = false) => {
    if (fromQueue) {
      status.hidden = false;
      status.textContent = message;
      status.dataset.error = error;
    } else if (error) feedback('#order-action-form', message, true);
    else notice(message);
  };
  acceptingOrders.add(key);
  syncLineButtons();
  try {
    const {data, meta} = await api('/orders/' + encodeURIComponent(key) + '/accept', {});
    if (!$('#order-lines-screen').hidden) {
      ++readSequence;
      $('#action-result').hidden = true;
      renderOrder(data);
    }
    displayPendingOrders(pendingRows.filter(order => order.MaDonHang !== key));
    report(meta.replayed ? 'Đơn ' + key + ' đã được tiếp nhận trước đó.' : 'Đã tiếp nhận đơn ' + key + '.');
  } catch (error) {
    const reason = error instanceof TypeError ? 'Không kết nối được web.' : error.message;
    report('Không tiếp nhận được đơn ' + key + '. ' + reason, true);
  } finally {
    acceptingOrders.delete(key);
    syncLineButtons();
    if (pendingQueueActive) loadPendingQueue();
  }
}

$('#accept-order').onclick = () => acceptOrder(currentOrder?.MaDonHang, false);
bind('#order-action-form', async data => {
  const member = isMemberOnly();
  const key = currentOrder?.MaDonHang;
  if (!key || key !== data.MaDonHang) return;
  let response;
  try {
    response = await api('/orders/' + encodeURIComponent(key) + '/pay', {
      HinhThucThanhToan: member ? 'TruVi' : data.HinhThucThanhToan
    });
  } catch (error) {
    if (member && error.code === 'INSUFFICIENT_FUNDS') {
      const {data: wallet} = await api('/wallets/' + encodeURIComponent(user.MaTaiKhoan));
      throw new Error(`Ví có ${money(wallet.SoDuVi)}, giữ ${money(wallet.TienGiuCho)} tiền giờ, còn ${money(wallet.SoDuKhaDung)} khả dụng.`);
    }
    throw error;
  }
  if (member) {
    await readOrder(key);
    const {data: wallet} = await api('/wallets/' + encodeURIComponent(user.MaTaiKhoan));
    $('#action-result').textContent = `Đơn ${key} · Đã trừ ${money(response.data.TongTien)} · Số dư ví ${money(wallet.SoDuVi)}`;
  } else {
    ++readSequence;
    currentOrder = null;
    for (const form of ['#read-form', '#line-form', '#order-action-form']) $(form).reset();
    $('#line-result').textContent = 'Chọn đơn để xem chi tiết.';
    syncLineButtons();
    feedback('#read-form', `Đã thanh toán đơn ${key} · ${money(response.data.TongTien)}`);
    $('#action-result').hidden = true;
    if (keys.get('#order-form')?.key === key) keys.delete('#order-form');
    await refresh();
    return;
  }
  $('#action-result').hidden = false;
  await refresh();
});
bind('#inventory-form',async data=>{
  const line={MaDichVu:data.MaDichVu,DonGiaVon:Number(data.DonGiaVon),[data.LoaiPhieu==='KiemKe'?'SoLuongThucTe':'SoLuong']:Number(data.SoLuong)};
  const payload={LoaiPhieu:data.LoaiPhieu,GhiChuLyDo:data.GhiChuLyDo||null,Lines:[line]};payload.MaPhieuKho=stable('#inventory-form',payload,'K').key;
  const response=await api('/inventory-documents',payload);result('#inventory-result',response);$('#post-document-id').value=payload.MaPhieuKho;await refresh();
});
bind('#post-form',async data=>{result('#inventory-result',await api('/inventory-documents/'+encodeURIComponent(data.MaPhieuKho)+'/post',{}));await refresh();});
const reportForm = $('#report-form');
const reportResult = $('#report-result');
const reportStatus = $('#reports > .status');
const reportNumber = n => Number(n).toLocaleString('vi-VN');
const reportDate = iso => iso.split('-').reverse().join('/');
const reportTime = iso => iso ? orderTime.format(new Date(iso)) : '—';
const reportLabels = {
  TienGio:'Tiền giờ', DichVu:'Dịch vụ', TaiMay:'Tại máy', TaiQuay:'Tại quầy',
  TruVi:'Trừ ví', TienMat:'Tiền mặt', ChuyenKhoan:'Chuyển khoản',
  DangKinhDoanh:'Đang bán', NgungKinhDoanh:'Ngừng bán'
};
const reportLabel = key => reportLabels[key] ?? key;
function reportBadge(text, tone) {
  const badge = document.createElement('span');
  badge.className = 'report-badge';
  badge.dataset.tone = tone;
  badge.textContent = text;
  return badge;
}
const reportColumns = {
  stock: [
    ['MaDichVu','Mã dịch vụ'], ['TenDichVu','Dịch vụ'], ['TenNhomDV','Nhóm'],
    ['SoLuongTon','Tồn kho', n => Number(n) ? reportNumber(n) : reportBadge('0 · Hết hàng', 'warning')],
    ['TenDonVi','Đơn vị'], ['GiaBanHienHanh','Giá bán',money],
    ['TrangThaiKinhDoanh','Kinh doanh', state => reportBadge(reportLabel(state), state === 'DangKinhDoanh' ? 'normal' : 'muted')]
  ],
  'revenue-daily': [
    ['Ngay','Ngày',reportDate],
    ...['ThuTienMay','ThuDichVu','HoanDichVu','DoanhThuRong'].map(key => [key,labels[key],money])
  ],
  revenue: [
    ['Ngay','Ngày',reportDate], ['LoaiDoanhThu','Nguồn thu',reportLabel],
    ['Kenh','Kênh',reportLabel], ['HinhThucThanhToan','Thanh toán',reportLabel],
    ['SoGiaoDich','Số giao dịch',reportNumber], ['TongTien','Số tiền',money]
  ],
  'inventory-reconciliation': [
    ['MaDichVu','Mã dịch vụ'], ['TenDichVu','Dịch vụ'],
    ...['TonHienTai','TongNhap','TongXuatHuy','TongBan','ChenhLechKiemKe','BienDongRong'].map(key => [key,labels[key],reportNumber])
  ],
  shifts: [
    ['MaNhanVien','Mã nhân viên'], ['NhanVien','Họ và tên'], ['MaCa','Mã ca'], ['TenCa','Tên ca'],
    ['ThoiDiemBatDau','Bắt đầu',reportTime], ['ThoiDiemKetThuc','Kết thúc',reportTime],
    ['MaKhuVuc','Mã khu vực'], ['TenKhuVuc','Khu vực'], ['GhiChuNhiemVu','Ghi chú'],
    ['ChongGio','Chồng giờ', value => value ? reportBadge('Có','warning') : 'Không']
  ]
};

function syncReportFilters() {
  const stock = reportForm.elements.report.value === 'stock';
  reportForm.querySelector('.report-range').hidden = stock;
  reportForm.elements.FromDate.disabled = stock;
  reportForm.elements.ToDate.disabled = stock;
}

function reportMessage(text) {
  const message = document.createElement('p');
  message.className = 'report-empty';
  message.textContent = text;
  reportResult.replaceChildren(message);
}

function renderReport(filters, data) {
  const {report, FromDate, ToDate} = filters;
  const rows = report === 'revenue' ? data.ChiTiet : data;
  const title = document.createElement('h3');
  title.id = 'report-title';
  title.textContent = reportForm.elements.report.selectedOptions[0].textContent;
  const context = document.createElement('small');
  context.textContent = report === 'stock' ? 'Tồn hiện tại' : `${reportDate(FromDate)} – ${reportDate(ToDate)}`;
  const heading = document.createElement('div');
  heading.className = 'report-heading';
  heading.append(title, context);

  if (!rows.length) {
    reportMessage('Không có dữ liệu cho báo cáo này.');
    reportResult.prepend(heading);
    return;
  }

  const metrics = document.createElement('dl');
  metrics.className = 'report-metrics';
  const summary = report === 'stock' ? [
    ['Mặt hàng', reportNumber(rows.length)],
    ['Còn hàng', reportNumber(rows.filter(row => Number(row.SoLuongTon) > 0).length)],
    ['Hết hàng', reportNumber(rows.filter(row => Number(row.SoLuongTon) === 0).length)]
  ] : report === 'revenue' ? [['Tổng doanh thu', money(data.TongDoanhThu)]] : [];
  for (const [label, value] of summary) {
    const metric = document.createElement('div');
    const term = document.createElement('dt');
    const amount = document.createElement('dd');
    term.textContent = label;
    amount.textContent = value;
    metric.append(term, amount);
    metrics.append(metric);
  }

  const columns = reportColumns[report];
  const table = dataTable(columns.map(([, title]) => title), rows.map(row => {
    const cells = report === 'shifts' ? {...row, NhanVien: [row.Ho, row.TenDem, row.Ten].filter(Boolean).join(' ')} : row;
    return columns.map(([key, , format]) => {
      const value = cells[key];
      return value == null || value === '' ? '—' : format ? format(value) : value;
    });
  }));
  columns.forEach(([, , format], index) => {
    table.tHead.rows[0].cells[index].scope = 'col';
    if (format === money || format === reportNumber || columns[index][0] === 'SoLuongTon') {
      for (const row of table.rows) row.cells[index].classList.add('money');
    }
  });
  const tableRegion = document.createElement('div');
  tableRegion.className = 'scroll-table report-table';
  tableRegion.tabIndex = 0;
  tableRegion.setAttribute('role', 'region');
  tableRegion.setAttribute('aria-labelledby', title.id);
  tableRegion.append(table);
  reportResult.replaceChildren(heading, ...summary.length ? [metrics] : [], tableRegion);
}

let reportSelection = 0;
reportForm.addEventListener('change', () => {
  ++reportSelection;
  syncReportFilters();
  reportStatus.textContent = '';
  reportMessage('Bấm Xem báo cáo để tải dữ liệu.');
});
bind('#report-form', async filters => {
  const selection = reportSelection;
  const {report, FromDate, ToDate} = filters;
  const query = new URLSearchParams(report === 'stock' ? {} : {FromDate, ToDate});
  const paginated = ['stock', 'inventory-reconciliation', 'shifts'].includes(report);
  if (paginated) query.set('pageSize', '100');
  const path = '/reports/' + report + '?' + query;
  reportMessage('Đang tải báo cáo…');
  reportStatus.textContent = '';
  try {
    const data = paginated ? await readCollection(path) : (await api(path)).data;
    if (selection === reportSelection) renderReport(filters, data);
  } catch (error) {
    if (selection !== reportSelection) return;
    reportResult.replaceChildren();
    throw error;
  }
});
reportForm.elements.FromDate.value = '2026-10-20';
reportForm.elements.ToDate.value = '2026-10-22';
run(async()=>{try {await signedIn((await api('/auth/me')).data);}catch(error){if(!error.message.startsWith('UNAUTHENTICATED'))throw error;}});

run(async () => {
  const {result: environment} = await fetchApiJson('/environment');
  $('#environment').textContent = environment.snapshotAt ? `${environment.mode} · Bản sao ${environment.snapshotAt}` : environment.mode;
});
