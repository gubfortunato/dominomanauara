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

import hashlib, unicodedata, re
def nn(s): return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', str(s or '').lower()))
def hh(s): return hashlib.sha256(('dmz-ct|' + s).encode()).hexdigest()[:12]
D = lambda c: f"datetime(({c}-14400000)/1000,'unixepoch')"
msg = q(f"SELECT id, aparelho, nome, tipo, {D('criado_em')} AS em FROM mensagens WHERE criado_em > {A - 5*3600000} ORDER BY id DESC LIMIT 6")
add('msgs', [dict(id=m.get('id'), tipo=m.get('tipo'), em=m.get('em'), ap=hh(m.get('aparelho') or ''), n=len(m.get('nome') or '')) if 'erro' not in m else m for m in msg])
alvo = [m for m in msg if m.get('aparelho') and m.get('nome')][:1]
if alvo:
    a0 = alvo[0]['aparelho']; nome = nn(alvo[0]['nome'])
    nomes = q("SELECT aparelho, nome, em FROM jogadores_nome"); aps = {r['aparelho'] for r in nomes if r.get('nome') and (nn(r['nome']) == nome or (len(nome) > 6 and nn(r['nome'])[:7] == nome[:7]))} | {a0}
    pes = q(f"SELECT DISTINCT g.pessoa, g.cliente FROM pagadores g JOIN pedidos d ON d.id = g.pedido WHERE d.aparelho = '{a0}'")
    ps = [p['pessoa'] for p in pes if p.get('pessoa')]
    for p in ps: aps |= {r['aparelho'] for r in q(f"SELECT DISTINCT d.aparelho FROM pagadores g JOIN pedidos d ON d.id = g.pedido WHERE g.pessoa = '{p}'") if r.get('aparelho')}
    add('resumo', [dict(aparelhos=len(aps), pessoas=len(ps))])
    for a in aps:
        o = dict(ap=hh(a), este=a == a0)
        for k, sql in dict(nome="SELECT nome FROM jogadores_nome WHERE aparelho='@'", jog=f"SELECT {D('primeiro')} AS primeiro, {D('ultimo')} AS ultimo, partidas FROM jogadores WHERE aparelho='@'", plano=f"SELECT {D('ate')} AS ate, {D('desde')} AS desde FROM planos WHERE aparelho='@'",
            ped=f"SELECT produto, valor, status, {D('COALESCE(pago_em,criado_em)')} AS em FROM pedidos WHERE aparelho='@' ORDER BY criado_em DESC LIMIT 8", natal=f"SELECT via, {D('ate')} AS ate FROM natal_presente WHERE aparelho='@'", prog=f"SELECT {D('atualizado')} AS em, LENGTH(dados) AS tam FROM progresso WHERE aparelho='@'").items(): o[k] = q(sql.replace('@', a.replace("'", '')))
        add('conta', [o])
    add('pagos_22', q(f"SELECT d.produto, d.valor, COUNT(*) AS n FROM pedidos d WHERE d.status='pago' AND {D('d.pago_em')} LIKE '2026-12-22%' GROUP BY d.produto, d.valor"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
