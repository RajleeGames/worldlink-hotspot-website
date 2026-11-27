/* Vue 3 reactive islands, progressively enhanced Django HTML. */
(function(){'use strict';
const root=document.documentElement;
const theme=document.querySelector('.theme-toggle');
if(theme){const sync=()=>theme.setAttribute('aria-pressed',String(root.dataset.theme==='dark'));sync();theme.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('wl-theme',root.dataset.theme);}catch(e){}sync();});}
// Shared navigation: desktop pointer hover, keyboard disclosure, mobile menu.
const menu=document.querySelector('.menu-toggle'),nav=document.querySelector('.main-nav');
const drops=[...document.querySelectorAll('.nav-drop')];
const desktop=matchMedia('(min-width: 1181px)');
const hover=matchMedia('(hover: hover) and (pointer: fine)');
let activeDrop=null;
function closeDrops(except=null){drops.forEach(d=>{if(d!==except)d.open=false;});activeDrop=except;}
function showDrop(d){closeDrops(d);d.open=true;}
drops.forEach(d=>{
 let leaveTimer;
 d.addEventListener('pointerenter',()=>{clearTimeout(leaveTimer);if(desktop.matches&&hover.matches)showDrop(d);});
 d.addEventListener('pointerleave',()=>{if(desktop.matches&&hover.matches)leaveTimer=setTimeout(()=>{if(!d.contains(document.activeElement)||document.activeElement===d.querySelector('summary'))d.open=false;},140);});
 d.addEventListener('toggle',()=>{if(d.open&&activeDrop!==d)closeDrops(d);});
 d.addEventListener('focusout',e=>{if(desktop.matches&&!d.contains(e.relatedTarget)&&!d.matches(':hover'))d.open=false;});
});
if(menu&&nav){
 const backdrop=document.querySelector('.menu-backdrop');
 function setMenu(open,restore=false){
  root.classList.toggle('mobile-menu-open',open);nav.classList.toggle('open',open);menu.setAttribute('aria-expanded',String(open));
  if(!desktop.matches)nav.inert=!open;else nav.inert=false;
  if(!open){closeDrops();if(restore)menu.focus();}
 }
 menu.addEventListener('click',()=>setMenu(!nav.classList.contains('open')));
 backdrop?.addEventListener('click',()=>setMenu(false,true));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'){
  if(nav.classList.contains('open')){setMenu(false,true);return;}
  const opened=drops.find(d=>d.open);if(opened){closeDrops();opened.querySelector('summary').focus();}
 }});
 document.addEventListener('click',e=>{if(!e.target.closest('.site-header')){if(nav.classList.contains('open'))setMenu(false);else closeDrops();}else if(!e.target.closest('.nav-drop'))closeDrops();});
 nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>setMenu(false)));
 desktop.addEventListener('change',()=>setMenu(false));setMenu(false);root.classList.add('nav-ready');
}
document.querySelectorAll('img[data-photo]').forEach(img=>{const fail=()=>{img.hidden=true;const placeholder=img.parentElement.querySelector('.photo-unavailable');if(placeholder)placeholder.hidden=false;};img.addEventListener('error',fail);if(img.complete&&!img.naturalWidth)fail();});
document.querySelectorAll('img[data-device-photo]').forEach(img=>{
 const fallback='/static/images/eap225-illustration.svg';
 const mark=()=>{const note=img.parentElement.querySelector('.device-photo-note');if(note){note.hidden=false;if(img.closest('.product-photo'))note.textContent=document.documentElement.lang==='sw'?'Mchoro wa kifaa — picha haipatikani.':'Device illustration — photograph unavailable.';}};
 const fail=()=>{if(!img.src.endsWith('eap225-illustration.svg'))img.src=fallback;mark();};
 img.addEventListener('error',fail);if(img.src.endsWith('eap225-illustration.svg'))mark();else if(img.complete&&!img.naturalWidth)fail();
});
document.querySelectorAll('[data-catalogue-photo]').forEach(box=>{
 const img=box.querySelector('img'), placeholder=box.querySelector('.wl-device-placeholder');
 if(!img||!placeholder)return;
 const fail=()=>{img.hidden=true;placeholder.hidden=false;};
 img.addEventListener('error',fail);if(img.complete&&!img.naturalWidth)fail();
});
const scrollTopButton=document.querySelector('.scroll-top');
const scrollProgress=document.querySelector('.scroll-progress span');
if(scrollTopButton||scrollProgress){
 const update=()=>{
  const top=window.scrollY||window.pageYOffset||0;
  const max=Math.max(1,document.documentElement.scrollHeight-window.innerHeight);
  if(scrollTopButton)scrollTopButton.hidden=top<320;
  if(scrollProgress)scrollProgress.style.width=(top/max*100).toFixed(2)+'%';
 };
 window.addEventListener('scroll',update,{passive:true});
 window.addEventListener('resize',update,{passive:true});
 update();
 if(scrollTopButton)scrollTopButton.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}));
}
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
if('IntersectionObserver' in window&&!reduced){root.classList.add('js-motion');const observer=new IntersectionObserver(entries=>{entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('visible');observer.unobserve(e.target);}});},{threshold:.06});document.querySelectorAll('.reveal').forEach(el=>observer.observe(el));}
// Use Vue reactive state for calculations without rewriting server-rendered content.
const Vue=window.Vue;
const format=n=>new Intl.NumberFormat('en-US',{maximumFractionDigits:0}).format(n);
document.querySelectorAll('[data-calculator]').forEach(el=>{
 const state=Vue?Vue.reactive({customers:50,price:500,days:30,expenses:150000}):{customers:50,price:500,days:30,expenses:150000};
 const inputs=[...el.querySelectorAll('[data-model]')];
 const paint=()=>{const revenue=state.customers*state.price*state.days,profit=revenue-state.expenses;inputs.forEach(i=>{const out=el.querySelector('[data-value="'+i.dataset.model+'"]');if(out)out.textContent=format(state[i.dataset.model]);});[['revenue',revenue],['profit',profit],['annual',profit*12]].forEach(([key,val])=>{el.querySelector('[data-result="'+key+'"]').textContent=format(val);});};
 if(Vue)Vue.watchEffect(paint);else paint();
 inputs.forEach(i=>i.addEventListener('input',()=>{const val=Number(i.dataset.model==='expenses'?i.value.replace(/[^0-9]/g,''):i.value);state[i.dataset.model]=Math.max(Number(i.min)||0,Math.min(Number(i.dataset.max||i.max)||1e9,Number.isFinite(val)?val:0));if(i.dataset.model==='expenses') { const at=i.selectionStart, before=i.value.slice(0,at).replace(/[^0-9]/g,'').length; i.value=i.value?format(state.expenses):''; let pos=0,count=0;while(pos<i.value.length&&count<before){if(/\d/.test(i.value[pos]))count++;pos++;}i.setSelectionRange(pos,pos); }if(!Vue)paint();}));
});

