"""Draws the two stats cards from public GitHub numbers, so no outside service is needed. usage: stats_cards.py <folder>"""
import json, sys, collections, subprocess
OUT = sys.argv[1]; USER = 'IShauryaI'
def api(*a):
    got = json.loads(subprocess.run(['gh', 'api', *a], check=True, stdout=subprocess.PIPE, text=True).stdout)
    if got.get('errors') or got.get('incomplete_results'): sys.exit('GitHub sent an incomplete answer, so the cards stay as they are.')
    return got
q = '{user(login:"%s"){repositories(ownerAffiliations:OWNER,first:100,isFork:false,privacy:PUBLIC){totalCount nodes{languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}' % USER
repos = api('graphql', '-f', 'query=' + q)['data']['user']['repositories']; size, color = collections.Counter(), {}
for r in repos['nodes']:
    for e in r['languages']['edges']: size[e['node']['name']] += e['size']; color[e['node']['name']] = e['node']['color'] or '#7F8A9C'
top = size.most_common(6); whole = sum(v for _, v in top)
commits = api(f'search/commits?q=author:{USER}+is:public&per_page=1')['total_count']; pulls = api(f'search/issues?q=author:{USER}+type:pr+is:public&per_page=1')['total_count']
if not (commits and pulls and repos['totalCount'] and len(top) == 6): sys.exit('A number is missing, so the cards stay as they are.')
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
CSS = f"text{{font-family:{SANS}}}.in{{animation:in .7s ease-out both}}@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}@media (prefers-reduced-motion:reduce){{.in{{animation:none}}}}"
def card(name, W, H, alt, body): open(f'{OUT}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 2}" height="{H * 2}" preserveAspectRatio="none" role="img" aria-label="{alt}"><style>{CSS}</style><rect x="-2" y="-2" width="{W + 4}" height="{H + 4}" fill="#0A0D14" shape-rendering="crispEdges"/>{body}</svg>\n')
head = lambda t, x: f'<text x="{x}" y="34" font-size="18" font-weight="600" fill="#D98A4E">{t}</text>'
stats = [(commits, 'Public commits'), (pulls, 'Pull requests'), (repos['totalCount'], 'Public repositories')]
for tag, W in (('', 846), ('-phone', 390)):
    phone = bool(tag); x = 18 if phone else 25; w = W / 3
    b = ''.join(f'<g class="in" style="animation-delay:{.15 + i * .12:.2f}s"><text x="{w * i + w / 2:.1f}" y="48" font-size="28" font-weight="700" fill="#E9E4DA" text-anchor="middle">{n:,}</text><text x="{w * i + w / 2:.1f}" y="{74}" font-size="{12.5 if phone else 14}" fill="#B9C2D0" text-anchor="middle">{t}</text></g>' for i, (n, t) in enumerate(stats))
    b += ''.join(f'<path d="M{w * i:.1f} 20V82" stroke="#1D2533"/>' for i in (1, 2))
    card('github-numbers' + tag, W, 104, 'My GitHub stats: ' + ', '.join(f'{n:,} {t.lower()}' for n, t in stats), b)
    bar = W - 2 * x; at = 0; b = head('Most Used Languages', x) + f'<clipPath id="r"><rect x="{x}" y="52" width="{bar}" height="8" rx="4"/></clipPath><g clip-path="url(#r)">'
    for n, v in top: b += f'<rect x="{x + at:.2f}" y="52" width="{bar * v / whole + .5:.2f}" height="8" fill="{color[n]}"/>'; at += bar * v / whole
    b += '</g>'; cols = 2 if phone else 6; step = bar / cols
    wide = [17 + 6.9 * len(n) + 43 for n, _ in top]; gap = (bar - sum(wide)) / max(1, len(top) - 1) # on one row, every name gets the same space after it
    for i, (n, v) in enumerate(top): X, Y = x + (i % cols * step if phone else sum(wide[:i]) + gap * i), 86 + i // cols * 25; b += f'<g class="in" style="animation-delay:{.15 + i * .09:.2f}s"><circle cx="{X + 5:.1f}" cy="{Y - 4.5:.1f}" r="5" fill="{color[n]}" stroke="#fff" stroke-opacity=".22" stroke-width=".8"/><text x="{X + 17:.1f}" y="{Y}" font-size="{14 if phone else 13}" fill="#B9C2D0">{n} <tspan fill="#E9E4DA" font-weight="600">{100 * v / whole:.1f}%</tspan></text></g>'
    card('github-languages' + tag, W, 160 if phone else 112, 'My most used languages: ' + ', '.join(f'{n} {100 * v / whole:.1f}%' for n, v in top), b)
print(stats, [(n, round(100 * v / whole, 2)) for n, v in top])
