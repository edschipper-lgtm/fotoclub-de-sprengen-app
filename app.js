const LEDEN_LOGIN_URL = 'https://script.google.com/macros/s/AKfycbx_Mf0zTHEdq3-m-pPsaufG4jyR5eqdIMq2vFCM--vtSyGknp2sEK2H_VWTyuDccht3/exec';

const NAV_PAGES = [
  ['home', '🏠 Home'],
  ['nieuws', '📰 Nieuws'],
  ['activiteiten', '📅 Activiteiten'],
  ['jaarprogramma', '🗓️ Jaarprogramma'],
  ['fotos', '📷 Foto’s'],
  ['workshops', '🎓 Workshops'],
  ['expo', '🖼️ EXPO'],
  ['contact', '✉️ Contact'],
  ['leden', '🔐 Leden'],
  ['zoeken', '🔍 Zoeken']
];

const MEMBERS = [
  'Babs Boelens', 'Ben van Damme', 'Martin Dijkslag', 'Dick de Groot',
  'Herman Hollak', 'Maria Jutten', 'Henk Leurink', 'Martin Mornout',
  'Gerda Rorije', 'Jannes Rosman', 'Ed Schipper', 'Gerhard Tibben',
  'Miranda van Triest'
];

const PHOTO_SECTIONS = [
  ['maandfoto', 'Maandfoto’s'],
  ['workshopfoto', 'Foto’s uit workshops'],
  ['estafette', 'Estafettefoto’s'],
  ['ledenfotos', 'Fotopagina’s van leden']
];