const banner=document.querySelector('[data-hero-video]'), toggle=document.querySelector('[data-video-toggle]');
if(banner&&toggle){
 let manualPause=false;
 const sync=()=>{toggle.querySelector('[data-video-label]').textContent=banner.paused?toggle.dataset.play:toggle.dataset.pause;toggle.querySelector('span').textContent=banner.paused?'▶':'Ⅱ';};
 banner.addEventListener('play',sync);banner.addEventListener('pause',sync);
 toggle.addEventListener('click',()=>{if(banner.paused){manualPause=false;banner.play().catch(sync);}else{manualPause=true;banner.pause();}});
 const save=!!navigator.connection?.saveData;
 if(!reduced&&!save){if('IntersectionObserver' in window){new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting&&!manualPause)banner.play().catch(sync);else banner.pause();});},{threshold:.25}).observe(banner);}else banner.play().catch(sync);}
 document.addEventListener('visibilitychange',()=>{if(document.hidden)banner.pause();});sync();
}
// A dropdown near the lower edge opens upward when sufficient space exists.
drops.forEach(d=>d.addEventListener('toggle',()=>{if(!d.open)return;d.classList.remove('drop-up');if(desktop.matches){const box=d.getBoundingClientRect(), menu=d.querySelector('.dropdown');if(menu&&innerHeight-box.bottom<menu.scrollHeight&&box.top>menu.scrollHeight)d.classList.add('drop-up');}else{d.querySelector('summary').scrollIntoView({block:'nearest',behavior:reduced?'auto':'smooth'});}}));

