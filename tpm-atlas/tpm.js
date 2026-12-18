(() => {
  const zh = document.documentElement.lang.startsWith('zh');
  const lab = document.querySelector('.lab');
  const [a,b] = lab.querySelectorAll('input');
  const [swap,reset] = lab.querySelectorAll('button');
  const display = lab.querySelector('.hashes');
  let version = 0;
  const hex = bytes => Array.from(bytes, x => x.toString(16).padStart(2,'0')).join('');
  const H = async data => new Uint8Array(await crypto.subtle.digest('SHA-256',data));
  async function update() {
    const n = ++version;
    const enc = new TextEncoder();
    const [A,B] = await Promise.all([H(enc.encode(a.value)),H(enc.encode(b.value))]);
    const p1 = await H(new Uint8Array([...new Uint8Array(32),...A]));
    const p2 = await H(new Uint8Array([...p1,...B]));
    const [d1,d2] = await Promise.all([H(p1),H(p2)]);
    if(n !== version) return;
    const fields = [['H(A)',A],['P₁',p1],['H(P₁) · Quote 1',d1],['H(B)',B],['P₂',p2],['H(P₂) · Quote 2',d2]];
    display.replaceChildren(...fields.map(([label,value]) => {
      const row=document.createElement('div');
      const b=document.createElement('b');
      const c=document.createElement('code');
      b.textContent=label;
      c.textContent=hex(value);
      row.append(b,c);
      return row;
    }));
  }
  if(window.crypto?.subtle){
    lab.hidden=false;
    lab.addEventListener('input',update);
    swap.onclick=()=>{ [a.value,b.value]=[b.value,a.value]; update(); };
    reset.onclick=()=>{ a.value=a.defaultValue; b.value=b.defaultValue; update(); };
    update();
  }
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
