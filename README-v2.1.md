# Fotoclub De Sprengen – Sync v2.1

## Wat is er aangepast in v2.1
- **Eerste 3 menu's (`home`, `nieuws`, `activiteiten`):** Extra cross-menu ontdubbeling via `shared_menu_keys` zodat foto's en logo's die al op een eerder menu uit deze eerste drie staan niet nogmaals worden toegevoegd.
- **Logo-, icoon- en bannerfiltering:** Uitgebreide `SKIP_IMG_TOKENS` én `_has_logo_hint()` (controle op `alt`, `class`, `id`, `aria-label` en kleine afmetingen).
- **Sterkere `canonical_image_key`:** Verwijdert ook formaat-/formaat-suffixen zoals `-sm`/`-thumb`/`-large` en dubbele slashes.
- **Links & subpagina's:** `links` worden nu gevuld (in plaats van leeg `[]`), subpagina-beelden worden meegenomen in `images` en fouten bij subpagina's worden gelogd.
- **Workflow (`fotoclub-sync.yml`):** Bijgewerkt naar v2.1 met `git pull --rebase --autostash` vóór `git push`.

## Gebruik
1. Plaats `sync_all.py` in de root van je repository.
2. Vervang `.github/workflows/fotoclub-sync.yml` (en verwijder de lege `main.yml`).
