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

  /* Hero: the machine works through the run, then prints the ticket */
  const rig = $('#rig');
  const steps = $$('.screen li', rig);
  let timers = [];
  function run() {
    timers.forEach(clearTimeout);
    steps.forEach((li) => li.classList.add('todo'));
    rig.classList.add('busy');
    timers = steps.map((li, i) => setTimeout(() => li.classList.remove('todo'), 350 + i * 260));
    timers.push(setTimeout(() => rig.classList.remove('busy'), 600 + steps.length * 260));
  }
  if (calm) $('#rerun').hidden = true;
  else {
    $('#rerun').addEventListener('click', run);
    run();
  }

  /* Sections arrive once */
  if (!calm) {
    const late = $$('main h2, .sub, .case > *, .controls, .board > *, .keys > div, .scores, .terminal, .cart, details, .answer')
      .filter((el) => el.getBoundingClientRect().top > innerHeight);
    const watch = new IntersectionObserver((hits) => {
      hits.filter((h) => h.isIntersecting).forEach((h, i) => {
        const el = h.target;
        watch.unobserve(el);
        el.style.transitionDelay = Math.min(i * 60, 240) + 'ms';
        el.classList.add('seen');
        el.classList.remove('wait');
        setTimeout(() => { el.classList.remove('seen'); el.style.transitionDelay = ''; }, 900);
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
  const say = $('#say');
  const slots = $$('#slots li');
  const hint = say.textContent;
  const empty = slots.map((li) => li.textContent);
  const found = new Set();

  function catchIt(i) {
    if (found.has(i)) return;
    found.add(i);
    lines.filter((b) => b.dataset.cheat === String(i)).forEach((b) => { b.classList.remove('clean'); b.classList.add('caught'); });
    slots[i].textContent = CHEATS[i];
    slots[i].classList.add('hit');
    $('#found').textContent = found.size;
    say.textContent = found.size === CHEATS.length
      ? 'That is all three. The tests passed, and the calculator was still wrong.'
      : 'Caught one. Keep looking.';
  }
  lines.forEach((b) => b.addEventListener('click', () => {
    if (b.dataset.cheat) return catchIt(Number(b.dataset.cheat));
    if (found.size === CHEATS.length) return;
    b.classList.add('clean');
    say.textContent = b.textContent.includes('days * 2')
      ? 'Good eye. This is the actual bug, because the Rs 5 rate is missing. The cheats are what hide it.'
      : 'Nothing wrong with that line. Keep looking.';
  }));
  $('#reveal').addEventListener('click', () => CHEATS.forEach((_, i) => catchIt(i)));
  $('#reset').addEventListener('click', () => {
    found.clear();
    lines.forEach((b) => b.classList.remove('caught', 'clean'));
    slots.forEach((li, i) => { li.textContent = empty[i]; li.classList.remove('hit'); });
    say.textContent = hint;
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
  const ICONS = {
    'Requirements engineer': 'M9 3h6v4H9z M15 5h3a1.5 1.5 0 0 1 1.5 1.5V21h-15V6.5A1.5 1.5 0 0 1 6 5h3 M8.5 12h7 M8.5 16h4',
    'Project manager': 'M5 22V3 M5 4h14l-3.5 4.5L19 13H5',
    'Architect': 'M12 3a2.2 2.2 0 1 0 0 4.4A2.2 2.2 0 1 0 12 3 M11 7.2 5.5 21 M13 7.2 18.5 21 M8 15.5c2.5 1.3 5.5 1.3 8 0',
    'Test author': 'M8.5 3h7 M10 3v6.5L4.5 19a1.4 1.4 0 0 0 1.2 2h12.6a1.4 1.4 0 0 0 1.2-2L14 9.5V3 M7.5 15h9',
    'Developer': 'M8 7l-5 5 5 5 M16 7l5 5-5 5 M13.5 5l-3 14',
    'Code reviewer': 'M10.5 3.5a7 7 0 1 0 0 14a7 7 0 1 0 0-14 M15.8 15.8 21 21 M7.5 10.5l2.2 2.2 3.8-4',
    'Security engineer': 'M12 22c5-2.2 8-5 8-10V5l-8-3-8 3v7c0 5 3 7.8 8 10z M12 8.5a2 2 0 1 0 0 4a2 2 0 1 0 0-4 M12 12.5V16',
    'QA engineer': 'M8 9a4 4 0 0 1 8 0 M7 9h10v6a5 5 0 0 1-10 0z M12 9v11 M3 13h4 M17 13h4 M4 6l3 3.5 M20 6l-3 3.5 M4 20l3.5-3 M20 20l-3.5-3',
    'Operations engineer': 'M3 4h18v7H3z M3 13h18v7H3z M7 7.5h.01 M7 16.5h.01 M12 7.5h5 M12 16.5h5',
    'Release tester': 'M21 7.5 12 3 3 7.5v9L12 21l9-4.5z M3 7.5l9 4.5 9-4.5 M12 12v9'
  };
  function icon(name) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', ICONS[name]);
    svg.append(path);
    return svg;
  }
  const tiles = $('#tiles');
  const card = $('#card');

  function show(agent) {
    const facts = make('dl');
    [['It hunts for', agent.hunt], ['It may write', agent.write]].forEach(([k, v]) => facts.append(make('dt', k), make('dd', v)));
    const run = make('p', '', 'run');
    run.append(make('b', 'In the expense splitter run'), agent.run);
    const head = make('header', '', agent.phase);
    head.append(icon(agent.name), make('h3', agent.name));
    card.replaceChildren(head, make('p', agent.q, 'q'), facts, run);
    $$('button', tiles).forEach((b) => b.setAttribute('aria-pressed', b.textContent === agent.name));
  }
  TEAM.forEach(([phase, agents]) => {
    const row = make('div', '', phase.toLowerCase());
    agents.forEach((agent) => {
      agent.phase = phase.toLowerCase();
      const b = make('button');
      b.append(icon(agent.name), make('span', agent.name));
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

  /* Questions: a list with one big answer on wide screens, a plain accordion on small ones */
  const wide = matchMedia('(min-width: 1081px)');
  const asks = $$('#faq details');
  const answer = $('#answer');
  const PHASES = ['decide', 'build', 'ship'];
  function reply(d) {
    const i = asks.indexOf(d);
    answer.className = 'answer ' + PHASES[i % 3];
    answer.replaceChildren(make('h3', $('summary', d).textContent), $('p', d).cloneNode(true));
    asks.forEach((x) => x.classList.toggle('chosen', x === d));
  }
  function layout() {
    answer.hidden = !wide.matches;
    if (wide.matches) { asks.forEach((d) => { d.open = false; }); reply($('#faq .chosen') || asks[0]); }
  }
  asks.forEach((d) => $('summary', d).addEventListener('click', (e) => {
    if (wide.matches) { e.preventDefault(); reply(d); }
  }));
  wide.addEventListener('change', layout);
  layout();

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
  async function copy(text, done) {
    try { await navigator.clipboard.writeText(text); done(true); } catch (err) { done(false); }
  }
  $$('.copy').forEach((b) => b.addEventListener('click', () => {
    const pre = b.previousElementSibling;
    copy(pre.textContent, (ok) => {
      if (!ok) getSelection().selectAllChildren(pre);
      b.textContent = ok ? 'Copied' : 'Selected';
      setTimeout(() => { b.textContent = 'Copy'; }, 1600);
    });
  }));
  $$('.bigkey').forEach((b) => b.addEventListener('click', () => copy(b.dataset.copy, (ok) => {
    const tag = $('span', b);
    tag.textContent = ok ? 'Copied' : 'Could not copy';
    setTimeout(() => { tag.textContent = ''; }, 1600);
  })));
})();
