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

# 29/12 (pedido do dono): mensagens do Fale com a gente, a sugestao da IA e a resposta mandada. Só SELECT, sem contato; sai criptografado
H="strftime('%d/%m %H:%M', (m.criado_em - 14400000)/1000, 'unixepoch')"
for k in range(6):
    z('msgs '+str(k), f"SELECT m.id, {H} em, m.tipo, m.versao, m.status, substr(m.texto,1,900) texto, (SELECT texto FROM suporte_sugestao g WHERE g.msg = m.id) sug, (SELECT modelo FROM suporte_sugestao g WHERE g.msg = m.id) modelo, (SELECT group_concat(texto, ' ||| ') FROM suporte s WHERE s.msg = m.id AND s.de = 'd') resp, (SELECT CASE WHEN p.ate > m.criado_em THEN 'socio' ELSE 'acabou' END FROM suporte s JOIN planos p ON p.aparelho = s.aparelho WHERE s.msg = m.id AND s.de = 'j' LIMIT 1) plano FROM mensagens m WHERE m.tipo <> 'patrocinio' ORDER BY m.id DESC LIMIT 12 OFFSET {k*12}")
z('contas', "SELECT COUNT(*) n, SUM(status='novo') novo, (SELECT COUNT(*) FROM suporte_sugestao) sug, (SELECT COUNT(*) FROM suporte WHERE de='d') resp FROM mensagens WHERE tipo <> 'patrocinio'")
z('tempo', "SELECT modelo, COUNT(*) n FROM suporte_sugestao GROUP BY modelo")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
# rodada 1798562867
