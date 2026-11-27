(() => {
  'use strict';
  const config = document.getElementById('wl-metrics');
  if (!config) return;
  const token = document.querySelector('input[name="csrfmiddlewaretoken"]')?.value;
  if (!token) return;
  const parse = value => { try { return new URL(value, location.origin); } catch { return null; } };
  const matches = (url, value) => { const target = value && parse(value); return !!target && target.origin === url.origin && target.pathname.replace(/\/$/,'') === url.pathname.replace(/\/$/,''); };
  document.addEventListener('click', e => {
    const a = e.target.closest?.('a[href]'); if (!a) return;
    const u = parse(a.href); if (!u) return;
    let event = '';
    if (u.hostname === 'wa.me' || u.hostname === 'api.whatsapp.com') event='whatsapp';
    else if (matches(u, config.dataset.store) || matches(u, config.dataset.networkStore)) event='store';
    else if (a.dataset.metricEvent === 'register' || (u.origin === location.origin && u.pathname === '/register/')) event='register';
    if (!event) return;
    fetch(config.dataset.endpoint,{method:'POST',credentials:'same-origin',keepalive:true,headers:{'X-CSRFToken':token},body:new URLSearchParams({event,page:config.dataset.page})}).catch(()=>{});
  });
})();
