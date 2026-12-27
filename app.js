const APP_VERSION = 'v2.2';

document.title = `Fotoclub De Sprengen ${APP_VERSION}`;
const badgeEl = document.getElementById('app-version-badge');
if (badgeEl) {
  badgeEl.textContent = APP_VERSION;
}

const appRoot = document.getElementById('app-root');

function renderLedenView() {
  appRoot.innerHTML = `
    <h2>🔒 Inloggen voor clubleden</h2>
    <button type="button" class="btn btn-secondary" id="btn-top-terug">← Terug</button>

    <div class="deadline-banner">
      ⏱ Maandfoto deadline: nog 24 dagen tot de clubavond (19 januari 2027) · nog 21 dagen tot de deadline (zaterdag 16 januari 2027 om 23:59 uur).
    </div>

    <h3>Welkom bij Fotoclub De Sprengen</h3>
    <p>Voer hieronder het gezamenlijke clubwachtwoord in.</p>

    <div class="maandfoto-info-card">
      <strong>Maandfoto</strong>
      <p>Je foto wordt automatisch verkleind naar 1500 pixels aan de langszijde en verkleind tot maximaal 1MB.</p>
      <p><strong>Alle velden zijn verplicht *</strong></p>
    </div>

    <div class="maandfoto-actions">
      <button type="button" class="btn btn-primary" id="btn-maandfoto-insturen">
        📷 Maandfoto insturen
      </button>
    </div>

    <div class="leden-nav-actions">
      <button type="button" class="btn btn-primary" id="btn-terug">← Terug</button>
      <button type="button" class="btn btn-primary" id="btn-uitloggen">Uitloggen</button>
    </div>

    <h3 style="margin-top: 24px;">📁 Clubleden</h3>
    <div class="folder-list">
      <div class="folder-item">📁 Clubavond</div>
      <div class="folder-item">📁 Opdrachten maandfoto</div>
    </div>

    <p class="note">
      Let op: dit is een basis-shell voor v2.2. Koppel eventuele bestaande wachtwoord- en uploadlogica uit je vorige app.js aan deze knoppen.
    </p>
  `;

  document.getElementById('btn-maandfoto-insturen')?.addEventListener('click', () => {
    alert(`Maandfoto insturen (${APP_VERSION}) — koppel hier je upload-modal of -formulier.`);
  });
}

async function loadSiteContentMeta() {
  try {
    const res = await fetch('site-content.json', { cache: 'no-store' });
    if (!res.ok) return;
    const data = await res.json();
    if (data && data.updated) {
      const note = document.createElement('p');
      note.className = 'note';
      note.textContent = `Laatste synchronisatie site-content.json: ${data.updated}`;
      appRoot.appendChild(note);
    }
  } catch (_) {
    // Optioneel bij lokaal testen zonder JSON
  }
}

renderLedenView();
loadSiteContentMeta();
