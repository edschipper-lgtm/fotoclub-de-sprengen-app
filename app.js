const LEDEN_LOGIN_URL = 'https://script.google.com/macros/s/AKfycbx_Mf0zTHEdq3-m-pPsaufG4jyR5eqdIMq2vFCM--vtSyGknp2sEK2H_VWTyuDccht3/exec';
const UPLOAD_URL = 'https://script.google.com/macros/s/AKfycbwygxRsnKb2V8m6NGVhtmMvxTqtv9fyq2ZiqG3amauzPlWknhVuz_hH13EPYHNKdXSO/exec';

const NAV_PAGES = [
  ['home', '🏠 Home'],
  ['nieuws', '📰 Nieuws'],
  ['activiteiten', '📅 Activiteiten'],
  ['jaarprogramma', '🗓️ Jaarprogramma'],
  ['fotos', '📷 Foto’s'],
  ['workshops', '🎓 Workshops'],
  ['expo', '🖼️ EXPO'],
  ['contact', '✉️ Contact'],
  ['leden', '🔐 Leden']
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

function textPanel(lines) {
  const box = el('section', 'panel');
  for (const line of lines) {
    const t = typeof line === 'string' ? line : line.text || '';
    if (t) box.append(el('p', '', t));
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

function gallery(images) {
  const grid = el('div', 'grid');
  const valid = (images || []).filter(Boolean);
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

function getNextEvent() {
  const today = new Date().toISOString().slice(0, 10);
  return PROGRAM_EVENTS.find(e => e.date >= today) || null;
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

function renderUploadPanel() {
  const host = el('section', 'panel');
  host.append(el('h3', '', '📷 Maandfoto insturen'));
  const btn = el('button', 'photo-button', 'Foto uploaden');
  const frameBox = el('div');
  frameBox.style.marginTop = '12px';
  btn.onclick = () => {
    frameBox.replaceChildren();
    const iframe = el('iframe');
    iframe.src = UPLOAD_URL;
    iframe.title = 'Maandfoto uploaden';
    iframe.style.cssText = 'width:100%;height:780px;border:0;border-radius:8px';
    frameBox.append(iframe);
  };
  host.append(btn, frameBox);
  return host;
}

function getPageData(key) {
  const all = appData.pages || {};
  if (all[key]) return all[key];
  const fallbackMap = {
    nieuws: 'news',
    activiteiten: 'events',
    jaarprogramma: 'program',
    fotos: 'gallery',
    maandfoto: 'month',
    estafette: 'relay',
    ledenfotos: 'photomembers',
    workshopfoto: 'workshops'
  };
  if (fallbackMap[key] && all[fallbackMap[key]]) return all[fallbackMap[key]];
  if (key.startsWith('member:')) {
    const slug = key.slice(7).toLowerCase().replace(/[^a-z0-9]+/g, '-');
    if (all['member_' + slug]) return all['member_' + slug];
  }
  return {};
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
    const next = getNextEvent();
    if (next) {
      const card = el('section', 'panel highlight-card');
      card.append(el('h3', '', '📅 Eerstvolgende bijeenkomst'));
      card.append(el('p', '', `${next.label} om ${next.time} uur · ${next.type}`));
      card.append(el('p', '', next.activity));
      const calBtn = el('button', 'btn-small', 'Zet in agenda (.ics)');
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

  // LEDEN
  if (key === 'leden') {
    $('#title').textContent = '🔐 Inloggen voor clubleden';
    const box = el('section', 'panel');
    box.append(el('h3', '', 'Welkom bij Fotoclub De Sprengen'));
    box.append(el('p', '', 'Voer hieronder het gezamenlijke clubwachtwoord in.'));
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

  // FOTO'S OVERZICHT + UPLOAD KNOP
  if (key === 'fotos') {
    content.append(renderUploadPanel());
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

  // JAARPROGRAMMA MET ICS KNOPPEN
  if (key === 'jaarprogramma') {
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
        const calBtn = el('button', 'btn-small', '+ Agenda');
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
    const maps = el('a', 'photo-button', '📍 Open in Google Maps');
    maps.href = 'https://www.google.com/maps/search/?api=1&query=Dorpshuis+De+Heerd+Griftstraat+8+Heerde';
    maps.target = '_blank';
    maps.rel = 'noopener noreferrer';
    actions.append(mail, maps);
    box.append(actions);
    content.append(box);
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
