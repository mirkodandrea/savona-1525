"""FONTI.md dal pannello «Fonti» della pagina: un solo testo, due posti. Uso: fonti_md.py scena.html FONTI.md"""
import re, sys, html
s = open(sys.argv[1], encoding='utf8').read(); s = s[s.index('<aside id="pannello"'):]; s = s[:s.index('</aside>')]; s = s[s.index('<div class="it">'):s.index('<div class="en"')]; s = re.sub(r'<button.*?</button>', '', s, flags=re.S)
s = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', lambda m: f'[{m[2]}]({m[1]})', s, flags=re.S)
for a, b in ((r'<h2[^>]*>', '\n# '), (r'<h3[^>]*>', '\n\n## '), (r'</h[23]>', '\n\n'), (r'\s*<li>', '\n- '), (r'</li>', ''), (r'</?ul>', '\n'), (r'<p[^>]*>', '\n'), (r'</p>', '\n'), (r'</?(b|strong)>', '**'), (r'</?(i|em)>', '*'), (r'<[^>]+>', '')): s = re.sub(a, b, s)
s = re.sub(r'\n{3,}', '\n\n', html.unescape(s)).strip(); s = '\n'.join(l.rstrip() for l in s.split('\n'))
open(sys.argv[2], 'w', encoding='utf8').write(s.replace('# ', '# Savona, 1525: fonti e grado di certezza\n\n## ', 1)+'\n')
