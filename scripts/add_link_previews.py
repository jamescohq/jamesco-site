"""Add link-preview tags, icons and per-page descriptions. Idempotent: skips pages already done.
Run from public/. Skips contact.html (owned by the contact-options work)."""
import re, glob, os, html
SITE = 'https://jamescolife.com'
for f in sorted(glob.glob('**/*.html', recursive=True)):
    path = f.replace(os.sep, '/')
    if path == 'contact.html':
        continue
    s = open(f, encoding='utf-8').read()
    if 'og:title' in s or 'name="robots"' in s:
        continue
    desc_tag = re.search(r'<meta name="description" content="[^"]*">', s).group(0)
    icons = ('<link rel="icon" href="/favicon.ico" sizes="32x32">'
             '<link rel="icon" href="/assets/icon-48.png" type="image/png" sizes="48x48">'
             '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">')
    if path == 'experiences/view.html':
        # Needs the content API, which Namecheap doesn't have: keep it out of search results.
        s = s.replace(desc_tag, desc_tag + '<meta name="robots" content="noindex">' + icons, 1)
        open(f, 'w', encoding='utf-8', newline='').write(s); continue
    title = re.search(r'<title>(.*?)</title>', s).group(1)
    name = html.unescape(title.split(' | ')[0])
    tagline = html.unescape(re.search(r'</h1><p>(.*?)</p>', s).group(1)).rstrip('.')
    if path.startswith('experiences/') and path != 'experiences/index.html':
        desc = f'{tagline}. An experience idea from James & Co in Tobago. Details and price to be confirmed.'
        img = re.search(r"url\('/assets/(exp-[a-z-]+)\.webp'\)", s).group(1)
        image, card = f'/assets/og/{img}.jpg', 'summary'
        og_title = f'{name} | James & Co, Tobago'
    else:
        desc = f'{tagline}. James & Co, Tobago.'
        image = '/assets/og/experiences.jpg' if path == 'experiences/index.html' else '/assets/og/home.jpg'
        card = 'summary_large_image'
        og_title = 'James & Co | Stays & experiences in Tobago' if path == 'index.html' else f'{name} | James & Co, Tobago'
    url = SITE + ('/' if path == 'index.html' else '/' + path)
    e = lambda t: html.escape(t, quote=True)
    tags = (f'<meta name="description" content="{e(desc)}">'
            f'<link rel="canonical" href="{url}">' + icons +
            '<meta property="og:type" content="website"><meta property="og:site_name" content="James &amp; Co">'
            f'<meta property="og:title" content="{e(og_title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{image}">'
            f'<meta property="og:image:alt" content="Illustrative image, {e(name)}">'
            f'<meta name="twitter:card" content="{card}">')
    s = s.replace(desc_tag, tags, 1)
    open(f, 'w', encoding='utf-8', newline='').write(s)
    print('updated', path)
