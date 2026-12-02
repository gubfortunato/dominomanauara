# 02/12 (pedido do dono): um sócio (campeão da Copa) foi jogar em outro aparelho e "a foto desapareceu". Acha os aparelhos com o
# apelido do caso (só pelo resumo sha256) e mostra, para cada um, o que está preso nele: plano, foto, progresso, Turma, prêmios,
# ranking, presença. Só lê; não muda nada.
import json, subprocess, hashlib, unicodedata, re, time, sys
OUT = sys.argv[1]
ALVO = '7bf80a21b5580a4b6251b88b814a2a271dc9df6bafc0bd533ab39d70c4f7886d'
A = int(time.time() * 1000); H = 3600000
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-200:]}]
def chave(n):
    s = unicodedata.normalize('NFD', str(n or '')).lower()
    return re.sub('[^a-z]', '', ''.join(c for c in s if not unicodedata.combining(c)))
sh = lambda t: hashlib.sha256(t.encode()).hexdigest()
h = lambda ap: sh(str(ap))[:8]
dt = lambda t: time.strftime('%d/%m %H:%M', time.gmtime((int(t or 0) - 4 * H) / 1000)) if t else '-'
L = []
aps = set()
for t in ['jogadores_nome', 'presenca', 'turma_membros', 'jogadores_vistos']:
    for r in q(f"SELECT aparelho, nome FROM {t}"):
        if r.get('nome') and sh(chave(r['nome'])) == ALVO: aps.add(r['aparelho'])
for t in ['ranking', 'calcada', 'campeoes', 'copa_premios']:
    for r in q(f"SELECT DISTINCT aparelho, nome FROM {t}"):
        if r.get('nome') and sh(chave(r['nome'])) == ALVO: aps.add(r['aparelho'])
L.append(f'== aparelhos com o apelido: {len(aps)}')
codigos = {}
for ap in sorted(aps):
    a = ap.replace("'", "")
    pl = (q(f"SELECT ate, desde, codigo FROM planos WHERE aparelho = '{a}'") or [{}])[0]
    fo = (q(f"SELECT status, criado_em FROM fotos WHERE aparelho = '{a}'") or [{}])[0]
    pg = (q(f"SELECT atualizado, length(dados) AS t FROM progresso WHERE aparelho = '{a}'") or [{}])[0]
    pr = (q(f"SELECT visto_em, tela, modo, detalhe, nv FROM presenca WHERE aparelho = '{a}'") or [{}])[0]
    de = (q(f"SELECT desde FROM aparelhos WHERE aparelho = '{a}'") or [{}])[0]
    tm = (q(f"SELECT turma, entrou FROM turma_membros WHERE aparelho = '{a}'") or [{}])[0]
    dm = q(f"SELECT edicao, pontos FROM desafio_membros WHERE aparelho = '{a}'")
    ca = q(f"SELECT tipo, periodo FROM campeoes WHERE aparelho = '{a}'")
    cp = q(f"SELECT edicao, pos, codigo FROM copa_premios WHERE aparelho = '{a}'")
    rk = q(f"SELECT periodo, ganhas, jogadas FROM ranking WHERE aparelho = '{a}' ORDER BY periodo DESC LIMIT 4")
    ped = q(f"SELECT produto, status, pago_em FROM pedidos WHERE aparelho = '{a}' ORDER BY criado_em DESC LIMIT 3")
    sx = (q(f"SELECT sx FROM perfil_sexo WHERE aparelho = '{a}'") or [{}])[0]
    su = (q(f"SELECT COUNT(*) AS n FROM suporte WHERE aparelho = '{a}'") or [{}])[0]
    fi = (q(f"SELECT veredito, categoria, em, tentou_em FROM fotos_ia WHERE aparelho = '{a}'") or [{}])[0]
    L.append(f"   foto_ia: {fi.get('veredito') or 'NENHUM'} {fi.get('categoria') or ''} {dt(fi.get('em'))} tentou {dt(fi.get('tentou_em'))}")
    if pl.get('codigo'): codigos.setdefault(pl['codigo'], []).append(h(ap))
    L.append(f"-- {h(ap)} | aparelho desde {dt(de.get('desde'))} | visto {dt(pr.get('visto_em'))} {pr.get('tela') or ''}/{pr.get('modo') or ''} nv {pr.get('nv')} | detalhe {str(pr.get('detalhe') or '')[:60]}")
    L.append(f"   plano: {('ATIVO até ' if int(pl.get('ate') or 0) > A else 'vencido ') + dt(pl.get('ate')) + ' | código ' + sh(str(pl['codigo']))[:6] if pl.get('ate') else 'NENHUM'}")
    L.append(f"   foto: {fo.get('status') or 'NENHUMA'} {dt(fo.get('criado_em'))} | progresso: {('salvo ' + dt(pg.get('atualizado')) + ' (' + str(pg.get('t')) + ' bytes)') if pg.get('atualizado') else 'NENHUM'} | sexo: {sx.get('sx') or '-'} | suporte: {su.get('n')}")
    L.append(f"   Turma: {tm.get('turma') or '-'} | desafio: {dm} | campeões: {ca} | Copa: {[(c.get('edicao'), c.get('pos'), 'código ' + sh(str(c.get('codigo')))[:6] if c.get('codigo') else 'sem código') for c in cp]}")
    L.append(f"   ranking: {rk} | pedidos: {[(p.get('produto'), p.get('status'), dt(p.get('pago_em'))) for p in ped]}")
L.append(f'== códigos de plano (resumo) por aparelho: { {sh(str(k))[:6]: v for k, v in codigos.items()} }')
open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
