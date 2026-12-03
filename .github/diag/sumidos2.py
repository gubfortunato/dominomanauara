# 03/12 (só leitura): complemento do sumidos.py: lembrete no celular pelo avisos_id, o plano valendo dos que sumiram e quanto
# tempo as tabelas de limite, offline e abandono guardam. Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== complemento (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
D = 86400000
G = f"""WITH g AS (SELECT j.aparelho AS ap, j.ultimo AS ult, j.partidas AS tot,
  CASE WHEN {AG} - j.ultimo >= 7 * {D} THEN 'sumiu' WHEN {AG} - j.ultimo < 3 * {D} THEN 'fica' END AS grupo
  FROM jogadores j WHERE j.jogou = 1 AND j.partidas >= 5 AND j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos))"""
def add(t, sql): L.append('== ' + t); L.append(json.dumps(q(sql), ensure_ascii=False))
add('lembrete no celular ligado (pelo avisos_id) e lembretes de volta recebidos',
    f"""{G} SELECT grupo, COUNT(*) AS n,
      SUM(EXISTS (SELECT 1 FROM avisos_id i JOIN avisos a ON a.endpoint = i.endpoint WHERE i.aparelho = g.ap)) AS com_lembrete,
      SUM(EXISTS (SELECT 1 FROM avisos_id i JOIN avisos a ON a.endpoint = i.endpoint JOIN avisos_volta v ON v.id = a.id WHERE i.aparelho = g.ap AND v.fase = 7)) AS recebeu_7,
      SUM(EXISTS (SELECT 1 FROM avisos_id i JOIN avisos a ON a.endpoint = i.endpoint JOIN avisos_volta v ON v.id = a.id WHERE i.aparelho = g.ap AND v.fase = 30)) AS recebeu_30
    FROM g WHERE grupo IS NOT NULL GROUP BY grupo""")
add('sumiu com plano valendo: presente do administrador / pago (pedido pago) / quantos dias faltam',
    f"""{G} SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM presentes_dono d WHERE d.aparelho = g.ap)) AS presente_dono,
      SUM(EXISTS (SELECT 1 FROM pedidos p WHERE p.aparelho = g.ap AND p.pago_em IS NOT NULL)) AS pagou,
      SUM(p.ate - {AG} > 300 * {D}) AS mais_de_300_dias, SUM(p.ate - {AG} BETWEEN 0 AND 30 * {D}) AS ate_30_dias
    FROM g JOIN planos p ON p.aparelho = g.ap WHERE grupo = 'sumiu' AND p.ate > {AG}""")
add('quanto as tabelas guardam (dia mais antigo)',
    "SELECT (SELECT MIN(dia) FROM limites) AS limites, (SELECT MIN(dia) FROM offline_uso) AS offline_uso, (SELECT MIN(dia) FROM abandonos) AS abandonos, (SELECT MIN(dia) FROM partidas_dia) AS partidas_dia, (SELECT MIN(periodo) FROM calcada WHERE periodo LIKE 'S%') AS calcada")
add('aparelhos com lembrete ligado no total / dos ativos (abriram em 2 dias)',
    f"SELECT COUNT(DISTINCT i.aparelho) AS com_lembrete, COUNT(DISTINCT CASE WHEN {AG} - j.ultimo < 3 * {D} THEN i.aparelho END) AS ativos_com_lembrete FROM avisos_id i JOIN avisos a ON a.endpoint = i.endpoint LEFT JOIN jogadores j ON j.aparelho = i.aparelho")
open(OUT, 'a').write('\n'.join(L) + '\n')
