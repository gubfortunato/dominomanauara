# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
def olha(rot, ap):
    t0 = time.time(); c, t = pega('https://api.gubfort.workers.dev/turma?aparelho=' + ap)
    try:
        j = json.loads(t); d = j.get('desafio') or {}; tu = j.get('turma') or None
        add(rot, [{'http': c, 's': round(time.time() - t0, 1), 'ano': d.get('ano'), 'depois': d.get('depois'), 'campeas0': (d.get('campeas') or [None])[0], 'final': bool(d.get('final')), 'rank': len(d.get('ranking') or []), 'turma': tu and tu.get('nome'), 'pos': tu and tu.get('pos'), 'campeaAte': j.get('campeaAte'), 'chaves': list(j.keys())}])
    except Exception as e: add(rot, [{'http': c, 'texto': t[:200], 'e': repr(e)[:120]}])
for k, r in enumerate(q("SELECT aparelho, datetime((em - 14400000) / 1000, 'unixepoch') AS em, (SELECT versao FROM mensagens m WHERE 1 = 0) AS v, (SELECT nome FROM jogadores_nome n WHERE n.aparelho = d.aparelho) AS nome, (SELECT datetime((visto_em - 14400000) / 1000, 'unixepoch') FROM presenca p WHERE p.aparelho = d.aparelho) AS visto, (SELECT tela FROM presenca p WHERE p.aparelho = d.aparelho) AS tela, (SELECT ate > 0 FROM planos p WHERE p.aparelho = d.aparelho) AS plano FROM dono_aparelhos d ORDER BY em DESC LIMIT 4")):
    if 'aparelho' in r: add('dono %d: %s %s %s' % (k, r.get('nome'), r.get('visto'), r.get('tela')), [{'em': r['em'], 'plano': r.get('plano')}]); olha('  resposta', r['aparelho'])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
