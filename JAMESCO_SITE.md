# James & Co website — working notes

Source: ChatGPT Sites project `james-co-life`, version 9, commit `2ddd721`.
Export verified against `SHA256SUMS` (162/162 files match) on 2026-11-26.
An untouched copy of the export is kept beside this folder in `original_site_v9/`.

`README.md` is the original ChatGPT Sites starter readme and describes the Cloudflare build.

## How the site is built

- **Public pages** are plain HTML in `public/`: home, 13 experience pages plus a catalogue, Oasis Buccoo,
  guest guide, owners and contact. Shared files: `public/assets/style.css`, `app.js` and `content.js`.
- **Backend** (Cloudflare only): `app/api/content` (content database, D1), `app/api/upload` and
  `app/api/media` (image storage, R2), and `app/manage` (admin editor behind ChatGPT sign-in).
- `content.js` asks `/api/content` for edited text. If that endpoint is missing, as it is on Namecheap,
  the pages keep the text written into the HTML. The one console 404 for `/api/content` is expected.

## Hosting and updates

**Live at https://jamescolife.com since 2026-11-26.** Addon domain on the Stellar Plus plan
(server `premium325.web-hosting.com`), folder `/jamescolife.com`, FTP account `deploy@jamescolife.com`
locked to that folder. Nameservers: Namecheap Web Hosting DNS. SSL: Namecheap-issued, valid to 2027-06-12.
Launch check: all 39 public files byte-identical to the repo, all six security headers present,
HTTP → HTTPS 301, `/manage` → `/`, dotfiles/`manage.js`/folder listings 403, btdparts.com unaffected.
The old ChatGPT Sites copy (`james-co-life…chatgpt.site`) is still online.

| Where | What works | What doesn't |
|---|---|---|
| Namecheap shared hosting | Every public page, images, motion, security headers (`public/.htaccess`) | Admin editor, saving content, uploads (backend not deployed) |
| ChatGPT Sites (live, old) | Everything, including `/manage` | — |
| Cloudflare (later, optional) | Everything, once auth is replaced (see S1) | — |

**How updates go live:** every push to `main` on GitHub (`jamescohq/jamesco-site`) runs
`.github/workflows/deploy-namecheap.yml`, which uploads `public/` to Namecheap over FTPS. Only changed
files are sent. You can also run it by hand: GitHub → Actions → *Deploy to Namecheap* → *Run workflow*.

One-time setup, in GitHub → Settings → Secrets and variables → Actions:

