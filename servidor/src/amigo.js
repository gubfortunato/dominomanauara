// 31/12 (pedido do dono, plano dos 2.500 sócios): TRAGA UM AMIGO. O sócio que trouxe alguém que vira sócio de 1 mês ou mais ganha 7
// dias de sócio, e o amigo também ganha 7 dias. Só tempo de sócio (não é dinheiro) e só depois do pagamento confirmado.
//  - 31/12 13h21 (dono): só SÓCIO ganha na hora. De quem não é sócio, os dias ficam guardados e entram quando ele virar sócio de 1 mês ou mais;
//  - vale até 28/02/2027, 23h59 de Manaus (a compra do amigo). Os dias guardados não vencem;
//  - 31/12 13h39 (dono: "É daqui pra frente"): só vale o amigo que chega depois que entrou no ar (marco amigo-inicio). Nada retroativo;
//  - conta quem é novo de verdade no app e chegou pelo link do convite (/?amigo=CODIGO) ou pelo link de uma mesa (tabela convites);
//  - o amigo tem 30 dias, a partir da chegada, para virar sócio. Os passes de 7 e 15 dias não contam;
//  - quem paga não pode já ter sido sócio em outro aparelho (a mesma pessoa no Asaas): ninguém ganha trazendo a si mesmo;
//  - só para maiores de 18; bloqueado não convida nem ganha; sem limite de amigos. Compra devolvida desfaz os 7 dias dos dois.
import { nomeChave } from './planos.js';
import { contaTeste, TESTE_EM } from './contateste.js';
import { enviarPush } from './webpush.js';
import { PRESENTE_SQL } from './natal.js';
const DIA = 86400000;
export const AMIGO_DIAS = 7, AMIGO_PRAZO = 30, AMIGO_MIN = 28, AMIGO_FIM = Date.UTC(2027, 2, 1, 4) - 1;   // 28/02/2027, 23h59 de Manaus
// 31/12 15h19 (dono: "Sim", só na conta de teste): enquanto for false, só o convite da conta de teste dele existe. Vira true no lançamento (04/01, com o ok dele)
export const AMIGO_TODOS = false, AMIGO_TESTE_INI = Date.UTC(2026, 11, 31, 19);
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const limpa = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]/g, '').replace(/\s+/g, ' ').trim().slice(0, max);
const LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const novoCodigo = () => [...crypto.getRandomValues(new Uint8Array(6))].map(b => LETRAS[b % LETRAS.length]).join('');
export const amigoOk = v => { const c = String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); return /^[A-HJ-NP-Z2-9]{6}$/.test(c) ? c : null; };
const um = async (env, sql, ...v) => { try { return await env.DB.prepare(sql).bind(...v).first(); } catch (e) { return null; } };
const todos = async (env, sql, ...v) => { try { const { results } = await env.DB.prepare(sql).bind(...v).all(); return results || []; } catch (e) { return []; } };
const mudou = r => (r && r.meta && r.meta.changes) || 0;
const menor = async (env, ap) => !!(await um(env, 'SELECT 1 AS x FROM jogadores_nome WHERE aparelho = ? AND menor = 1', ap));
const bloqueado = async (env, ap) => !!(await um(env, 'SELECT 1 AS x FROM bloqueios WHERE aparelho = ?', ap));
const socioAgora = async (env, ap, agora) => !!(await um(env, `SELECT 1 AS x FROM planos p WHERE p.aparelho = ? AND p.ate > ? AND NOT ${PRESENTE_SQL('p', agora)}`, ap, agora));   // o presente de Natal não conta como sócio
const nomeDe = async (env, ap) => { const n = await um(env, 'SELECT nome FROM jogadores_nome WHERE aparelho = ? AND menor = 0', ap); return n && n.nome ? limpa(n.nome, 16) : null; };

