# Handoff: James & Co website, design and UX work (for Dylon)

Written 2026-12-08. This is where things stand and how to carry on. Read `JAMESCO_SITE.md` too: it covers
hosting, deploys and the security review.

## The site in one minute

- **Live:** https://jamescolife.com. Namecheap shared hosting, folder `/jamescolife.com`.
  The plan also hosts **btdparts.com** in `public_html`. Never touch that.
- **What it is:** plain HTML/CSS/JS in `public/`. Each page is one long line of HTML.
  - Shared styles: `public/assets/style.css`.
  - Behaviour: `public/assets/app.js`.
  - `content.js` only matters on the old ChatGPT Sites backend; on Namecheap its `/api/content` 404 is expected.
- **Everything outside `public/`** (`app/`, `worker/`, `db/`, …) is the old ChatGPT Sites / Cloudflare backend.
  It is **not deployed and must not be**: its admin login trusts a header anyone can fake (S1 in `JAMESCO_SITE.md`).
- **Owner and approver:** Kes (Kester James). Nothing goes live without Kes's approval.

## Branches and how changes go live

| Branch | What it is | Where it shows |
|---|---|---|
| `main` | The live site | **Every push deploys to jamescolife.com** (GitHub Actions → Namecheap over FTPS). Never push here directly. |
| `extended` | The next version of the site | Vercel (Production Branch = `extended`) |
| `ux/*` | One upgrade each, branched from `extended` | Vercel preview link per branch/PR |

The flow:
1. `git switch extended && git pull`, then `git switch -c ux/<short-name>`.
2. Make one upgrade. Check it (see "Checks before every PR").
3. Push, then open a pull request **into `extended`** (not `main`). Put before/after screenshots at 375px and
   desktop in the PR, plus the Vercel preview link.
4. Kes reviews and merges into `extended`.
5. When `extended` is ready to go live, open one PR `extended` → `main`.
   - Before merging it, change the `?v=` asset version on every page (for example `?v=ext-1`) so browsers fetch
     the new CSS/JS.
   - Run `scripts/add_link_previews.py` (from `public/`) for any page that's missing its preview tags.

## Already done, waiting for pull requests into `extended`

Each branch is pushed; open its PR from GitHub ("Compare & pull request", base = `extended`).

1. **`ux/logo-weight`**: the logo went from 1.27 MB to 46 KB (2170px → 480px wide). It was the heaviest file on
   every page.
2. **`ux/link-previews`**: shared links on WhatsApp, Instagram and Facebook now show a title, a description and an image.
   - Every page has its own description, taken from its existing wording.
   - New "&Co" favicon and Apple touch icon, cut from the logo. The old `favicon.svg` was a template icon and is unused.
   - `experiences/view.html` is marked `noindex`, because it only works with the backend.
   - `contact.html` was skipped on purpose (see "Don't touch" below).
3. **`ux/readable-text`**: small labels and button text are bigger, and links and filter buttons are 44px tall on
   phones. Same look. Screenshots of it are with Claude's session notes, so take fresh ones from the Vercel preview.

## Vercel setup status (Kes's account, `jamescohq`)

The project was imported on 2026-12-08, but **from `main` with the Next.js preset**, which is wrong: it builds the
backend instead of the static site. To finish it, in the Vercel project settings:

1. If that first deployment from `main` succeeded, delete it (Deployments → ⋯ → Delete).
2. Build and Deployment → Framework Preset: **Other**, with build and output settings left empty.
   `vercel.json` on `extended` sets them.
3. Git → Production Branch: **`extended`**.
4. Git → Ignored Build Step → Custom:
   `if [ "$VERCEL_GIT_COMMIT_REF" = "main" ]; then exit 0; else exit 1; fi` (Vercel never builds `main`).
5. Deploy `extended` once (Deployments → Create Deployment → `extended`).

**Free (Hobby) plan catch:** on a private repo, Vercel only deploys commits whose Git author is the Vercel account
owner (`jamescohq`). If your own commits show "Git author must have access", there are three options:
- Kes moves the project to Pro and adds you as a member.
- You commit as `James & Co <jamescohq@users.noreply.github.com>` on the shared machine.
- Deploys run from a GitHub Action using a Vercel token. Kes would create the token and store it as a secret.

## Next upgrades, in priority order

From the full audit (phone + desktop, every page). One branch each.

