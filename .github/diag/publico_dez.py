# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request, urllib.error
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def z(t,sql): add(t, q(sql)); time.sleep(4)
# 23/12 21h30: mesas com amigos funcionando? So contas (GET publico e SELECT), sem nome nem numero de mesa
z('agora', "SELECT datetime('now','-4 hours') AS manaus")
st, tx = pega('https://api.gubfort.workers.dev/vivo/mesas')
try:
    j = json.loads(tx); ms = j.get('mesas') or j if isinstance(j, dict) else j
    ms = ms if isinstance(ms, list) else []
    r = {}
    for m in ms:
        k = 'rapida' if m.get('publica') else 'amigos'; h = sum(1 for c in (m.get('cad') or []) if c and not c.get('bot')); d = r.setdefault(k, {'mesas': 0, 'gente': 0, 'com_1': 0, 'com_2': 0, 'com_3_ou_4': 0, 'com_dupla': 0})
        d['mesas'] += 1; d['gente'] += h; d['com_1' if h <= 1 else 'com_2' if h == 2 else 'com_3_ou_4'] += 1
        g = [bool(c and not c.get('bot')) for c in (m.get('cad') or [])]
        if len(g) == 4 and ((g[0] and g[2]) or (g[1] and g[3])): d['com_dupla'] += 1
    add('mesas jogando agora', [{'tipo': k, **v} for k, v in r.items()] + [{'status': st, 'chaves': list(j.keys())[:8] if isinstance(j, dict) else 'lista'}])
except Exception as e: add('mesas jogando agora', [{'erro': repr(e)[:200], 'st': st}])
z('presenca 2', "SELECT tela, modo, COUNT(*) AS n FROM presenca WHERE visto_em > (CAST(strftime('%s','now') AS INTEGER)*1000 - 120000) AND tela='game' GROUP BY modo")
z('ranking por semana', "SELECT periodo, COUNT(*) AS aparelhos, SUM(jogadas) AS jogadas, SUM(atualizado>=1798084800000) AS hoje FROM ranking WHERE periodo LIKE 'S2026-12-%' OR periodo='M2026-12' GROUP BY periodo ORDER BY periodo")
z('soma por semana', "SELECT CASE WHEN dia>='2026-12-21' THEN 'S21' WHEN dia>='2026-12-14' THEN 'S14' WHEN dia>='2026-12-07' THEN 'S07' ELSE 'antes' END AS s, SUM(n) AS soma FROM partidas_dia WHERE dia>='2026-12-07' GROUP BY s")
z('presenteados hoje', "SELECT COUNT(*) AS aparelhos, SUM(n) AS partidas FROM partidas_dia WHERE dia='2026-12-24' AND aparelho IN (SELECT aparelho FROM natal_presente WHERE via<>'passe')")
z('presenteados seg a qua', "SELECT dia, COUNT(*) AS aparelhos, SUM(n) AS partidas FROM partidas_dia WHERE dia>='2026-12-17' AND aparelho IN (SELECT aparelho FROM natal_presente WHERE via<>'passe') GROUP BY dia ORDER BY dia DESC")
z('presenteados online semana', "SELECT COUNT(*) AS aparelhos, SUM(jogadas) AS jogadas, SUM(atualizado>=1798084800000) AS online_hoje FROM ranking WHERE periodo='S2026-12-21' AND aparelho IN (SELECT aparelho FROM natal_presente WHERE via<>'passe')")
z('presenteados limites seg a qua', "SELECT dia, SUM(publicas) AS rapida, SUM(partidas) AS amigos FROM limites WHERE dia>='2026-12-21' AND aparelho IN (SELECT aparelho FROM natal_presente WHERE via<>'passe') GROUP BY dia")
z('presenteados intervalo', "SELECT dia, SUM(n) AS n FROM intervalo_uso WHERE dia>='2026-12-21' AND aparelho IN (SELECT aparelho FROM natal_presente WHERE via<>'passe') GROUP BY dia")
z('presenteados offline', "SELECT dia, SUM(n) AS n, SUM(n>0) AS ap FROM offline_uso WHERE dia>='2026-12-17' AND aparelho IN (SELECT aparelho FROM natal_presente WHERE via<>'passe') GROUP BY dia")
z('socios por dia', "SELECT dia, COUNT(*) AS aparelhos, SUM(n) AS partidas FROM partidas_dia WHERE dia>='2026-12-17' AND aparelho IN (SELECT aparelho FROM planos WHERE ate > 1798140000000) AND aparelho NOT IN (SELECT aparelho FROM natal_presente WHERE via<>'passe') GROUP BY dia ORDER BY dia DESC")
z('socios online semana', "SELECT COUNT(*) AS aparelhos, SUM(jogadas) AS jogadas, SUM(atualizado>=1798084800000) AS online_hoje FROM ranking WHERE periodo='S2026-12-21' AND aparelho IN (SELECT aparelho FROM planos WHERE ate > 1798140000000) AND aparelho NOT IN (SELECT aparelho FROM natal_presente WHERE via<>'passe')")
z('novos por dia b', "SELECT date((primeiro-14400000)/1000,'unixepoch') AS dia, COUNT(*) AS novos, SUM(partidas>0) AS fim, SUM(aparelho IN (SELECT aparelho FROM ranking WHERE periodo='M2026-12')) AS online_fim FROM jogadores WHERE semente=0 AND primeiro >= 1798084800000-10*86400000 GROUP BY dia ORDER BY dia DESC")
z('muito hoje', "SELECT SUM(n>=20) AS mais20, SUM(CASE WHEN n>=20 THEN n END) AS partidas20, SUM(n>=10) AS mais10, SUM(CASE WHEN n>=10 THEN n END) AS partidas10 FROM partidas_dia WHERE dia='2026-12-24'")
z('muito hoje sem online hoje', "SELECT COUNT(*) AS ap, SUM(n) AS partidas FROM partidas_dia WHERE dia='2026-12-24' AND aparelho NOT IN (SELECT aparelho FROM ranking WHERE periodo='S2026-12-21' AND atualizado>=1798084800000)")
z('sem online ontem', "SELECT COUNT(*) AS ap, SUM(n) AS partidas FROM partidas_dia WHERE dia='2026-12-23' AND aparelho NOT IN (SELECT aparelho FROM ranking WHERE periodo='S2026-12-21')")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