| Name | Type | Value |
|---|---|---|
| `FTP_SERVER` | Secret | The hosting server's own hostname (e.g. `server123.web-hosting.com`, shown top-right in cPanel or under *Configure FTP Client*). Not `ftp.jamescolife.com`: FTPS checks the certificate, which matches the server's name. |
| `FTP_USERNAME` | Secret | A cPanel FTP account whose Directory is the James & Co folder only |
| `FTP_PASSWORD` | Secret | That FTP account's password |
| `FTP_SERVER_DIR` | Variable (optional) | Upload folder relative to the FTP account. Default `./` (the account's own folder). |

**Warning:** the Namecheap plan (Stellar Plus) is shared with **btdparts.com**, which lives in
`public_html`. The James & Co site must be an addon domain or subdomain with its **own folder**, and
the deploy FTP account must be locked to that folder. Never point it at `public_html`. The plan is
listed as expiring Dec 16, 2026 (auto-renew on). If it lapses, both sites go offline.

Until those secrets exist, the workflow skips the upload with a warning instead of failing.

Local static preview without Node: `python -m http.server 4173 --directory public`
(Python's server ignores `.htaccess`, so it doesn't show the security headers.)

## Working on the next version: `extended` branch + Vercel preview (from 2026-12-08)

- `main` = the live site. Every push to `main` deploys to https://jamescolife.com (Namecheap). Don't push to it directly.
- `extended` = the next version of the site. Design and UX upgrades collect here and are previewed on Vercel,
  not on Namecheap, so no new cPanel subdomain or FTP account is needed.
- Each upgrade is its own branch off `extended` (for example `ux/logo-weight`), opened as a pull request
  **into `extended`**. Vercel posts a preview link on every branch and pull request.
- When Kes is happy with `extended`, one pull request `extended` → `main` puts it live on Namecheap.
  Before that merge, bump the `?v=` asset version on every page so browsers fetch the new CSS/JS.
- `vercel.json` (repo root) serves `public/` as-is with the same security headers as `public/.htaccess`, plus
  `X-Robots-Tag: noindex` so the preview copy never competes with the live site in search. Namecheap never
  reads `vercel.json`; Vercel never reads `.htaccess`. Keep their headers in step.

One-time Vercel setup (done by Kes in the browser, no passwords in files):
1. vercel.com → sign in with the `jamescohq` GitHub account → Add New → Project → import `jamescohq/jamesco-site`.
   Framework preset: **Other**. Leave build settings empty; `vercel.json` sets them.
2. Project → Settings → Git → Production Branch: **`extended`**. (So the project's main vercel.app address shows the
   next version, not a copy of what's already live.)
3. Collaborator: GitHub → repo Settings → Collaborators → add Dylon with **Write**. Protect `main`
   (Settings → Branches: require a pull request with 1 approval) so only approved work reaches the live site.

Note: on Vercel's free Hobby plan, a private repo only deploys commits whose Git author is the Vercel account owner.
Commits authored as `jamescohq` deploy; commits Dylon makes under their own GitHub name may be blocked
("Git author must have access"). Options: Dylon commits on this machine as `jamescohq`, the project moves to Vercel Pro
with Dylon as a member, or deploys run from a GitHub Action with a Vercel token.

## Security review (2026-11-26)

| ID | Severity | Finding | Status |
|---|---|---|---|
| S1 | **High, once the site moves off ChatGPT Sites** | Admin checks (`/manage`, `POST /api/content`, `POST /api/upload`, `worker/index.ts`) trust the `oai-authenticated-user-email` request header. ChatGPT's hosting sets that header itself. On any other host, anyone can send it and become admin. | Not exposed on Namecheap: those routes aren't deployed there. **Replace with real auth (for example Cloudflare Access, Clerk or Auth.js) before deploying the backend anywhere else.** |
| S2 | Medium | No security headers on pages (no CSP, clickjacking or HSTS protection). | Fixed in `public/.htaccess` (same policy tested locally earlier: no CSP violations). Check the live headers after the first deploy. |
| S3 | Low | Uploads trust the browser's file type instead of checking the file's bytes. Mitigated: files are served back only as JPEG/PNG/WebP with `nosniff`. | Open. Add a magic-byte check when porting. |
| S4 | Low | No rate limit or storage cap on uploads (admin-only). | Open. |
| S5 | Low | One corrupt row in the content table makes `GET /api/content` fail for every page (503). | Open. Skip bad rows instead. |
| S6 | Info | ChatGPT Site settings: `remix_enabled: true`. Check whether others should be able to remix it. | Kes to decide. |
| — | OK | No secrets, keys or tokens in the code. `.env*` is git-ignored. Front-end scripts use `textContent` or escape values (no HTML injection found). Social and booking links are restricted to `https://` and known domains on both server and page. | — |

## UI/UX changes (2026-11-26)

Added to the end of `style.css` and `app.js`. The original design is unchanged.

- Sticky header that tightens with a shadow on scroll. It keeps the solid `#00373b` background that the logo artwork matches.
- Current page highlighted in the nav. Animated underline on hover.
- Hero: slow photo drift, staggered text entrance, pulsing location dot.
- Scroll-reveal for sections and cascading cards. Content stays visible if JavaScript fails.
- Hover states for buttons, cards, filters and guide shortcuts.
- Keyboard: visible focus ring and a "Skip to content" link (there was neither before).
- Mobile menu: ☰ becomes ✕, and the menu closes on link tap, Escape or tapping outside.
- Back-to-top button.
- All motion turns off for visitors who set "reduce motion".
- Removed the hero's "01 / 03" counter, which implied a slideshow that doesn't exist.
- Asset version bumped to `?v=alive-1` so browsers fetch the new files.

## Open product gaps (need a decision, not code)

1. **Contact page has no way to contact you.** It needs a form or a published email/WhatsApp. A form that
   sends enquiries needs a destination (email service, Notion, CRM) and a privacy note.
2. Property photos, Airbnb links, Wi-Fi and guest instructions are still empty in `lib/default-content.json`.
3. Experience prices are "To be confirmed" everywhere. Historical fees are not an approved rate card.
4. Owner intake and photo upload are marked "pending" on `owners.html`.
5. Domain: `jamescolife.com` is registered in the Namecheap account (active to Nov 3, 2027, privacy on).
   It's being added to the Stellar Plus plan as a second domain with its own folder.
6. Namecheap account has two-factor authentication **off**. Turn it on: the account controls the domain and hosting.