document.querySelectorAll('[data-dashboard]').forEach(el=>{
 const tabs=[...el.querySelectorAll('[data-tab]')],panels=[...el.querySelectorAll('[data-panel]')],skeleton=el.querySelector('.dash-skeleton'),title=el.querySelector('[data-dash-title]');
 const initial=title.textContent, state=Vue?Vue.reactive({tab:'overview',loading:false}):{tab:'overview',loading:false};let timer;
 const paint=()=>{tabs.forEach(t=>{const active=t.dataset.tab===state.tab;t.classList.toggle('active',active);t.setAttribute('aria-pressed',String(active));});panels.forEach(p=>p.hidden=state.loading||p.dataset.panel!==state.tab);skeleton.hidden=!state.loading;title.textContent=state.tab==='overview'?initial:tabs.find(t=>t.dataset.tab===state.tab).textContent.trim().replace(/^[^\p{L}\p{N}]+/u,'');el.setAttribute('aria-busy',String(state.loading));};
 if(Vue)Vue.watchEffect(paint);else paint();tabs.forEach(t=>t.addEventListener('click',()=>{if(state.tab===t.dataset.tab&&!state.loading)return;clearTimeout(timer);state.tab=t.dataset.tab;state.loading=!reduced;if(!Vue)paint();timer=setTimeout(()=>{state.loading=false;if(!Vue)paint();},reduced?0:180);}));
});
})();

/* Phase 13: progressive enhancement for native POST forms. */
(()=>{
  const forms = document.querySelectorAll('form[data-wl-submit]');
  const reset = form => {
    form.removeAttribute('aria-busy');
    form.classList.remove('wl-submitting');
    form.querySelectorAll('[data-wl-original]').forEach(button=>{
      button.innerHTML=button.dataset.wlOriginal;
      delete button.dataset.wlOriginal;
      button.disabled=false;
      button.removeAttribute('aria-busy');
    });
  };
  forms.forEach(form=>{
    form.addEventListener('submit',event=>{
      if(form.classList.contains('wl-submitting')){event.preventDefault();return;}
      if(event.defaultPrevented)return;
      const button=event.submitter || form.querySelector('button[type="submit"]');
      form.classList.add('wl-submitting');form.setAttribute('aria-busy','true');
      if(button){
        button.dataset.wlOriginal=button.innerHTML;
        const spinner=document.createElement('span');spinner.className='wl-form-spinner';spinner.setAttribute('aria-hidden','true');
        button.replaceChildren(spinner);
        const label=document.createElement('span');label.className=form.classList.contains('newsletter-form')?'sr-only':'wl-submit-label';label.textContent=form.dataset.loadingLabel||'Sending…';button.append(label);
        button.setAttribute('aria-busy','true');
        // Both public submit buttons are unnamed: disabling cannot omit submitted data.
        button.disabled=true;
      }
    });
  });
  window.addEventListener('pageshow',()=>forms.forEach(reset));
  const confirmationId=location.hash==='#newsletter-confirmation'?'newsletter-confirmation':location.hash==='#contact-confirmation'?'contact-confirmation':null;
  const confirmation=confirmationId&&document.getElementById(confirmationId);
  if(confirmation && confirmation.childElementCount) confirmation.focus({preventScroll:true});
})();
