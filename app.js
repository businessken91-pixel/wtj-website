function syncPressed(sel,btn){
  document.querySelectorAll(sel).forEach(b=>b.setAttribute('aria-pressed',b===btn?'true':'false'));
}
function switchMediaTab(tab,btn){
  document.querySelectorAll('.media-tab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.media-content').forEach(c=>c.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('mt-'+tab).classList.add('active');
  syncPressed('.media-tab',btn);
}
function toggleMenu(){
  const open=document.getElementById('mobile-menu').classList.toggle('open');
  const burger=document.querySelector('.hamburger');
  if(burger)burger.setAttribute('aria-expanded',open?'true':'false');
}
function showSchoolTab(tab,btn){
  document.querySelectorAll('.s-content').forEach(c=>c.classList.remove('active'));
  document.querySelectorAll('.s-tab').forEach(b=>b.classList.remove('active'));
  document.getElementById('st-'+tab).classList.add('active');
  btn.classList.add('active');
  syncPressed('.s-tab',btn);
}
function filterAthletes(cat,btn){
  document.querySelectorAll('.filter-btn').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');
  syncPressed('.filter-btn',btn);
  document.querySelectorAll('.ath-card').forEach(c=>{
    c.style.display=(cat==='all'||c.dataset.cat.includes(cat))?'block':'none';
  });
}
function handleForm(e){
  e.preventDefault();
  const btn=e.target.querySelector('.f-submit');
  const live=document.getElementById('form-status');
  if(live)live.textContent='Your message has been sent. We respond to all inquiries within 2 business days.';
  btn.textContent='Message Sent ✓';
  btn.style.background='#155724';
  setTimeout(()=>{
    btn.textContent='Send Message →';
    btn.style.background='';
    if(live)live.textContent='';
    e.target.reset();
  },3000);
}
// Elements driven by onclick are reachable by Tab; make them respond to
// Enter and Space the way a real button does.
document.addEventListener('keydown',function(e){
  if(e.key!=='Enter'&&e.key!==' ')return;
  const el=e.target.closest('[role="button"][tabindex="0"]');
  if(!el)return;
  e.preventDefault();
  el.click();
});




// Tabs and filters still set aria state on load.
document.addEventListener('DOMContentLoaded',function(){
  document.querySelectorAll('.media-tab,.s-tab,.filter-btn').forEach(function(b){
    b.setAttribute('aria-pressed',b.classList.contains('active')?'true':'false');
  });
});
