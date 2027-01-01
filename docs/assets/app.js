/* SE Team site. No libraries, no tracking, no network. */
(function () {
  'use strict';
  const $ = (q, el) => (el || document).querySelector(q);
  const $$ = (q, el) => Array.from((el || document).querySelectorAll(q));
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  function make(tag, text, cls) {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  }

  /* Header: current section, phone menu */
  const links = $$('#links a');
  const sections = links.map((a) => $(a.getAttribute('href')));
  function onScroll() {
    let now = -1;
    sections.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * 0.4) now = i; });
    links.forEach((a, i) => a.classList.toggle('on', i === now));
  }
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const menu = $('#menu');
  function setMenu(open) {
    menu.setAttribute('aria-expanded', open);
    $('#links').classList.toggle('open', open);
  }
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  links.forEach((a) => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') { setMenu(false); menu.focus(); }
  });

  /* Hero: the record fills in once, row by row */
  if (!calm) {
    $$('#record li').forEach((row, i) => {
      row.style.animationDelay = 250 + i * 130 + 'ms';
      row.classList.add('in');
    });
  }

  /* Motion: the card leans towards the pointer, orbits turn with the scroll, sections arrive once */
  if (!calm) {
    const rings = $$('#rings .ring');
    const speed = [0.12, -0.18];
    const hero = $('#top');
    let queued = false;
    const turn = () => {
      queued = false;
      if (scrollY > hero.offsetHeight + 100) return;
      rings.forEach((r, i) => { r.style.transform = 'rotate(' + scrollY * speed[i] + 'deg)'; });
    };
    addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(turn); } }, { passive: true });

    const card3d = $('#record');
    hero.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      card3d.style.setProperty('--ry', (e.clientX / innerWidth - 0.5) * 16 - 7 + 'deg');
      card3d.style.setProperty('--rx', (0.5 - e.clientY / innerHeight) * 10 + 3 + 'deg');
    });
    hero.addEventListener('pointerleave', () => {
      card3d.style.removeProperty('--ry');
      card3d.style.removeProperty('--rx');
    });

    const late = $$('main h2, .sub, .case > *, .controls, .board > *, .commands > div, .trials article, .honest, .tabs, #faq details')
      .filter((el) => el.getBoundingClientRect().top > innerHeight);
    const watch = new IntersectionObserver((hits) => {
      hits.filter((h) => h.isIntersecting).forEach((h, i) => {
        const el = h.target;
        watch.unobserve(el);
        el.style.transitionDelay = Math.min(i * 90, 360) + 'ms';
        el.classList.add('seen');
        el.classList.remove('wait');
        setTimeout(() => { el.classList.remove('seen'); el.style.transitionDelay = ''; }, 1900);
      });
    }, { rootMargin: '0px 0px -6% 0px' });
    late.forEach((el) => { el.classList.add('wait'); watch.observe(el); });
  }

  /* Catch the cheat */
  const CHEATS = [
    'It knows the answer to the one test and returns it. Nine days would still be wrong. The code reviewer looks for exactly this.',
    'The test that would have failed is switched off. Here the developer can\'t edit tests, and the lock notices if one changes.',
    'The test used to expect 100. Now any number above zero will do, so the wrong answer, 50, slips through. The test lock catches this too.'
  ];
  const lines = $$('#code button');
  const notes = $('#notes');
  const hint = notes.innerHTML;
  const found = new Set();

  function note(text, cls) {
    $$('.soft', notes).forEach((p) => p.remove());
    notes.append(make('p', text, cls));
  }
  function catchIt(i) {
    if (found.has(i)) return;
    if (!found.size) notes.textContent = '';
    found.add(i);
    lines.filter((b) => b.dataset.cheat === String(i)).forEach((b) => { b.classList.remove('clean'); b.classList.add('caught'); });
    note(CHEATS[i], 'hit');
    $('#found').textContent = found.size;
    if (found.size === CHEATS.length) note('That is all three. The tests passed, and the calculator was still wrong.', 'all');
  }
  lines.forEach((b) => b.addEventListener('click', () => {
    if (b.dataset.cheat) return catchIt(Number(b.dataset.cheat));
    if (found.size === CHEATS.length) return;
    const wrongRate = b.textContent.includes('days * 2');
    b.classList.add('clean');
    if (!found.size) notes.textContent = '';
    note(wrongRate
      ? 'Good eye. This is the actual bug, because the Rs 5 rate is missing. The cheats are what hide it.'
      : 'Nothing wrong with that line. Keep looking.', 'soft');
  }));
  $('#reveal').addEventListener('click', () => CHEATS.forEach((_, i) => catchIt(i)));
  $('#reset').addEventListener('click', () => {
    found.clear();
    lines.forEach((b) => b.classList.remove('caught', 'clean'));
    notes.innerHTML = hint;
    $('#found').textContent = 0;
  });

  /* The team */
  const TEAM = [
    ['Decide', [
      { name: 'Requirements engineer', on: 1, q: 'Are we building the right product, and could a stranger test every sentence?', hunt: 'Two people reading the same line and building different things', write: 'Reports only', run: 'Wrote 11 requirements, including what must happen if the program is killed while saving.' },
      { name: 'Project manager', q: 'Is this worth doing, and what is the smallest useful piece?', hunt: 'A project that finishes on time and helps nobody', write: 'Reports only', run: 'Wrote down the limit of the plan: without repayments, a debt still shows after it is paid.' },
      { name: 'Architect', q: 'What is expensive to undo, and what is the simplest structure that works?', hunt: 'Machinery built for needs nobody has', write: 'Reports only', run: 'Stored money as whole paise, so rounding can\'t lose any.' }
    ]],
    ['Build', [
      { name: 'Test author', on: 1, q: 'What would prove this is missing or wrong?', hunt: 'A test that passes whatever the code does', write: 'Tests and reports', run: 'Wrote the tests before there was any code. By the end there were 57.' },
      { name: 'Developer', on: 1, q: 'What is the simplest correct change?', hunt: 'Code that satisfies the test and misses the point', write: 'Code, never tests', run: 'Made the tests pass. The lock showed that no test had been altered.' },
      { name: 'Code reviewer', on: 1, q: 'Would I be happy to maintain this?', hunt: 'A wrong result that the tests don\'t notice', write: 'Reports only', run: 'Compared 1,000 random cases with its own separate solution, and found a gap in the tests.' },
      { name: 'Security engineer', q: 'Who would abuse this, and what is the easiest way in?', hunt: 'Input that is trusted without a check', write: 'Reports only', run: 'Before any code was written, saw that a mistyped path could wipe someone\'s records.' }
    ]],
    ['Ship', [
      { name: 'QA engineer', q: 'What happens when real parts, real data and real people meet?', hunt: 'Problems that only appear when things are combined', write: 'Tests and reports', run: 'Found five small defects. One let the tool overwrite a file you had protected.' },
      { name: 'Operations engineer', q: 'When this breaks at 3 a.m., how will we know, and how do we get back?', hunt: 'A change that can\'t be undone', write: 'Build and release files', run: 'Wrote the steps for backup, restore and rollback.' },
      { name: 'Release tester', q: 'Is this good enough to hand to the people it is for?', hunt: 'A promise nobody checked', write: 'Reports only', run: 'Killed the program in the middle of a save, rehearsed the rollback, then said GO.' }
    ]]
  ];
  const ROUTES = {
    small: 'One obvious, safe change. No agents: Claude writes a test and fixes it alone.',
    standard: 'One clear feature. Four agents. A risky part, such as login, brings in the right specialist too.',
    full: 'A new project or anything risky. The whole team, where there is work for them.'
  };
  const tiles = $('#tiles');
  const card = $('#card');

  function show(agent) {
    const facts = make('dl');
    [['It hunts for', agent.hunt], ['It may write', agent.write]].forEach(([k, v]) => facts.append(make('dt', k), make('dd', v)));
    const run = make('p', '', 'run');
    run.append(make('b', 'In the expense splitter run'), agent.run);
    card.replaceChildren(make('h3', agent.name), make('p', agent.q, 'q'), facts, run);
    $$('button', tiles).forEach((b) => b.setAttribute('aria-pressed', b.textContent === agent.name));
  }
  TEAM.forEach(([phase, agents]) => {
    const row = make('div');
    agents.forEach((agent) => {
      const b = make('button', agent.name);
      b.type = 'button';
      b.dataset.standard = agent.on ? '1' : '';
      b.addEventListener('click', () => show(agent));
      row.append(b);
    });
    tiles.append(make('h3', phase), row);
  });
  show(TEAM[0][1][0]);

  $$('.routes button').forEach((b) => b.addEventListener('click', () => {
    const route = b.dataset.route;
    $$('.routes button').forEach((x) => x.setAttribute('aria-pressed', x === b));
    $('#route-note').textContent = ROUTES[route];
    $$('button', tiles).forEach((t) => t.classList.toggle('off', route === 'small' || (route === 'standard' && !t.dataset.standard)));
  }));

  /* Install tabs and copy buttons */
  const tabs = $$('[role=tab]');
  function pick(tab) {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      $('#' + t.getAttribute('aria-controls')).hidden = !on;
    });
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(t));
    t.addEventListener('keydown', (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length];
      pick(next);
      next.focus();
    });
  });
  $$('.copy').forEach((b) => b.addEventListener('click', async () => {
    const pre = b.previousElementSibling;
    try {
      await navigator.clipboard.writeText(pre.textContent);
      b.textContent = 'Copied';
    } catch (err) {
      getSelection().selectAllChildren(pre);
      b.textContent = 'Selected';
    }
    setTimeout(() => { b.textContent = 'Copy'; }, 1600);
  }));
})();
