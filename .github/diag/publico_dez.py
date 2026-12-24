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
z('presente por via', "SELECT via, COUNT(*) AS n, MIN(datetime((em-14400000)/1000,'unixepoch')) AS primeiro, MAX(datetime((em-14400000)/1000,'unixepoch')) AS ultimo FROM natal_presente GROUP BY via")
z('presente por hora', "SELECT strftime('%H',(em-14400000)/1000,'unixepoch') AS h, COUNT(*) AS n FROM natal_presente GROUP BY h ORDER BY h")
z('convites', "SELECT tipo, COUNT(*) AS n FROM natal_convite GROUP BY tipo")
z('convites usados', "SELECT COUNT(*) AS entradas, COUNT(DISTINCT padrinho) AS padrinhos, SUM(padrinho IS NULL) AS sem_padrinho FROM natal_presente WHERE via='convite'")
z('erros possiveis', "SELECT SUM(EXISTS(SELECT 1 FROM jogadores_nome j WHERE j.aparelho=n.aparelho AND j.menor=1)) AS menor, SUM(EXISTS(SELECT 1 FROM bloqueios j WHERE j.aparelho=n.aparelho)) AS bloqueado, SUM(n.via<>'passe' AND n.ate_antes > n.em) AS tinha_plano_valendo, SUM(EXISTS(SELECT 1 FROM cortesias j WHERE j.aparelho=n.aparelho)) AS cortesia, SUM(n.aparelho LIKE 'teste-%') AS teste, SUM(NOT EXISTS(SELECT 1 FROM planos p WHERE p.aparelho=n.aparelho)) AS sem_linha_no_plano FROM natal_presente n")
z('ate certo', "SELECT SUM(via<>'passe' AND ate=1798775999999) AS certo, SUM(via<>'passe' AND ate<>1798775999999) AS errado, SUM(via='passe' AND ate=ate_antes+604800000) AS passe_certo, SUM(via='passe' AND ate<>ate_antes+604800000) AS passe_errado, SUM(em<1798084800000) AS antes_da_hora FROM natal_presente")
z('plano igual ao presente', "SELECT SUM(p.ate=n.ate) AS igual, SUM(p.ate>n.ate) AS maior, SUM(p.ate<n.ate) AS menor FROM natal_presente n JOIN planos p ON p.aparelho=n.aparelho")
z('abriram hoje', "SELECT COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM natal_presente g WHERE g.aparelho=a.aparelho)) AS ganharam, SUM(EXISTS(SELECT 1 FROM planos p WHERE p.aparelho=a.aparelho AND p.ate>(CAST(strftime('%s','now') AS INTEGER)*1000)) AND NOT EXISTS(SELECT 1 FROM natal_presente g WHERE g.aparelho=a.aparelho)) AS com_plano FROM (SELECT DISTINCT aparelho FROM acessos_hora WHERE dia='2026-12-24' AND aparelho NOT LIKE 'teste-%') a")
z('sem plano e nao ganharam, por que', "SELECT SUM(m.menor=1) AS menor, SUM(COALESCE(m.menor,0)=0 AND bl.aparelho IS NOT NULL) AS bloqueado, SUM(COALESCE(m.menor,0)=0 AND bl.aparelho IS NULL AND (j.primeiro IS NULL OR j.primeiro>=1798084800000)) AS novo_sem_convite, SUM(COALESCE(m.menor,0)=0 AND bl.aparelho IS NULL AND j.primeiro<1798084800000 AND m.aparelho IS NULL) AS antigo_sem_cadastro, SUM(COALESCE(m.menor,0)=0 AND bl.aparelho IS NULL AND j.primeiro<1798084800000 AND m.aparelho IS NOT NULL) AS antigo_com_cadastro, COUNT(*) AS total FROM (SELECT DISTINCT aparelho FROM acessos_hora WHERE dia='2026-12-24' AND aparelho NOT LIKE 'teste-%') a LEFT JOIN jogadores j ON j.aparelho=a.aparelho LEFT JOIN jogadores_nome m ON m.aparelho=a.aparelho LEFT JOIN bloqueios bl ON bl.aparelho=a.aparelho WHERE NOT EXISTS(SELECT 1 FROM natal_presente g WHERE g.aparelho=a.aparelho) AND NOT EXISTS(SELECT 1 FROM planos p WHERE p.aparelho=a.aparelho AND p.ate>(CAST(strftime('%s','now') AS INTEGER)*1000))")
z('pausado', "SELECT COUNT(*) AS n FROM marcos WHERE chave='natal26-pausa'")
z('compras hoje', "SELECT produto, COUNT(*) AS n, SUM(pago_em IS NOT NULL) AS pagos, SUM(EXISTS(SELECT 1 FROM natal_presente g WHERE g.aparelho=d.aparelho AND g.em<d.pago_em)) AS depois_do_presente FROM pedidos d WHERE status='pago' AND pago_em>=1798084800000 GROUP BY produto")
z('compras ontem ate a mesma hora', "SELECT COUNT(*) AS n FROM pedidos d WHERE status='pago' AND pago_em>=1798084800000-86400000 AND pago_em<(CAST(strftime('%s','now') AS INTEGER)*1000)-86400000")
z('donos', "SELECT COUNT(*) AS cortesias, SUM(EXISTS(SELECT 1 FROM natal_convite c WHERE c.aparelho=k.aparelho AND c.tipo='socio')) AS com_convite_de_embaixador, SUM(EXISTS(SELECT 1 FROM natal_presente c WHERE c.aparelho=k.aparelho)) AS ganhou_presente, SUM(EXISTS(SELECT 1 FROM dono_aparelhos c WHERE c.aparelho=k.aparelho)) AS e_do_dono, SUM(EXISTS(SELECT 1 FROM acessos_hora c WHERE c.aparelho=k.aparelho AND c.dia='2026-12-24')) AS abriu_hoje FROM cortesias k")
z('aparelhos do dono', "SELECT COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM cortesias c WHERE c.aparelho=k.aparelho)) AS cortesia, SUM(EXISTS(SELECT 1 FROM natal_convite c WHERE c.aparelho=k.aparelho AND c.tipo='socio')) AS embaixador, SUM(EXISTS(SELECT 1 FROM acessos_hora c WHERE c.aparelho=k.aparelho AND c.dia='2026-12-24')) AS abriu_hoje FROM dono_aparelhos k")
z('novos hoje', "SELECT COUNT(*) AS n FROM jogadores WHERE semente=0 AND primeiro>=1798084800000 AND aparelho NOT LIKE 'teste-%'")
z('estante na copia do progresso', "SELECT name, sql FROM sqlite_master WHERE type='table' AND name LIKE '%progresso%'")
z('partidas hoje', "SELECT dia, partidas FROM vivo_dia ORDER BY dia DESC LIMIT 2")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