const inicio = async env => ((await um(env, "SELECT em FROM marcos WHERE chave = 'amigo-inicio'")) || {}).em || AMIGO_TESTE_INI;
async function codigoDe(env, ap, nome, agora) {
  for (let k = 0; k < 5; k++) {
    const c = await um(env, 'SELECT codigo, nome FROM amigo_convite WHERE aparelho = ?', ap);
    if (c) { if (nome && c.nome !== nome) await env.DB.prepare('UPDATE amigo_convite SET nome = ? WHERE aparelho = ?').bind(nome, ap).run(); return c.codigo; }
    try { await env.DB.prepare('INSERT OR IGNORE INTO amigo_convite (codigo, aparelho, nome, em) VALUES (?, ?, ?, ?)').bind(novoCodigo(), ap, nome || null, agora).run(); } catch (e) {}
  }
  return null;
}
// quem chegou por esta pessoa (link do convite ou link de mesa), do mais novo para o mais antigo. Menor de 18 não aparece
async function meus(env, ap, agora) {
  const l = await todos(env, `SELECT x.aparelho, x.em, MAX(x.pago_em) AS pago_em, MAX(x.dias) AS dias, MAX(x.guardado) AS guardado, n.nome, COALESCE(n.menor, 0) AS menor FROM (
      SELECT aparelho, em, pago_em, dias, guardado FROM amigo_chegou WHERE padrinho = ?1 AND desfeito IS NULL
      UNION ALL SELECT aparelho, em, NULL, 0, 0 FROM convites WHERE anfitriao = ?1 AND em > ?2) x
    LEFT JOIN jogadores_nome n ON n.aparelho = x.aparelho GROUP BY x.aparelho ORDER BY MAX(x.pago_em) DESC, x.em DESC LIMIT 60`, ap, Math.max(agora - AMIGO_PRAZO * DIA, await inicio(env)));
  return l.filter(x => !x.menor).map(x => ({ nome: x.nome ? limpa(x.nome, 16) : null, em: x.em, socio: !!x.pago_em, dias: x.dias || 0, guardado: x.guardado === 1 }));
}

// POST /amigo {aparelho, nome, menor, convite?, visto?}: o convite da pessoa, quem já veio por ela e, para quem chegou pelo link, de quem é o convite
export async function amigo(req, env, origin, h) {
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!b || !idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  const agora = Date.now(), ap = b.aparelho, nome = limpa(b.nome, 16);
  if (b.menor || await menor(env, ap)) return h.json({ fora: 'menor' }, 200, origin);
  if (await bloqueado(env, ap)) return h.json({ fora: 'bloqueado' }, 200, origin);
  const teste = await contaTeste(env, ap);
  if (!AMIGO_TODOS && !teste) {   // fase de teste: só entra quem veio pelo convite da conta de teste
    const p = await um(env, 'SELECT padrinho AS a FROM amigo_chegou WHERE aparelho = ?', ap) || (amigoOk(b.convite) && await um(env, 'SELECT aparelho AS a FROM amigo_convite WHERE codigo = ?', amigoOk(b.convite)));
    if (!p || !(await contaTeste(env, p.a))) return h.json({ fora: 'ainda' }, 200, origin);
  }
  if (teste && b.testar) await testar(env, ap, b, h, agora);
  if (b.visto) await env.DB.prepare('UPDATE amigo_chegou SET visto_amigo = CASE WHEN aparelho = ?1 THEN 1 ELSE visto_amigo END, visto_padrinho = CASE WHEN padrinho = ?1 THEN 1 ELSE visto_padrinho END WHERE (aparelho = ?1 OR padrinho = ?1) AND pago_em IS NOT NULL').bind(ap).run();
  const aberto = agora <= AMIGO_FIM, c = aberto ? amigoOk(b.convite) : null; let motivo;
  if (c && !(await um(env, 'SELECT 1 AS x FROM amigo_chegou WHERE aparelho = ?', ap))) {
    const p = await um(env, 'SELECT aparelho, nome FROM amigo_convite WHERE codigo = ?', c), j = await um(env, 'SELECT primeiro FROM jogadores WHERE aparelho = ?', ap);
    if (!p) motivo = 'codigo';
    else if (p.aparelho === ap || (nome && p.nome && nomeChave(nome) === nomeChave(p.nome))) motivo = 'proprio';
    else if ((j && j.primeiro < agora - DIA) || await um(env, "SELECT 1 AS x FROM pedidos WHERE aparelho = ? AND status = 'pago'", ap)) motivo = 'ja-joga';
    else await env.DB.prepare("INSERT OR IGNORE INTO amigo_chegou (aparelho, padrinho, via, em) VALUES (?, ?, 'link', ?)").bind(ap, p.aparelho, agora).run();
  }
  const eu = await um(env, 'SELECT padrinho, em, pago_em FROM amigo_chegou WHERE aparelho = ? AND desfeito IS NULL', ap);
  const lista = await meus(env, ap, agora);
  return h.json({ aberto, fim: AMIGO_FIM, euSocio: await socioAgora(env, ap, agora), guardados: lista.reduce((a, x) => a + (x.guardado ? x.dias : 0), 0),
    codigo: await codigoDe(env, ap, nome, agora), dias: lista.reduce((a, x) => a + (x.guardado ? 0 : x.dias), 0), chegaram: lista.length, socios: lista.filter(x => x.socio).length, lista: lista.slice(0, 20),
    de: eu ? { nome: await nomeDe(env, eu.padrinho), ate: Math.min(eu.em + AMIGO_PRAZO * DIA, AMIGO_FIM), valeu: !!eu.pago_em } : null, motivo }, 200, origin);
}

