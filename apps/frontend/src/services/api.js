let csrf;
export async function fetchApiJson(path, options = {}) {
  const response = await fetch('/api/v1' + path, {...options, redirect: 'manual'});
  const json = response.headers.get('Content-Type')?.includes('application/json');
  if (location.hostname.endsWith('.trycloudflare.com') &&
      (response.type === 'opaqueredirect' || (response.status === 401 && !json))) {
    csrf = undefined;
    throw new Error('Phiên xác minh Cloudflare đã hết hoặc không còn hợp lệ. Mở lại link demo và xác minh email trước khi thử lại.');
  }
  if (!json) throw new Error(`Web nhận phản hồi không hợp lệ (HTTP ${response.status}).`);
  return {response, result: await response.json()};
}

export async function api(path, body, method = 'POST', options = {}) {
  if (!csrf) {
    const {response, result} = await fetchApiJson('/auth/csrf', {signal:options.signal});
    if (!response.ok) throw new Error(result.error?.message || 'Không lấy được CSRF.');
    csrf = result.data.CsrfToken;
  }
  const {response, result} = await fetchApiJson(path, body === undefined ? options : {
    ...options, method, headers: {'Content-Type': 'application/json', 'X-CSRF-Token': csrf}, body: JSON.stringify(body)
  });
  if (!response.ok) {
    if (response.status === 401 || result.error?.code === 'CSRF_INVALID') csrf = undefined;
    const error = new Error(`${result.error?.code}: ${result.error?.message} (requestId ${result.requestId})`);
    error.code = result.error?.code;
    throw error;
  }
  if (result.data?.CsrfToken) csrf = result.data.CsrfToken;
  if (path === '/auth/logout') csrf = undefined;
  return result;
}
export function code(prefix) {
  return prefix + Array.from(crypto.getRandomValues(new Uint8Array(10)), n => n.toString(16).padStart(2,'0')).join('').slice(0,19).toUpperCase();
}


// getRandomValues is available on a trusted LAN served over HTTP.
export function requestId() {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = bytes[6] & 15 | 64;
  bytes[8] = bytes[8] & 63 | 128;
  const hex = Array.from(bytes, n => n.toString(16).padStart(2, '0')).join('');
  return [hex.slice(0, 8), hex.slice(8, 12), hex.slice(12, 16), hex.slice(16, 20), hex.slice(20)].join('-');
}