1. **Sticky "Ask about this" bar on experience pages (phones only).** The enquiry button is only at the very top and
   bottom of a 2,250px page. Show a slim bar ("Couples Escape · Ask about this ↗" → `/contact.html?interest=<slug>`)
   once the top button scrolls away. **Wait until the contact page work has landed** (see below).
2. **Experiences catalogue (`experiences/index.html` + `app.js`).**
   - Add `aria-pressed` to the filter buttons.
   - Add a polite live result count ("Showing 4 experiences").
   - Keep the chosen filter in the URL (`#couples`) so Back and sharing work.
   - On phones, make the filter chips one horizontally scrolling row and the cards more compact. Today it's a
     6,500px page.
   - On home, link the categories straight to the filtered list.
3. **Navigation wraps between 761 and ~1000px wide.** "Our property", "Guest guide" and "Get in touch ↗" break onto
   two lines. Tighten the spacing, or switch to the menu button below ~980px.
4. **Guest guide on phones.**
   - Add a small "Jump to" bar for the four sections.
   - Make the Television and Washing machine expanders bigger, with a chevron.
   - Prepare a "Copy Wi-Fi password" button, hidden until Kes supplies the details.
5. **Owners page.** It ends with "intake system pending" and no next step. Once the contact page lands, end it with
   the WhatsApp/email options. The wording is Kes's call.
6. **Custom 404 page** with the nav and a few useful links (`ErrorDocument 404 /404.html` in `public/.htaccess`).
   Also add `robots.txt` and `sitemap.xml`.
7. **Scroll-reveal:** a fast scroll on long pages briefly shows empty space. Use shorter fades, and reveal only cards and
   headings.
8. **Images:** preload the hero photo, and make `exp-group`, `exp-fellas` and `exp-adventure` smaller (100–220 KB each).

**Needs Kes, not code:**
- Real property photos and the Airbnb link.
- Wi-Fi and appliance instructions.
- The WhatsApp number and email for the contact page.
- Prices. Keep "to be confirmed" until Kes gives a rate card.

## Don't touch (yet)

- **`public/contact.html`, `public/assets/contact.js` and `public/enquiry.php`** belong to the Contact page work, which
  is waiting for the real WhatsApp number and email. As of today it is **not on GitHub yet**. It's uncommitted on
  branch `contact-options` in the local folder `James_Co_Website_Export/site`. It also edits every page (asset version) and `style.css`, so expect
  merge conflicts with `extended` when it lands:
  - In `style.css`, keep both added blocks.
  - In the pages, take theirs, then re-run `scripts/add_link_previews.py`.
- **`public/.htaccess`** headers and **`vercel.json`** headers must stay in step. Namecheap reads only the first, and
  Vercel only the second.
- Anything on Namecheap or in GitHub/Vercel settings. Ask Kes first. Never put passwords, FTP details or tokens in files.

## House rules for the design

- **Brand:**
  - Colours: teal `#063e40` / `#00373b`, gold `#e5b865`.
  - Fonts: Playfair Display (headings) and DM Sans (text).
  - The logo artwork has a solid `#00373b` background that matches the header. Don't put it on another colour.
- **Strict security policy (CSP):**
  - No inline `<script>`, and no `onclick=` attributes.
  - JavaScript only from our own files.
  - Fonts only from Google Fonts.
  - Inline `style=""` is allowed.
- **Honest copy:**
  - Experiences are concepts.
  - Prices, availability and partners are "to be confirmed".
  - Photos are labelled illustrative.
  - Don't invent prices, staff, reviews or availability.
- **Where code goes:** add new CSS/JS as a commented block at the **end** of `style.css` / `app.js`, with a date, like
  the existing ones. That keeps merges simple.

## Checks before every PR

- Preview locally: `python -m http.server 4173 --directory public`, then open http://localhost:4173.
  It ignores `.htaccess`, so the Vercel preview is the real test for headers.
- Check at **375px** (phone) and **1280px** (desktop), and also around **800px**.
- Nothing scrolls sideways at 375px. Tap targets are at least 44px tall on phones.
- Keyboard: Tab through the page. The focus ring is visible, the "Skip to content" link works, and the menu closes
  with Escape.
- Reduced motion: turn on "reduce motion" in the OS. Content must appear without animation.
- Browser console: no errors except the expected `/api/content` 404, and no CSP violations on the Vercel preview.
- Screenshots before/after at 375px and desktop go in the PR.
