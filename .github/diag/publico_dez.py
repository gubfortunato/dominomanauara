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

z('hoje', "SELECT k, SUM(CASE WHEN dia='2026-12-27' THEN n ELSE 0 END) hoje, SUM(CASE WHEN dia BETWEEN '2026-12-12' AND '2026-12-25' THEN n ELSE 0 END) antes FROM reacao_uso WHERE dia >= '2026-12-12' GROUP BY k")
z('horas', "SELECT hora, online, medidas FROM jogo_hora WHERE dia = '2026-12-27' ORDER BY hora")
z('msgs', "SELECT tipo, strftime('%d/%m %H:%M', (criado_em - 14400000) / 1000, 'unixepoch') h, versao, texto FROM mensagens WHERE criado_em >= 1798332000000 ORDER BY criado_em")

# rodada 1798385233.7341208
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
