"""Build the legal pages from the approved texts in legal/*.md.
Outputs:
  legal/<page>.html        standalone page (GitHub Pages, works right away)
  live/<page>.html         fragment for a Tilda T123 block (loaded live from GitHub, same as the landings)
  tilda/loader_<page>.html the short loader to paste once into a blank Tilda page
Run: python3 src/build_legal.py   (needs pandoc)"""
import os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://herman-aleron.github.io/aleron-academy/'
# Public addresses of the legal pages. Now: GitHub Pages copies (work immediately).
# Privacy: final Tilda page is live. Terms: still the GitHub Pages copy; when aleron.co.uk/academy-terms-and-conditions exists (t177), put it here, rebuild, push.
TERMS_URL   = BASE + 'legal/terms.html'
PRIVACY_URL = 'https://aleron.co.uk/academy-privacy-policy'
PAGES = {
    'terms':   dict(title='Terms, Cancellation Policy and Complaints | Aleron Academy', h='Terms and Conditions',
                    desc='Terms and Conditions, Cancellation and Refund Policy and Complaints Policy for Aleron Academy courses.'),
    'privacy': dict(title='Privacy Policy | Aleron Academy', h='Privacy Policy',
                    desc='How Aleron Academy uses your personal information.'),
}
CSS = '''<style>
#aleron-legal{--ink:#151515;--muted:#5e5c55;--line:#d9d6cf;--yellow:#ffcb08;color:var(--ink);font:17px/1.6 Arial,sans-serif;max-width:820px;margin:0 auto;padding:48px 24px 72px;box-sizing:border-box}
#aleron-legal *{box-sizing:border-box}
#aleron-legal h1{font-size:clamp(1.9rem,4vw,2.7rem);line-height:1.1;letter-spacing:-.03em;margin:56px 0 18px;padding-top:18px;border-top:6px solid var(--yellow)}
#aleron-legal h1:first-child{margin-top:0}
#aleron-legal h2{font-size:1.3rem;line-height:1.25;margin:34px 0 10px;letter-spacing:-.01em}
#aleron-legal p{margin:0 0 14px}
#aleron-legal ul,#aleron-legal ol{margin:0 0 16px;padding-left:24px}#aleron-legal li{margin:0 0 6px}
#aleron-legal a{color:var(--ink);text-decoration:underline;text-underline-offset:3px}
#aleron-legal blockquote{margin:18px 0;padding:14px 18px;background:#f3f1ec;border-left:5px solid var(--yellow)}#aleron-legal blockquote p{margin:0}
#aleron-legal .tw{overflow-x:auto;margin:18px 0}
#aleron-legal table{border-collapse:collapse;width:100%;min-width:560px;font-size:.95rem}
#aleron-legal th{background:var(--ink);color:#fff;text-align:left;padding:10px 12px;vertical-align:top}
#aleron-legal td{padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
#aleron-legal .toc{margin:0 0 30px;padding:14px 18px;background:#f3f1ec;font-size:.95rem}#aleron-legal .toc a{margin-right:18px;display:inline-block}
@media(max-width:600px){#aleron-legal{font-size:16px;padding:32px 18px 56px}}
</style>'''

def fragment(name):
    md = open(os.path.join(ROOT, 'legal', f'{name}.md'), encoding='utf-8').read()
    md = md.replace('https://aleron.co.uk/academy-privacy-policy', PRIVACY_URL)
    html = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html', '--wrap=none'], input=md, capture_output=True, text=True, check=True).stdout
    # anchors on the three main parts of the Terms page
    for key, text in (('terms', 'Terms and Conditions'), ('cancellation', 'Cancellation and Refund Policy'), ('complaints', 'Complaints Policy')):
        html = html.replace(f'<h1 id="{re.sub(r"[^a-z]+", "-", text.lower()).strip("-")}">', f'<h1 id="{key}">')
        html = html.replace(f'<h1>{text}</h1>', f'<h1 id="{key}">{text}</h1>')
    html = re.sub(r'<table>', '<div class="tw"><table>', html)
    html = html.replace('</table>', '</table></div>')
    # drop pandoc's alignment styles that fight the page CSS
    html = re.sub(r' style="text-align: (left|right|center);"', '', html)
    toc = ''
    if name == 'terms':
        toc = '<p class="toc"><a href="#terms">Terms and Conditions</a><a href="#cancellation">Cancellation and Refund Policy</a><a href="#complaints">Complaints Policy</a></p>'
    return f'{CSS}\n<div id="aleron-legal">\n{toc}\n{html}</div>\n'

PAGE = '''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<style>
html{{scroll-behavior:smooth}}body{{margin:0;background:#fff;font-family:Arial,sans-serif}}
.bar{{background:#151515;border-bottom:1px solid #454545}}.bar div{{max-width:1190px;margin:0 auto;padding:0 24px;min-height:76px;display:flex;align-items:center;gap:26px}}
.bar img{{width:160px;display:block}}.bar a.back{{margin-left:auto;color:#dcd9d0;font-size:.92rem;text-decoration:none}}.bar a.back:hover{{color:#fff}}
footer{{background:#151515;color:#d4d1c8;font-size:.86rem;padding:26px 24px;text-align:center}}footer a{{color:#d4d1c8}}
</style>
</head>
<body>
<header class="bar"><div><a href="https://aleron.co.uk/academy-courses-landing"><img src="../tilda/courses/images/logo.webp" alt="Aleron Academy"></a><a class="back" href="https://aleron.co.uk/academy-courses-landing">Back to courses</a></div></header>
{body}
<footer>© 2026 Aleron Fire Protection Limited · <a href="mailto:academy@aleron.co.uk">academy@aleron.co.uk</a></footer>
</body>
</html>
'''

loader_src = open(os.path.join(ROOT, 'tilda', 'loader_courses.html'), encoding='utf-8').read()
for name, meta in PAGES.items():
    frag = fragment(name)
    open(os.path.join(ROOT, 'live', f'{name}.html'), 'w', encoding='utf-8').write(frag)
    open(os.path.join(ROOT, 'legal', f'{name}.html'), 'w', encoding='utf-8').write(PAGE.format(title=meta['title'], desc=meta['desc'], body=frag))
    loader = loader_src.replace('live/courses.html', f'live/{name}.html').replace('courses landing', f'{name} page').replace('fire-proof.co.uk/courses', 'the website')
    loader = loader.replace('<!-- Aleron Academy - ', f'<!-- Aleron Academy - ', 1)
    open(os.path.join(ROOT, 'tilda', f'loader_{name}.html'), 'w', encoding='utf-8').write(loader)
    print(name, 'ok', len(frag))
