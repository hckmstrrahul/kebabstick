"""Builds docs/index.html (the article) from article.tpl, the figures and the firmware source.
Run from anywhere: python3 tools/article/build.py"""
import html, json, pathlib
A = pathlib.Path(__file__).resolve().parent
ROOT = A.parent.parent
F = json.loads((A / 'figs.json').read_text())
F['log'] = json.dumps([[round(a - 1, 1), b, c] for a, b, c in F['log'][1:]])
F['flow'] = (A / 'flow.svg').read_text()
F['fil'] = (A / 'fil.html').read_text()
F['code'] = html.escape((ROOT / 'firmware/candlestick_stepper/candlestick_stepper.ino').read_text().strip(), quote=False)
t = (A / 'article.tpl').read_text()
for k, v in F.items():
    assert t.count('%' + k + '%') == 1, k
    t = t.replace('%' + k + '%', v)
(ROOT / 'docs/index.html').write_text(t)
print('wrote docs/index.html', len(t))