// Compra confirmada (pagamentos.js, pedidoPago): a primeira de 1 mês ou mais de quem chegou por um convite dá 7 dias aos dois
export async function amigoPago(env, pedido, dias, ligarPlano) {
  if (!pedido || !idOk(pedido.aparelho) || !(dias >= AMIGO_MIN)) return null;
  const agora = Date.now(), ap = pedido.aparelho;
  // os dias que esta pessoa tinha guardado entram agora
  const g0 = await um(env, 'SELECT SUM(dias) AS d FROM amigo_chegou WHERE padrinho = ? AND guardado = 1 AND desfeito IS NULL', ap);
  if (g0 && g0.d > 0 && mudou(await env.DB.prepare('UPDATE amigo_chegou SET guardado = 2, visto_padrinho = 0 WHERE padrinho = ? AND guardado = 1 AND desfeito IS NULL').bind(ap).run())) await ligarPlano(env, ap, g0.d);
  if (agora > AMIGO_FIM) return null;
  let c = await um(env, 'SELECT padrinho, em, pago_em, desfeito FROM amigo_chegou WHERE aparelho = ?', ap);
  if (!c) {   // chegou pelo link de uma mesa
    const m = await um(env, 'SELECT anfitriao, em FROM convites WHERE aparelho = ? AND anfitriao IS NOT NULL', ap);
    if (!m || m.em < await inicio(env)) return null;   // chegou antes: não conta
    c = { padrinho: m.anfitriao, em: m.em, mesa: true };
  }
  if (!AMIGO_TODOS && !(await contaTeste(env, c.padrinho))) return null;
  if (c.pago_em || c.desfeito || c.padrinho === ap || agora > c.em + AMIGO_PRAZO * DIA) return null;
  if (await menor(env, ap) || await menor(env, c.padrinho) || await bloqueado(env, c.padrinho)) return null;
  // já tinha comprado 1 mês ou mais neste aparelho, ou a mesma pessoa já pagou em outro: não é sócio novo
  if (await um(env, "SELECT 1 AS x FROM pedidos WHERE aparelho = ? AND id <> ? AND status IN ('pago', 'devolvido') AND produto NOT IN ('aps', 'apq')", ap, pedido.id)) return null;
  const g = await um(env, 'SELECT pessoa FROM pagadores WHERE pedido = ?', pedido.id);
  if (g && g.pessoa && await um(env, "SELECT 1 AS x FROM pagadores x JOIN pedidos d ON d.id = x.pedido WHERE x.pessoa = ? AND d.aparelho <> ? AND d.status IN ('pago', 'devolvido')", g.pessoa, ap)) return null;
  if (c.mesa) await env.DB.prepare("INSERT OR IGNORE INTO amigo_chegou (aparelho, padrinho, via, em) VALUES (?, ?, 'mesa', ?)").bind(ap, c.padrinho, c.em).run();
  const socio = await socioAgora(env, c.padrinho, agora);
  const r = await env.DB.prepare('UPDATE amigo_chegou SET pago_em = ?, pedido = ?, dias = ?, guardado = ?, visto_amigo = 0, visto_padrinho = 0 WHERE aparelho = ? AND pago_em IS NULL').bind(agora, pedido.id, AMIGO_DIAS, socio ? 0 : 1, ap).run();
  if (!mudou(r)) return null;   // dois avisos do mesmo pagamento: o primeiro valeu
  await ligarPlano(env, ap, AMIGO_DIAS);
  if (socio) await ligarPlano(env, c.padrinho, AMIGO_DIAS);
  await avisar(env, c.padrinho, await nomeDe(env, ap), socio);
  return { padrinho: c.padrinho, guardado: !socio };
}
// Só na conta de teste do dono: faz de conta que o amigo pagou, que ele mesmo comprou, ou recomeça. O amigo de teste sai dos números do painel
async function testar(env, ap, b, h, agora) {
  const run = async (sql, ...v) => mudou(await env.DB.prepare(sql).bind(...v).run());
  if (b.testar === 'virou') {
    const x = await um(env, "SELECT aparelho FROM amigo_chegou WHERE padrinho = ? AND em = ? AND pago_em IS NULL AND via = 'link'", ap, Number(b.em) || 0); if (!x) return;
    if (!(await run("UPDATE amigo_chegou SET pago_em = ?, pedido = 'teste', dias = ?, guardado = ?, visto_amigo = 0, visto_padrinho = 0 WHERE aparelho = ? AND pago_em IS NULL", agora, AMIGO_DIAS, b.socio ? 0 : 1, x.aparelho))) return;
    await env.DB.prepare('INSERT INTO dono_aparelhos (aparelho, em) VALUES (?, ?) ON CONFLICT(aparelho) DO NOTHING').bind(x.aparelho, TESTE_EM).run();
    await h.ligarPlano(env, x.aparelho, AMIGO_DIAS); if (b.socio) await h.ligarPlano(env, ap, AMIGO_DIAS);
    await avisar(env, ap, await nomeDe(env, x.aparelho), !!b.socio);
  } else if (b.testar === 'comprei') {
    const g = await um(env, 'SELECT SUM(dias) AS d FROM amigo_chegou WHERE padrinho = ? AND guardado = 1 AND desfeito IS NULL', ap);
    if (g && g.d > 0 && await run('UPDATE amigo_chegou SET guardado = 2, visto_padrinho = 0 WHERE padrinho = ? AND guardado = 1 AND desfeito IS NULL', ap)) await h.ligarPlano(env, ap, g.d);
  } else if (b.testar === 'zerar') {
    for (const x of await todos(env, "SELECT aparelho, dias, guardado FROM amigo_chegou WHERE padrinho = ? AND pedido = 'teste'", ap)) for (const q of [x.aparelho, x.guardado === 1 ? null : ap].filter(Boolean)) await run('UPDATE planos SET ate = MAX(0, ate - ?) WHERE aparelho = ? AND ate > 0', x.dias * DIA, q);
    await run("DELETE FROM amigo_chegou WHERE padrinho = ? AND (pedido = 'teste' OR pago_em IS NULL)", ap);
  }
}
async function avisar(env, ap, nome, socio) {
  if (!env.VAPID_PRIVATE_JWK || !env.VAPID_PUBLIC) return;
  const msg = { titulo: socio ? 'Você ganhou 7 dias de sócio' : 'Você tem 7 dias de sócio guardados', url: '/?abrir=amigo',
    texto: `${nome || 'O amigo que você trouxe'} virou sócio pelo seu convite. ${socio ? 'Os 7 dias já estão no seu plano.' : 'Os 7 dias entram quando você virar sócio.'}` };
  for (const s of await todos(env, 'SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint WHERE i.aparelho = ? LIMIT 5', ap)) {
    let r = 0; try { r = await enviarPush(s, msg, env); } catch (e) {}
    if (r === 404 || r === 410) { try { await env.DB.prepare('DELETE FROM avisos WHERE id = ?').bind(s.id).run(); await env.DB.prepare('DELETE FROM avisos_id WHERE endpoint = ?').bind(s.endpoint).run(); } catch (e) {} }
  }
}
// O que o app ainda não mostrou: os 7 dias de quem entrou por convite e os de quem trouxe (vai junto da conta, em contaDe)
export async function amigoNovidade(env, ap) {
  const l = await todos(env, 'SELECT c.aparelho, c.padrinho, c.guardado, n.nome FROM amigo_chegou c LEFT JOIN jogadores_nome n ON n.aparelho = CASE WHEN c.aparelho = ?1 THEN c.padrinho ELSE c.aparelho END AND n.menor = 0 WHERE c.pago_em IS NOT NULL AND c.desfeito IS NULL AND ((c.aparelho = ?1 AND c.visto_amigo = 0) OR (c.padrinho = ?1 AND c.visto_padrinho = 0)) LIMIT 20', ap);
  if (!l.length) return null;
  const eu = l.find(x => x.aparelho === ap), trouxe = l.filter(x => x.padrinho === ap);
  // tipo: ganhou (já no plano), guardou (não é sócio) ou soltou (virou sócio e os guardados entraram)
  const tipo = trouxe.some(x => x.guardado === 2) ? 'soltou' : trouxe.some(x => x.guardado === 1) ? 'guardou' : 'ganhou';
  return { dias: AMIGO_DIAS, de: eu ? limpa(eu.nome, 16) || 'um amigo' : null, trouxe: trouxe.map(x => limpa(x.nome, 16) || null), tipo: trouxe.length ? tipo : null };
}
// Compra devolvida: os 7 dias dos dois saem
export async function amigoDesfaz(env, pedidoId) {
  const c = await um(env, 'SELECT aparelho, padrinho, dias, guardado FROM amigo_chegou WHERE pedido = ? AND desfeito IS NULL', pedidoId);
  if (!c || !c.dias) return false;
  const r = await env.DB.prepare('UPDATE amigo_chegou SET desfeito = ? WHERE aparelho = ? AND desfeito IS NULL').bind(Date.now(), c.aparelho).run();
  if (!mudou(r)) return false;
  // os guardados ainda não tinham entrado no plano de quem trouxe
  for (const ap of [c.aparelho, c.guardado === 1 ? null : c.padrinho].filter(Boolean)) await env.DB.prepare('UPDATE planos SET ate = MAX(0, ate - ?) WHERE aparelho = ? AND ate > 0').bind(c.dias * DIA, ap).run();
  return true;
}
// Trocou de aparelho: o convite, quem veio por ele e de quem a pessoa veio vão junto
export async function amigoLevar(env, de, para) {
  if (!de || !para || de === para) return;
  const run = async (sql, ...v) => { try { await env.DB.prepare(sql).bind(...v).run(); } catch (e) {} };
  if (await um(env, 'SELECT 1 AS x FROM amigo_convite WHERE aparelho = ?', de)) { await run('DELETE FROM amigo_convite WHERE aparelho = ?', para); await run('UPDATE amigo_convite SET aparelho = ? WHERE aparelho = ?', para, de); }
  if (AMIGO_TODOS) await run('UPDATE convites SET anfitriao = ? WHERE anfitriao = ?', para, de);
  await run('UPDATE amigo_chegou SET padrinho = ? WHERE padrinho = ?', para, de);
  await run('UPDATE OR IGNORE amigo_chegou SET aparelho = ? WHERE aparelho = ?', para, de);
}
