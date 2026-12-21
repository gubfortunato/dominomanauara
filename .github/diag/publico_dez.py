# 21/12: conferência da auditoria. Só SELECT, só totais (nenhum nome, código ou aparelho sai). Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); D = 86400000
TESTE = "aparelho NOT LIKE 'teste-%'"
add('quinta por semana', q("SELECT semana, COUNT(*) AS jogadores, SUM(vitorias) AS vitorias, SUM(disputas) AS disputas, SUM(vitorias > 0) AS com_vitoria FROM quinta_placar GROUP BY semana ORDER BY semana"))
add('planos valendo por tipo', q(f"""SELECT CASE WHEN aparelho IN (SELECT aparelho FROM dono_aparelhos) THEN 'aparelho do administrador' WHEN aparelho IN (SELECT aparelho FROM cortesias) THEN 'cortesia'
  WHEN EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tirado IS NULL AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago')) THEN 'presente do administrador'
  WHEN NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') THEN 'sem pagamento neste aparelho' ELSE 'pagou' END AS tipo, COUNT(*) AS aparelhos, COUNT(DISTINCT codigo) AS pessoas
  FROM planos p WHERE p.ate > {A} AND p.{TESTE} GROUP BY tipo"""))
add('todos os planos valendo', q(f"SELECT COUNT(*) AS aparelhos, COUNT(DISTINCT codigo) AS pessoas, SUM(aparelho LIKE 'teste-%') AS testes FROM planos WHERE ate > {A}"))
add('assinaturas por status', q("SELECT status, COUNT(*) AS n, SUM(cancelada_em IS NOT NULL) AS com_cancelamento FROM assinaturas GROUP BY status"))
ULT = "(SELECT d.produto FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago' ORDER BY d.pago_em DESC LIMIT 1)"
add('acabaram nos ultimos 30 dias, por ultimo produto', q(f"SELECT {ULT} AS produto, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.cancelada_em IS NOT NULL)) AS cancelou FROM planos p WHERE p.ate <= {A} AND p.ate > {A - 30 * D} AND p.{TESTE} AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) GROUP BY produto ORDER BY n DESC"))
add('lembretes de vencimento (30 dias)', q(f"SELECT (SELECT COUNT(*) FROM lembretes_plano WHERE enviado_em > {A - 30 * D}) AS tres_dias_antes, (SELECT COUNT(*) FROM lembretes_plano_fim WHERE enviado_em > {A - 30 * D}) AS no_fim"))
add('socios valendo com e sem aviso no celular', q(f"SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS com_aviso, SUM(EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa')) AS renova_sozinho, SUM(NOT EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho) AND NOT EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa')) AS sem_aviso_e_sem_renovar FROM planos p WHERE p.ate > {A} AND p.{TESTE} AND p.aparelho NOT IN (SELECT aparelho FROM cortesias)"))
add('patrocinadores cadastrados', q("SELECT COUNT(*) AS n, SUM(ativo) AS ativos FROM patrocinadores"))
add('contagem de patrocinio', q("SELECT COUNT(DISTINCT patro) AS patros, COUNT(DISTINCT dia) AS dias, SUM(vistas) AS vistas, SUM(cliques) AS toques, MAX(dia) AS ultimo FROM patro_contagem"))
add('sino: promessa antiga', q("SELECT id, substr(chave, 1, 40) AS chave, date((em - 14400000) / 1000, 'unixepoch') AS dia, titulo FROM caixa WHERE texto LIKE '%10 partidas%' OR texto LIKE '%dobro de partidas%' ORDER BY em DESC LIMIT 8"))
add('sino: quantos e desde quando', q("SELECT COUNT(*) AS n, MIN(date((em - 14400000) / 1000, 'unixepoch')) AS desde FROM caixa"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