const PROGRAM_EVENTS = [
  { date: '2026-09-15', label: '15 september 2026', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2026-09-29', label: '29 september 2026', activity: 'Mentoraat met Theo Bijker', type: 'Mentoravond', time: '19:30' },
  { date: '2026-09-29', label: '29 september 2026', activity: 'Dag met leerlingen van de Noordgouw · 850 jaar Heerde', type: 'Bijzondere activiteit', time: '09:00' },
  { date: '2026-10-20', label: '20 oktober 2026', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2026-11-03', label: '3 november 2026', activity: 'Mentoraat met Theo Bijker', type: 'Mentoravond', time: '19:30' },
  { date: '2026-11-17', label: '17 november 2026', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2026-12-15', label: '15 december 2026', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2027-01-12', label: '12 januari 2027', activity: 'Mentoraat met Theo Bijker', type: 'Mentoravond', time: '19:30' },
  { date: '2027-01-19', label: '19 januari 2027', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2027-02-16', label: '16 februari 2027', activity: 'Jaarvergadering · jaarverslag, jaarrekening en bestuursverkiezing', type: 'Clubavond', time: '19:30' },
  { date: '2027-03-02', label: '2 maart 2027', activity: 'Mentoraat met Theo Bijker', type: 'Mentoravond', time: '19:30' },
  { date: '2027-03-16', label: '16 maart 2027', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2027-04-20', label: '20 april 2027', activity: 'Clubavond · maandfoto’s bespreken', type: 'Clubavond', time: '19:30' },
  { date: '2027-05-11', label: '11 mei 2027', activity: 'Mentoraat met Theo Bijker', type: 'Mentoravond', time: '19:30' },
  { date: '2027-05-18', label: '18 mei 2027', activity: 'Laatste clubavond · presentatie estafettefoto’s en afsluiting', type: 'Clubavond', time: '19:30' }
];

let appData = {};
let currentGallery = [];
let currentImgIndex = 0;

const $ = (s) => document.querySelector(s);

function el(tag, cls = '', text = '') {
  const x = document.createElement(tag);
  if (cls) x.className = cls;
  if (text) x.textContent = text;
  return x;
}

function dedupeBlocks(lines) {
  const seen = new Set();
  const out = [];
  for (const line of (lines || [])) {
    const t = (typeof line === 'string' ? line : line?.text || '').trim();
    if (!t) continue;
    const key = t.toLowerCase().replace(/\s+/g, ' ');
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(t);
  }
  return out;
}

function textPanel(lines) {
  const box = el('section', 'panel');
  for (const t of dedupeBlocks(lines)) {
    box.append(el('p', '', t));
  }
  return box;
}

function openViewer(images, index) {
  currentGallery = images;
  currentImgIndex = index;
  updateViewerImage();
  $('#viewer').showModal();
}

function updateViewerImage() {
  if (!currentGallery.length) return;
  const item = currentGallery[currentImgIndex];
  const src = typeof item === 'string' ? item : item.src || item.url;
  $('#large').src = src;
  $('#img-counter').textContent = `${currentImgIndex + 1} / ${currentGallery.length}`;
}

function canonicalImgKey(url) {
  try {
    const u = new URL(url);
    const cleanPath = u.pathname
      .toLowerCase()
      .replace(/\/\d+x\d+\//g, '/')
      .replace(/\/s[a-z0-9_-]+\//gi, '/')
      .replace(/\/+$/, '');
    return `${u.hostname.toLowerCase()}${cleanPath}`;
  } catch {
    return String(url || '').toLowerCase().split('?')[0];
  }
}

function dedupeImages(images) {
  const seen = new Set();
  const out = [];
  for (const item of (images || [])) {
    const src = typeof item === 'string' ? item : item?.src || item?.url;
    if (!src) continue;
    const key = canonicalImgKey(src);
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(item);
  }
  return out;
}

function gallery(images) {
  const grid = el('div', 'grid');
  const valid = dedupeImages((images || []).filter(Boolean));
  valid.forEach((item, idx) => {
    const src = typeof item === 'string' ? item : item.src || item.url;
    if (!src) return;
    const img = el('img');
    img.src = src;
    img.loading = 'lazy';
    img.alt = typeof item === 'object' ? item.alt || 'Clubfoto' : 'Clubfoto';
    img.onclick = () => openViewer(valid, idx);
    grid.append(img);
  });
  return grid;
}

function downloadICS(event) {
  const d = event.date.replace(/-/g, '');
  const [hh, mm] = event.time.split(':');
  const start = `${d}T${hh}${mm}00`;
  const endH = String(Number(hh) + 2).padStart(2, '0');
  const end = `${d}T${endH}${mm}00`;
  const ics = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Fotoclub De Sprengen//NL',
    'BEGIN:VEVENT',
    `DTSTART:${start}`,
    `DTEND:${end}`,
    `SUMMARY:${event.type} - ${event.activity}`,
    'LOCATION:Dorpshuis De Heerd\, Griftstraat 8\, Heerde',
    'END:VEVENT',
    'END:VCALENDAR'
  ].join('\r\n');
  const blob = new Blob([ics], { type: 'text/calendar;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `sprengen-${event.date}.ics`;
  a.click();
  URL.revokeObjectURL(url);
}

function getNextClubEvening() {
  const today = new Date().toISOString().slice(0, 10);
  return PROGRAM_EVENTS.find(e => e.type === 'Clubavond' && e.date >= today) || null;
}

function getNextEvent() {
  const today = new Date().toISOString().slice(0, 10);
  return PROGRAM_EVENTS.find(e => e.date >= today) || null;
}

function getDeadlineInfo() {
  const evening = getNextClubEvening();
  if (!evening) return null;

  const [y, m, d] = evening.date.split('-').map(Number);
  const eveningDate = new Date(y, m - 1, d, 19, 30, 0);

  // Deadline is the Saturday before the club evening at 23:59:59
  const dayOfWeek = eveningDate.getDay(); // Tuesday = 2
  const daysToSubtract = dayOfWeek === 6 ? 7 : (dayOfWeek + 1);
  const deadline = new Date(y, m - 1, d - daysToSubtract, 23, 59, 59);

  const now = new Date();
  const msPerDay = 1000 * 60 * 60 * 24;
  const daysToEvening = Math.max(0, Math.ceil((eveningDate - now) / msPerDay));
  const daysToDeadline = Math.ceil((deadline - now) / msPerDay);

  const deadlineFormatted = deadline.toLocaleDateString('nl-NL', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
  });

  return {
    evening,
    daysToEvening,
    daysToDeadline,
    deadlineFormatted,
    passed: now > deadline
  };
}

function renderDeadlineBanner() {
  const info = getDeadlineInfo();
  if (!info) return null;
  const banner = el('div', 'deadline-banner');
  const eveningText = info.daysToEvening === 0
    ? 'vandaag'
    : `nog ${info.daysToEvening} ${info.daysToEvening === 1 ? 'dag' : 'dagen'}`;

  const deadlineText = info.passed
    ? `Deadline verstreken (${info.deadlineFormatted} om 23:59 uur)`
    : `nog ${Math.max(0, info.daysToDeadline)} ${Math.max(0, info.daysToDeadline) === 1 ? 'dag' : 'dagen'} tot de deadline (${info.deadlineFormatted} om 23:59 uur)`;

  banner.innerHTML = `<strong>⏱️ Maandfoto deadline:</strong> ${eveningText} tot de clubavond (${info.evening.label}) · <strong>${deadlineText}</strong>.`;
  return banner;
}

function renderBreadcrumbs(key) {
  const bc = $('#breadcrumbs');
  bc.replaceChildren();
  if (key === 'home') return;

  const addLink = (label, target) => {
    const a = el('a', '', label);
    a.onclick = () => render(target);
    bc.append(a);
  };

  addLink('Home', 'home');
  bc.append(' › ');

  if (key.startsWith('member:')) {
    addLink('Foto’s', 'fotos');
    bc.append(' › ');
    addLink('Fotopagina’s leden', 'ledenfotos');
    bc.append(` › ${key.slice(7)}`);
  } else if (['maandfoto', 'workshopfoto', 'estafette', 'ledenfotos'].includes(key)) {
    addLink('Foto’s', 'fotos');
    bc.append(` › ${PHOTO_SECTIONS.find(s => s[0] === key)?.[1] || key}`);
  } else {
    bc.append(NAV_PAGES.find(p => p[0] === key)?.[1]?.replace(/^[^ ]+ /, '') || key);
  }
}

function normalizeKey(v) {
  return String(v || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]/g, '');
}

function getPageData(key) {
  const all = appData.pages || {};
  if (all[key]) return all[key];
  const fallbackMap = {
    nieuws: ['news', 'nieuws'],
    activiteiten: ['events', 'activiteiten'],
    jaarprogramma: ['program', 'jaarprogramma'],
    fotos: ['gallery', 'fotos', 'foto-s'],
    maandfoto: ['month', 'maandfoto', 'maandfoto-s', 'maandfotos'],
    estafette: ['relay', 'estafette', 'estafette-foto', 'estafettefoto'],
    ledenfotos: ['photomembers', 'ledenfotos', 'fotopagina-s-leden'],
    workshopfoto: ['workshops', 'workshopfoto', 'foto-s-uit-workshops']
  };
  const candidates = fallbackMap[key] || [key];
  for (const c of candidates) {
    if (all[c]) return all[c];
  }
  const foundKey = Object.keys(all).find(k =>
    candidates.some(c => normalizeKey(k) === normalizeKey(c)) ||
    normalizeKey(all[k]?.title).includes(normalizeKey(key))
  );
  if (foundKey) return all[foundKey];
  if (key.startsWith('member:')) {
    const memberName = key.slice(7);
    const slug = memberName.toLowerCase().replace(/[^a-z0-9]+/g, '-');
    if (all['member_' + slug]) return all['member_' + slug];
    const mKey = Object.keys(all).find(k => normalizeKey(k).endsWith(normalizeKey(memberName)) || normalizeKey(all[k]?.title) === normalizeKey(memberName));
    if (mKey) return all[mKey];
  }
  return {};
}

function searchAllContent(query) {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const results = [];
  const pages = appData.pages || {};

  // Search pages & members in site-content.json
  for (const [key, page] of Object.entries(pages)) {
    const title = page.title || key;
    const blocks = (page.blocks || []).map(b => typeof b === 'string' ? b : b.text || '');
    const matchedBlocks = blocks.filter(b => b.toLowerCase().includes(q));
    if (title.toLowerCase().includes(q) || matchedBlocks.length) {
      const targetKey = key.startsWith('member:') ? key : key;
      results.push({
        category: key.startsWith('member:') ? 'Ledenpagina' : 'Pagina',
        title,
        snippet: matchedBlocks[0] || blocks[0] || '',
        targetKey
      });
    }
  }

  // Search members list
  for (const name of MEMBERS) {
    if (name.toLowerCase().includes(q) && !results.some(r => r.title === name)) {
      results.push({
        category: 'Clublid',
        title: name,
        snippet: 'Open de persoonlijke fotopagina van dit lid.',
        targetKey: 'member:' + name
      });
    }
  }

  // Search program events
  for (const ev of PROGRAM_EVENTS) {
    if (ev.activity.toLowerCase().includes(q) || ev.type.toLowerCase().includes(q) || ev.label.toLowerCase().includes(q)) {
      results.push({
        category: 'Jaarprogramma',
        title: `${ev.label} · ${ev.type}`,
        snippet: ev.activity,
        targetKey: 'jaarprogramma'
      });
    }
  }

  return results;
}

function render(key) {
  renderBreadcrumbs(key);
  document.querySelectorAll('nav button').forEach(b => {
    const isPhotoSub = ['maandfoto', 'workshopfoto', 'estafette', 'ledenfotos'].includes(key) || key.startsWith('member:');
    b.classList.toggle('active', b.dataset.key === key || (b.dataset.key === 'fotos' && isPhotoSub));
  });

  const p = getPageData(key);
  const memberName = key.startsWith('member:') ? key.slice(7) : null;
  $('#title').textContent = memberName || p.title || NAV_PAGES.find(x => x[0] === key)?.[1] || key;

  const content = $('#content');
  content.className = '';
  content.replaceChildren();

  if (key !== 'home') {
    const backTarget = memberName ? 'ledenfotos' : ['maandfoto', 'workshopfoto', 'estafette', 'ledenfotos'].includes(key) ? 'fotos' : 'home';
    const back = el('button', 'btn-small', '← Terug');
    back.onclick = () => render(backTarget);
    content.append(back);
  }

  // HOME
  if (key === 'home') {
    const deadlineBanner = renderDeadlineBanner();
    if (deadlineBanner) content.append(deadlineBanner);

    const next = getNextEvent();
    if (next) {
      const card = el('section', 'panel highlight-card');
      card.append(el('h3', '', '📅 Eerstvolgende bijeenkomst'));
      card.append(el('p', '', `${next.label} om ${next.time} uur · ${next.type}`));
      card.append(el('p', '', next.activity));
      const calBtn = el('button', 'btn-small', 'Zet in agenda');
      calBtn.style.marginTop = '8px';
      calBtn.onclick = () => downloadICS(next);
      card.append(calBtn);
      content.append(card);
    }
    const blocks = (p.blocks || []).filter(Boolean);
    if (blocks.length) content.append(textPanel(blocks));
    if (p.images?.length) content.append(gallery(p.images));
    return;
  }

  // ZOEKEN OVER DE HELE APP
  if (key === 'zoeken') {
    $('#title').textContent = '🔍 Zoeken in de app';
    const box = el('section', 'panel');
    box.append(el('p', '', 'Zoek op nieuws, workshops, expo-info, maandthema’s, activiteiten of clubleden.'));
    const bar = el('div', 'search-bar');
    const input = el('input', 'search-input');
    input.type = 'search';
    input.placeholder = 'Bijv. monochroom, portret, workshop, expo, Theo Bijker...';
    const resultsBox = el('div');

    const runSearch = () => {
      resultsBox.replaceChildren();
      const q = input.value.trim();
      if (!q) {
        resultsBox.append(el('p', '', 'Typ een zoekterm om resultaten te tonen.'));
        return;
      }
      const matches = searchAllContent(q);
      if (!matches.length) {
        resultsBox.append(el('p', '', `Geen resultaten gevonden voor “${q}”.`));
        return;
      }
      matches.forEach(item => {
        const card = el('div', 'search-result-card');
        card.append(el('div', 'search-result-meta', item.category));
        const heading = el('strong', '', item.title);
        card.append(heading);
        if (item.snippet) card.append(el('p', '', item.snippet));
        const openBtn = el('button', 'btn-small', 'Openen');
        openBtn.onclick = () => render(item.targetKey);
        card.append(openBtn);
        resultsBox.append(card);
      });
    };

    input.oninput = runSearch;
    bar.append(input);
    box.append(bar, resultsBox);
    runSearch();
    content.append(box);
    return;
  }

  // LEDEN (met maandfoto-instructies & verplichte velden-melding)
  if (key === 'leden') {
    $('#title').textContent = '🔐 Inloggen voor clubleden';
    const deadlineBanner = renderDeadlineBanner();
    if (deadlineBanner) content.append(deadlineBanner);

    const box = el('section', 'panel');
    box.append(el('h3', '', 'Welkom bij Fotoclub De Sprengen'));
    box.append(el('p', '', 'Voer hieronder het gezamenlijke clubwachtwoord in.'));

    const rulesBox = el('div', 'panel');
    rulesBox.style.background = '#f4f8fb';
    rulesBox.innerHTML = `
      <h4 style="margin:0 0 6px;">Maandfoto</h4>
      <p style="margin:0 0 6px;">Je foto wordt automatisch verkleind naar 1500 pixels aan de langszijde en verkleind tot maximaal 1MB.</p>
      <p style="margin:0;"><strong>Alle velden zijn verplicht <span style="color:#c62828;">*</span></strong></p>
    `;
    box.append(rulesBox);

    const frame = el('iframe');
    frame.src = LEDEN_LOGIN_URL;
    frame.title = 'Beveiligde ledeninlog';
    frame.style.cssText = 'width:100%;height:80vh;min-height:600px;border:0;border-radius:8px';
    frame.setAttribute('referrerpolicy', 'no-referrer');
    box.append(frame);

    const open = el('a', 'photo-button', 'Open inlogpagina in nieuw tabblad');
    open.href = LEDEN_LOGIN_URL;
    open.target = '_blank';
    open.rel = 'noopener noreferrer';
    open.style.marginTop = '12px';
    box.append(open);
    content.append(box);
    return;
  }

  // FOTO'S OVERZICHT (geen foto's van verschillende onderdelen op dit tabblad)
  if (key === 'fotos') {
    const panel = el('section', 'group');
    panel.append(el('h3', '', 'Bekijk onze fotocollecties'));
    for (const [id, label] of PHOTO_SECTIONS) {
      const b = el('button', 'photo-button', label);
      b.style.margin = '6px 6px 0 0';
      b.onclick = () => render(id);
      panel.append(b);
    }
    content.append(panel);
    return;
  }

  // LEDENFOTO'S OVERZICHT MET ZOEKVELD
  if (key === 'ledenfotos') {
    const box = el('section', 'group');
    box.append(el('h3', '', 'Kies een clublid'));
    const search = el('input', 'search-input');
    search.type = 'search';
    search.placeholder = 'Zoek een clublid...';
    const list = el('div');
    const drawList = (filter = '') => {
      list.replaceChildren();
      MEMBERS.filter(m => m.toLowerCase().includes(filter.toLowerCase())).forEach(name => {
        const b = el('button', 'photo-button', name);
        b.style.margin = '6px 6px 0 0';
        b.onclick = () => render('member:' + name);
        list.append(b);
      });
    };
    search.oninput = (e) => drawList(e.target.value);
    drawList();
    box.append(search, list);
    content.append(box);
    return;
  }

  // JAARPROGRAMMA MET DEADLINE & "Zet in agenda" KNOPPEN
  if (key === 'jaarprogramma') {
    const deadlineBanner = renderDeadlineBanner();
    if (deadlineBanner) content.append(deadlineBanner);

    const intro = el('section', 'panel');
    intro.append(el('h3', '', 'Seizoen 2026-2027'));
    intro.append(el('p', '', 'Clubavonden: 19.30 uur in De Heerd. Mentoravonden: 19.30–22.00 uur in de Lounge bij De Heerd.'));
    content.append(intro);

    const grid = el('div', 'year-grid');
    for (const year of ['2026', '2027']) {
      const card = el('section', 'year-card');
      card.append(el('h3', '', year));
      for (const ev of PROGRAM_EVENTS.filter(x => x.date.startsWith(year))) {
        const row = el('div', 'event-row');
        const dateBox = el('div', 'event-date', ev.label.replace(' ' + year, ''));
        const detail = el('div', 'event-detail');
        detail.append(el('div', '', ev.activity), el('div', 'event-type', `${ev.type} · ${ev.time} uur`));
        const calBtn = el('button', 'btn-small', 'Zet in agenda');
        calBtn.title = 'Download agenda-item (.ics)';
        calBtn.onclick = () => downloadICS(ev);
        row.append(dateBox, detail, calBtn);
        card.append(row);
      }
      grid.append(card);
    }
    content.append(grid);
    return;
  }

  // CONTACT MET GOOGLE MAPS KNOP
  if (key === 'contact') {
    const blocks = (p.blocks || []).filter(x => !x.includes('[email protected]'));
    const box = textPanel(blocks);
    const actions = el('div');
    actions.style.cssText = 'display:flex;gap:10px;flex-wrap:wrap;margin-top:12px';
    const mail = el('a', 'photo-button', '✉️ E-mail sturen');
    mail.href = 'mailto:fotoclubdesprengen@gmail.com';
    actions.append(mail);
    box.append(actions);
    content.append(box);
    return;
  }

  // FOTOCOLLECTIES (maandfoto, workshopfoto, estafette)
  if (['maandfoto', 'workshopfoto', 'estafette'].includes(key)) {
    const hasGroups = Array.isArray(p.groups) && p.groups.length > 0;
    const blocks = (p.blocks || []).map(x => typeof x === 'string' ? x : x.text || '').filter(Boolean);
    if (!hasGroups && blocks.length) content.append(textPanel(blocks));

    if (hasGroups) {
      let lastYear = '';
      const seenPageImgs = new Set();
      for (const group of p.groups) {
        const rawTitle = group.title || group.name || 'Fotocollectie';
        const gTitle = rawTitle.toLowerCase();
        if (key === 'maandfoto' && (gTitle.includes('workshop') || gTitle.includes('estafette'))) continue;
        if (key === 'estafette' && (gTitle.includes('workshop') || gTitle.includes('maandfoto'))) continue;
        const yearMatch = rawTitle.match(/\b(20\d{2})\s*[-–]\s*(20\d{2})\b/);
        const normalizedYear = yearMatch ? `${yearMatch[1]} – ${yearMatch[2]}` : '';
        const isNewYear = Boolean(normalizedYear && normalizedYear !== lastYear);
        if (normalizedYear) lastYear = normalizedYear;

        const box = el('section', 'group');
        let displayTitle = rawTitle;
        if (key === 'estafette') {
          if (isNewYear) {
            box.append(el('h3', '', lastYear));
          }
          const serieTitle = rawTitle.replace(/\b20\d{2}\s*[-–]\s*20\d{2}\s*·?\s*/i, '').trim() || rawTitle;
          displayTitle = serieTitle;
          box.append(el('h4', '', serieTitle));
        } else {
          box.append(el('h3', '', displayTitle));
        }
        if (group.theme) box.append(el('p', '', 'Thema: ' + group.theme));
        if (group.blocks?.length) {
          const seenGrpLines = new Set();
          group.blocks.forEach(line => {
            const t = (typeof line === 'string' ? line : line.text || '').trim();
            const lk = t.toLowerCase();
            if (!t || t === rawTitle || t === displayTitle || t === group.theme || seenGrpLines.has(lk)) return;
            seenGrpLines.add(lk);
            box.append(el('p', '', t));
          });
        }
        if (group.images?.length) {
          const uniqueGrpImgs = dedupeImages(group.images).filter(img => {
            const src = typeof img === 'string' ? img : img?.src || img?.url;
            const ck = canonicalImgKey(src);
            if (!ck || seenPageImgs.has(ck)) return false;
            seenPageImgs.add(ck);
            return true;
          });
          if (uniqueGrpImgs.length) box.append(gallery(uniqueGrpImgs));
        }
        content.append(box);
      }
    }

    if (!hasGroups && p.images?.length) {
      const box = el('section', 'group');
      box.append(el('h3', '', 'Foto’s'));
      box.append(gallery(p.images));
      content.append(box);
    }

    // Alleen aanvullende subpagina's tonen als er nog geen groepen zijn
    const allPages = appData.pages || {};
    const prefixMap = { maandfoto: 'month', workshopfoto: 'workshop', estafette: 'relay' };
    const subEntries = !hasGroups ? Object.entries(allPages).filter(([k, v]) =>
      k !== key &&
      (k.startsWith(key + '_') || k.startsWith(prefixMap[key] + '_') || k.startsWith('sub_')) &&
      Array.isArray(v?.images) && v.images.length > 0 &&
      normalizeKey(v?.title || '').includes(prefixMap[key])
    ) : [];
    for (const [, sub] of subEntries) {
      const box = el('section', 'group');
      box.append(el('h3', '', sub.title || 'Fotocollectie'));
      if (sub.blocks?.length) box.append(textPanel(sub.blocks));
      box.append(gallery(sub.images));
      content.append(box);
    }

    if (!p.groups?.length && !p.images?.length && !subEntries.length) {
      const jimdoLinks = {
        maandfoto: 'https://www.fotoclubdesprengen.nl/foto-s/maandfoto-s/',
        workshopfoto: 'https://www.fotoclubdesprengen.nl/workshops/',
        estafette: 'https://www.fotoclubdesprengen.nl/foto-s/estafette-foto/'
      };
      const emptyBox = textPanel(['Voor deze collectie zijn nog geen foto’s gevonden in site-content.json (waarschijnlijk staan de foto’s op Jimdo in een galerij-widget die niet direct door sync_all.py wordt uitgelezen).']);
      if (jimdoLinks[key]) {
        const ext = el('a', 'photo-button', 'Bekijk op Jimdo-website');
        ext.href = jimdoLinks[key];
        ext.target = '_blank';
        ext.rel = 'noopener noreferrer';
        emptyBox.append(ext);
      }
      content.append(emptyBox);
    }
    return;
  }

  // STANDAARD PAGINA / LIDPAGINA
  const blocks = (p.blocks || []).map(x => typeof x === 'string' ? x : x.text || '').filter(Boolean);
  if (blocks.length) content.append(textPanel(blocks));
  if (p.images?.length) content.append(gallery(p.images));
  else if (memberName) {
    content.append(textPanel(['Voor dit lid zijn nog geen foto’s gevonden in de gesynchroniseerde gegevens.']));
  }
  if (!blocks.length && !p.images?.length && !memberName) {
    content.append(textPanel(['Er is nog geen inhoud beschikbaar voor deze pagina. Controleer de synchronisatie.']));
  }
}

// Init Navigatie & Lightbox
NAV_PAGES.forEach(([key, label]) => {
  const b = el('button', '', label);
  b.dataset.key = key;
  b.onclick = () => render(key);
  $('#nav').append(b);
});

$('#close').onclick = () => $('#viewer').close();
$('#prev-img').onclick = () => {
  if (!currentGallery.length) return;
  currentImgIndex = (currentImgIndex - 1 + currentGallery.length) % currentGallery.length;
  updateViewerImage();
};
$('#next-img').onclick = () => {
  if (!currentGallery.length) return;
  currentImgIndex = (currentImgIndex + 1) % currentGallery.length;
  updateViewerImage();
};
document.addEventListener('keydown', (e) => {
  if (!$('#viewer').open) return;
  if (e.key === 'ArrowLeft') $('#prev-img').click();
  if (e.key === 'ArrowRight') $('#next-img').click();
});

// Service Worker registreren
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('./sw.js').catch(() => {});
}

// Data laden
fetch('site-content.json')
  .then(r => { if (!r.ok) throw new Error('Gegevens ontbreken'); return r.json(); })
  .then(j => {
    appData = j;
    if (j.updated) $('#last-updated').textContent = `Laatst bijgewerkt: ${j.updated}`;
    render('home');
  })
  .catch(() => {
    $('#content').textContent = 'Websitegegevens zijn nog niet geladen. Controleer site-content.json.';
  });
