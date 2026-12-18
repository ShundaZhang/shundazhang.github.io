(() => {
  const zh = document.documentElement.lang.startsWith('zh');
  const lab = document.querySelector('.lab');
  const boxes = [...lab.querySelectorAll('input')];
  function simulate() {
    const [add, disk, usb, revoke] = boxes.map(box => box.checked);
    lab.querySelector('code').textContent = 'db = {' + (add ? 'A, B' : 'A') +
      '}    dbx = {' + (revoke ? 'A' : '') + '}';
    lab.querySelectorAll('output').forEach((out, i) => {
      const useB = i ? usb : disk;
      const denied = !useB && revoke;
      const unknown = useB && !add;
      const result = denied ? (zh ? '禁止 · 命中 dbx' : 'Denied by dbx') :
        unknown ? (zh ? '拒绝 · db 未授权' : 'Not in db') : (zh ? '允许启动' : 'Allowed');
      out.textContent = (useB ? 'B' : 'A') + ' → ' + result;
      out.dataset.ok = String(!denied && !unknown);
    });
  }
  lab.addEventListener('change', simulate);
  lab.querySelector('button').onclick = () => {
    boxes.forEach(box => box.checked = false);
    simulate();
  };
  simulate();
  lab.hidden = false;
  const sections = [...document.querySelectorAll('main section')];
  const links = [...document.querySelectorAll('nav a')];
  const langs = document.querySelectorAll('[data-atlas-lang]');
  let current;
  function highlight() {
    const active = sections.filter(s => s.getBoundingClientRect().top < 110).pop();
    if (active === current) return;
    current = active;
    links.forEach((a, i) => {
      if (sections[i] === active) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
    langs.forEach(a => a.hash = active ? active.id : '');
  }
  addEventListener('scroll', highlight, {passive:true});
  addEventListener('resize', highlight);
  highlight();
})();
