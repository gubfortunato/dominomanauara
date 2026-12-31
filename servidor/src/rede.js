// 23/12 (dono: "Vamos estruturar somente o social no jogo"): a rede de jogadores. A amizade nasce no fim da partida: quem
// jogou junto aparece em "Com quem você jogou", e só vale quando os dois tocam em Adicionar.
// - Só para maiores de 18: o menor não aparece, não pede, não recebe e não vê nada disto.
// - Sem texto livre: o recado é uma frase pronta (FRASES).
// - O robô da turma do bairro fica fora: só entra quem é gente e jogou a partida inteira.
// - Ninguém vê o código do aparelho de ninguém: cada pessoa é a chave do Hall da Fama (chaves.js).
// - Quem não quer aparecer desliga (rede_off): não recebe pedido, recado nem chamado, e o cartão some.
// - Quem recusa não avisa o outro: para quem pediu, o pedido continua "enviado".
import { temPlano } from './planos.js';
import { pushPara, nomeDaTurma } from './turmas.js';
import { bloqueado } from './bloqueio.js';
import { nomeOfensivo } from './motor.js';
import { fotosDe, fotoPublica } from './fotos.js';
import { chaveHall } from './chaves.js';
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const kOk = v => /^[0-9a-f]{12}$/.test(String(v || ''));
const DIA = 86400000;
export const REDE = { online: 120000, pedidosDia: 30, amigos: 300, recadosDia: 3, chamadosHora: 3, chamadosDia: 30, chamadoVale: 10 * 60000, recadoVale: 3 * DIA, recusaVale: 60 * DIA, pushPedido: 3, guardaEncontro: 90 * DIA, parceiroVale: 10 * 60000, parceiroVisto: 45000 };
export const FRASES = ['Bora jogar?', 'Quero revanche!', 'Boa partida a de hoje!', 'Parabéns pela vitória!', 'Tô te esperando na Calçada.', 'Cadê tu?'];
const inicioDoDia = () => { const d = new Date(Date.now() - 4 * 3600000); d.setUTCHours(0, 0, 0, 0); return d.getTime() + 4 * 3600000; };   // meia-noite de Manaus
const par = (x, y) => [x, y].sort();
const um = async (env, sql, ...v) => { try { return await env.DB.prepare(sql).bind(...v).first(); } catch (e) { return null; } };
const todos = async (env, sql, ...v) => { try { return (await env.DB.prepare(sql).bind(...v).all()).results || []; } catch (e) { return []; } };
const conta = async (env, sql, ...v) => { const r = await um(env, sql, ...v); return (r && r.n) || 0; };
const nomeSeguro = n => { const s = String(n || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 16); return s && !nomeOfensivo(s) ? s : 'Jogador'; };
const menorDe = async (env, ap) => !!(await um(env, 'SELECT 1 AS x FROM jogadores_nome WHERE aparelho = ?1 AND menor = 1 UNION SELECT 1 FROM presenca WHERE aparelho = ?1 AND menor = 1 LIMIT 1', ap));
const desligou = async (env, ap) => !!(await um(env, 'SELECT 1 AS x FROM rede_off WHERE aparelho = ?', ap));
const barrados = async (env, x, y) => !!(await um(env, 'SELECT 1 AS x FROM rede_bloq WHERE (de = ?1 AND para = ?2) OR (de = ?2 AND para = ?1) LIMIT 1', x, y));
// 24/12 (dono): quem não pode cair na mesma mesa rápida que esta pessoa (ou que a dupla dela): quem ela bloqueou e quem a bloqueou.
// Se o banco falhar, segue sem a lista: a pessoa joga do mesmo jeito
export async function naoJuntos(env, ids) {
  const l = [...new Set((ids || []).map(x => String(x || '')).filter(Boolean))].slice(0, 2), out = new Set();
  for (const ap of l) for (const r of await todos(env, 'SELECT para AS x FROM rede_bloq WHERE de = ?1 UNION SELECT de FROM rede_bloq WHERE para = ?1 LIMIT 300', ap)) out.add(r.x);
  return [...out];
}
const saoAmigos = async (env, x, y) => { const [a, b] = par(x, y); return !!(await um(env, 'SELECT 1 AS x FROM rede_amigos WHERE a = ? AND b = ?', a, b)); };

// 23/12 (dono): a conta do dia, para o administrador ver se a rede funciona. Nunca atrapalha o que a pessoa fez
const diaDe = t => new Date(t - 4 * 3600000).toISOString().slice(0, 10);
async function contar(env, tipo, n) {
  if (n === 0) return;
  try { await env.DB.prepare('INSERT INTO rede_dia (dia, tipo, n) VALUES (?, ?, ?) ON CONFLICT (dia, tipo) DO UPDATE SET n = n + excluded.n').bind(diaDe(Date.now()), tipo, n || 1).run(); } catch (e) {}
}
const mudou = r => (r && r.meta && r.meta.changes) || 0;

// ---------- Quem jogou com quem (mesa.js, no fim da partida inteira até 200) ----------
export async function anotarEncontros(env, quem) {
  const l = (quem || []).filter(q => q && idOk(q.id) && !q.menor);
  if (!l.length) return;
  const agora = Date.now(), st = [];
  for (const q of l) st.push(env.DB.prepare(`INSERT INTO rede_gente (aparelho, k, nome, av, nv, em) VALUES (?, ?, ?, ?, ?, ?)
    ON CONFLICT (aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, nv = excluded.nv, em = excluded.em`).bind(q.id, await chaveHall(q.id), nomeSeguro(q.nome), q.av || null, Math.max(1, Math.min(50, Number(q.nv) || 1)), agora));
  for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) {
    if (l[i].id === l[j].id) continue;
    const [x, y] = l[i].id < l[j].id ? [l[i], l[j]] : [l[j], l[i]], juntos = x.ganhou === y.ganhou;
    st.push(env.DB.prepare(`INSERT INTO rede_encontros (a, b, juntos, juntos_v, va, vb, em) VALUES (?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT (a, b) DO UPDATE SET juntos = juntos + excluded.juntos, juntos_v = juntos_v + excluded.juntos_v, va = va + excluded.va, vb = vb + excluded.vb, em = excluded.em`)
      .bind(x.id, y.id, juntos ? 1 : 0, juntos && x.ganhou ? 1 : 0, !juntos && x.ganhou ? 1 : 0, !juntos && y.ganhou ? 1 : 0, agora));
  }
  await env.DB.batch(st);
  // a partida juntou amigos? E o chamado aceito virou partida?
  const ids = l.map(q => q.id), p = ids.map(() => '?').join(',');
  if (ids.length > 1) {
    if (await um(env, `SELECT 1 AS x FROM rede_amigos WHERE a IN (${p}) AND b IN (${p}) LIMIT 1`, ...ids, ...ids)) await contar(env, 'juntos');
    try { await contar(env, 'partida', mudou(await env.DB.prepare(`UPDATE rede_chamados SET estado = 'jogou' WHERE tipo = 'mesa' AND estado = 'aceito' AND em > ? AND de IN (${p}) AND para IN (${p})`).bind(agora - 6 * 3600000, ...ids, ...ids).run())); } catch (e) {}
  }
}
// o encontro dos dois, do ponto de vista de `eu`
async function encontroDe(env, eu, ele) {
  const [a, b] = par(eu, ele), r = await um(env, 'SELECT juntos, juntos_v, va, vb FROM rede_encontros WHERE a = ? AND b = ?', a, b);
  if (!r) return null;
  const meu = a === eu ? r.va : r.vb, dele = a === eu ? r.vb : r.va;
  return { total: r.juntos + r.va + r.vb, juntos: r.juntos, juntosV: r.juntos_v, eu: meu, ele: dele };
}
// a chave → o aparelho. Quem ainda não jogou online depois desta versão vem do ranking da semana e do mês, dos sócios e da Turma
async function acharPorK(env, k) {
  if (!kOk(k)) return null;
  const r = await um(env, 'SELECT aparelho FROM rede_gente WHERE k = ?', k);
  if (r) return r.aparelho;
  const l = await todos(env, `SELECT DISTINCT aparelho FROM (SELECT aparelho FROM calcada WHERE atualizado > ?1 UNION SELECT aparelho FROM planos WHERE ate > ?2 UNION SELECT aparelho FROM turma_membros UNION SELECT aparelho FROM campeoes WHERE aparelho IS NOT NULL)`, Date.now() - 40 * DIA, Date.now());
  for (const x of l) if (idOk(x.aparelho) && await chaveHall(x.aparelho) === k) {
    const n = await um(env, 'SELECT nome, av FROM jogadores_nome WHERE aparelho = ?', x.aparelho);
    try { await env.DB.prepare('INSERT OR IGNORE INTO rede_gente (aparelho, k, nome, av, nv, em) VALUES (?, ?, ?, ?, 1, ?)').bind(x.aparelho, k, nomeSeguro(n && n.nome), (n && n.av) || null, Date.now()).run(); } catch (e) {}
    return x.aparelho;
  }
  return null;
}
const ondeEsta = p => p.tela === 'game' ? (p.modo === 'on' ? 'Na mesa online' : 'No jogo offline') : p.tela === 'sala' ? 'Esperando na mesa' : 'Com o jogo aberto';

// quem pode usar a rede: gente com cadastro, maior de 18 e sem bloqueio do administrador
async function porta(env, ap, menor) {
  if (!idOk(ap)) return ['aparelho', 400];
  if (menor || await menorDe(env, ap)) return ['menor', 403];
  if (await bloqueado(env, ap)) return ['bloqueado', 403];
  return null;
}
async function corpo(req) { try { return await req.json(); } catch (e) { return null; } }

// ---------- GET /rede?aparelho= — amigos, pedidos, recados e chamados ----------
export async function minha(req, env, origin, h, url) {
  const ap = url.searchParams.get('aparelho'), nao = await porta(env, ap);
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const agora = Date.now(), out = { receber: !(await desligou(env, ap)), frases: FRASES, amigos: [], pedidos: [], enviados: [], chamados: [], bloqueados: [] };
  const l = await todos(env, `WITH g AS (SELECT CASE WHEN a = ?1 THEN b ELSE a END AS ap, em FROM rede_amigos WHERE a = ?1 OR b = ?1)
    SELECT g.ap, g.em, r.k, COALESCE(n.nome, r.nome) AS nome, COALESCE(n.av, r.av) AS av, r.nv, p.tela, p.modo, p.visto_em, p.nv AS pnv, j.ultimo, s.ate,
      (SELECT 1 FROM rede_off o WHERE o.aparelho = g.ap) AS off, EXISTS (SELECT 1 FROM avisos_id i JOIN avisos v ON v.endpoint = i.endpoint WHERE i.aparelho = g.ap) AS avisa
    FROM g JOIN rede_gente r ON r.aparelho = g.ap LEFT JOIN jogadores_nome n ON n.aparelho = g.ap LEFT JOIN presenca p ON p.aparelho = g.ap
      LEFT JOIN jogadores j ON j.aparelho = g.ap LEFT JOIN planos s ON s.aparelho = g.ap
    WHERE NOT EXISTS (SELECT 1 FROM bloqueios x WHERE x.aparelho = g.ap) LIMIT 300`, ap);
  const ped = await todos(env, `SELECT q.de AS ap, q.em, r.k, COALESCE(n.nome, r.nome) AS nome, COALESCE(n.av, r.av) AS av, r.nv, s.ate FROM rede_pedidos q JOIN rede_gente r ON r.aparelho = q.de
    LEFT JOIN jogadores_nome n ON n.aparelho = q.de LEFT JOIN planos s ON s.aparelho = q.de
    WHERE q.para = ? AND q.estado = 'aberto' AND NOT EXISTS (SELECT 1 FROM bloqueios x WHERE x.aparelho = q.de) ORDER BY q.em DESC LIMIT 30`, ap);
  const ch = await todos(env, `SELECT c.id, c.de AS ap, c.tipo, c.mesa, c.frase, c.em, c.estado, r.k, COALESCE(n.nome, r.nome) AS nome, COALESCE(n.av, r.av) AS av FROM rede_chamados c JOIN rede_gente r ON r.aparelho = c.de
    LEFT JOIN jogadores_nome n ON n.aparelho = c.de WHERE c.para = ?1 AND ((c.tipo = 'mesa' AND c.estado = 'aberto' AND c.em > ?2) OR (c.tipo = 'recado' AND c.estado IN ('aberto', 'lido') AND c.em > ?3)) ORDER BY c.em DESC LIMIT 20`, ap, agora - REDE.chamadoVale, agora - REDE.recadoVale);
  // 23/12: quem é da mesma Turma, apareceu nos últimos 30 dias e ainda não é amigo. Ficam de fora menor, bloqueado, quem desligou e quem já te pediu
  const tur = await todos(env, `SELECT m.aparelho AS ap, r.k, COALESCE(n.nome, m.nome) AS nome, COALESCE(n.av, r.av) AS av, r.nv, p.visto_em, p.nv AS pnv, j.ultimo, s.ate, t.nome AS turma,
      EXISTS (SELECT 1 FROM rede_pedidos q WHERE q.de = ?1 AND q.para = m.aparelho) AS enviado
    FROM turma_membros eu JOIN turma_membros m ON m.turma = eu.turma AND m.aparelho <> eu.aparelho JOIN turmas t ON t.codigo = eu.turma JOIN jogadores j ON j.aparelho = m.aparelho
      LEFT JOIN rede_gente r ON r.aparelho = m.aparelho LEFT JOIN jogadores_nome n ON n.aparelho = m.aparelho LEFT JOIN presenca p ON p.aparelho = m.aparelho LEFT JOIN planos s ON s.aparelho = m.aparelho
    WHERE eu.aparelho = ?1 AND j.ultimo > ?2 AND COALESCE(n.menor, 0) <> 1 AND COALESCE(p.menor, 0) <> 1
      AND NOT EXISTS (SELECT 1 FROM rede_amigos f WHERE (f.a = ?1 AND f.b = m.aparelho) OR (f.b = ?1 AND f.a = m.aparelho))
      AND NOT EXISTS (SELECT 1 FROM rede_pedidos q WHERE q.de = m.aparelho AND q.para = ?1 AND q.estado = 'aberto')
      AND NOT EXISTS (SELECT 1 FROM rede_off o WHERE o.aparelho = m.aparelho) AND NOT EXISTS (SELECT 1 FROM bloqueios x WHERE x.aparelho = m.aparelho)
      AND NOT EXISTS (SELECT 1 FROM rede_bloq z WHERE (z.de = ?1 AND z.para = m.aparelho) OR (z.para = ?1 AND z.de = m.aparelho))
    ORDER BY j.ultimo DESC LIMIT 30`, ap, agora - 30 * DIA);
  let fts = new Map(); try { fts = await fotosDe(env, l.concat(ped, ch, tur).map(x => x.ap)); } catch (e) {}
  const base = x => ({ k: x.k, nome: nomeSeguro(x.nome), av: x.av || null, foto: fts.get(x.ap) || null });
  for (const x of l) {
    const on = !x.off && x.visto_em > agora - REDE.online;
    out.amigos.push(Object.assign(base(x), { nv: x.pnv || x.nv || 1, socio: x.ate > agora, on, onde: on ? ondeEsta(x) : null, ultimo: x.off ? null : x.ultimo || null, avisa: !!x.avisa && !x.off, desde: x.em }));
  }
  if (tur.length) {
    out.turma = { nome: nomeSeguro(tur[0].turma), gente: [] };
    for (const x of tur) if (idOk(x.ap)) out.turma.gente.push(Object.assign(base(x), { k: x.k || await chaveHall(x.ap), nv: x.pnv || x.nv || 1, socio: x.ate > agora, on: x.visto_em > agora - REDE.online, ultimo: x.ultimo || null, enviado: !!x.enviado }));
  }
  out.amigos.sort((x, y) => (y.on - x.on) || (y.ultimo || 0) - (x.ultimo || 0));
  for (const x of ped) { const e = await encontroDe(env, ap, x.ap); out.pedidos.push(Object.assign(base(x), { nv: x.nv || 1, socio: x.ate > agora, partidas: (e && e.total) || 0 })); }
  for (const x of ch) out.chamados.push(Object.assign(base(x), { id: x.id, tipo: x.tipo, mesa: x.mesa || null, frase: x.tipo === 'recado' ? FRASES[x.frase] || FRASES[0] : null, dupla: (x.tipo === 'mesa' && x.frase === 1) || undefined, em: x.em, visto: x.estado !== 'aberto', vence: x.tipo === 'mesa' ? x.em + REDE.chamadoVale : null }));
  out.enviados = (await todos(env, 'SELECT r.k FROM rede_pedidos q JOIN rede_gente r ON r.aparelho = q.para WHERE q.de = ? LIMIT 200', ap)).map(x => x.k);
  out.bloqueados = (await todos(env, 'SELECT r.k, COALESCE(n.nome, r.nome) AS nome FROM rede_bloq q JOIN rede_gente r ON r.aparelho = q.para LEFT JOIN jogadores_nome n ON n.aparelho = q.para WHERE q.de = ? LIMIT 100', ap)).map(x => ({ k: x.k, nome: nomeSeguro(x.nome) }));
  return h.json(out, 200, origin);
}
// quanta coisa nova espera a pessoa (vai na resposta da presença, a cada 20 s)
export async function novidades(env, ap) {
  const r = await um(env, `SELECT (SELECT COUNT(*) FROM rede_pedidos WHERE para = ?1 AND estado = 'aberto') + (SELECT COUNT(*) FROM rede_chamados WHERE para = ?1 AND estado = 'aberto' AND em > ?2) AS n,
    (SELECT MAX(id) FROM rede_chamados WHERE para = ?1 AND estado = 'aberto' AND tipo = 'mesa' AND em > ?3) AS mesa`, ap, Date.now() - REDE.recadoVale, Date.now() - REDE.chamadoVale);
  const pq = await quantosQuerem(env, ap);
  return r ? { n: r.n || 0, mesa: r.mesa || 0, pq } : { n: 0, mesa: 0, pq };
}

// ---------- 30/12 (dono): "Quero um parceiro", na tela Jogar em dupla ----------
// Quem está sem parceiro toca e aparece por até 10 minutos para quem abriu a mesma tela. Só aparece quem pediu, é maior de 18, está com o
// jogo aberto e fora de partida. Bloqueio vale dos dois lados, e quem disse "agora não" some da lista de quem chamou.
const PQ_DE = 'FROM rede_parceiro q JOIN presenca p ON p.aparelho = q.aparelho LEFT JOIN jogadores_nome n ON n.aparelho = q.aparelho';
// 31/12 (dono): quem saiu da sala continua na lista até o fim dos 10 minutos: em outra tela, jogando contra a turma do bairro (offline) e, com o
// jogo fechado, só quem recebe aviso no aparelho. Numa partida online, não aparece
const PQ_ONDE = `q.ate > ?2 AND q.aparelho <> ?1 AND (COALESCE(p.tela, '') <> 'game' OR COALESCE(p.modo, '') = 'off')
  AND ((q.visto > ?2 - ${REDE.parceiroVisto} AND p.visto_em > ?2 - ${REDE.online}) OR (p.visto_em <= ?2 - ${REDE.online} AND EXISTS (SELECT 1 FROM avisos_id i JOIN avisos a ON a.endpoint = i.endpoint WHERE i.aparelho = q.aparelho)))
  AND COALESCE(p.menor, 0) <> 1 AND COALESCE(n.menor, 0) <> 1 AND NOT EXISTS (SELECT 1 FROM bloqueios x WHERE x.aparelho = q.aparelho) AND NOT EXISTS (SELECT 1 FROM rede_off o WHERE o.aparelho = q.aparelho)
  AND NOT EXISTS (SELECT 1 FROM rede_bloq z WHERE (z.de = ?1 AND z.para = q.aparelho) OR (z.para = ?1 AND z.de = q.aparelho))
  AND NOT EXISTS (SELECT 1 FROM rede_chamados c WHERE c.de = ?1 AND c.para = q.aparelho AND c.tipo = 'mesa' AND c.estado = 'recusado' AND c.em > ?2 - ${REDE.chamadoVale})`;
// a presença pergunta a cada 20 s, de cada aparelho: com a lista vazia (quase sempre), uma conta só a cada 8 s serve para todos
let PQ_ALGUEM = { em: 0, n: 0 };
async function quantosQuerem(env, ap) {
  const agora = Date.now();
  if (Math.abs(agora - PQ_ALGUEM.em) > 8000) PQ_ALGUEM = { em: agora, n: await conta(env, 'SELECT COUNT(*) AS n FROM rede_parceiro WHERE ate > ?', agora) };
  return PQ_ALGUEM.n ? conta(env, `SELECT COUNT(*) AS n ${PQ_DE} WHERE ${PQ_ONDE}`, ap, agora) : 0;
}
const estaNaLista = async (env, eu, ele) => !!(await um(env, `SELECT 1 AS x ${PQ_DE} WHERE ${PQ_ONDE} AND q.aparelho = ?3`, eu, Date.now(), ele));
const sairDaLista = async (env, ...l) => { try { await env.DB.prepare(`DELETE FROM rede_parceiro WHERE aparelho IN (${l.map(() => '?').join(', ')})`).bind(...l).run(); } catch (e) {} };
// GET /rede/parceiros?aparelho= — quem quer parceiro agora, quanto falta do meu lugar na lista e se alguém me chamou
export async function parceiros(req, env, origin, h, url) {
  const ap = url.searchParams.get('aparelho'), nao = await porta(env, ap);
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const agora = Date.now(), eu = await um(env, 'SELECT ate, visto FROM rede_parceiro WHERE aparelho = ? AND ate > ?', ap, agora);
  if (eu && agora - eu.visto > 15000) { try { await env.DB.prepare('UPDATE rede_parceiro SET visto = ? WHERE aparelho = ?').bind(agora, ap).run(); } catch (e) {} }
  const l = await todos(env, `SELECT q.aparelho AS ap, r.k, COALESCE(n.nome, r.nome) AS nome, COALESCE(n.av, r.av) AS av, COALESCE(p.nv, r.nv, 1) AS nv, (p.visto_em > ?2 - ${REDE.online}) AS aqui ${PQ_DE} JOIN rede_gente r ON r.aparelho = q.aparelho
    WHERE ${PQ_ONDE} ORDER BY q.em LIMIT 6`, ap, agora);
  let fts = new Map(); if (l.length) { try { fts = await fotosDe(env, l.map(x => x.ap)); } catch (e) {} }
  const c = await todos(env, "SELECT id FROM rede_chamados WHERE para = ? AND estado = 'aberto' AND tipo = 'mesa' AND em > ? ORDER BY id LIMIT 8", ap, agora - REDE.chamadoVale);
  return h.json({ lista: l.map(x => ({ k: x.k, nome: nomeSeguro(x.nome), av: x.av || null, foto: fts.get(x.ap) || null, nv: x.nv, on: !!x.aqui })), falta: eu ? eu.ate - agora : 0, chamados: c.map(x => x.id) }, 200, origin);
}
// POST /rede/parceiro {aparelho, entrar, nome, av, nv} — entrar na lista (ou sair)
export async function querParceiro(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const ap = b.aparelho, agora = Date.now();
  if (!b.entrar) { await sairDaLista(env, ap); return h.json({ ok: true, falta: 0 }, 200, origin); }
  if (await desligou(env, ap)) return h.json({ erro: 'desligado' }, 409, origin);
  const ja = await um(env, 'SELECT ate FROM rede_parceiro WHERE aparelho = ? AND ate > ?', ap, agora), nome = nomeSeguro(b.nome || await meuNome(env, ap));
  await env.DB.batch([
    env.DB.prepare('INSERT OR IGNORE INTO rede_gente (aparelho, k, nome, av, nv, em) VALUES (?, ?, ?, ?, ?, ?)').bind(ap, await chaveHall(ap), nome, /^[a-z0-9_-]{1,16}$/i.test(String(b.av || '')) ? b.av : null, Math.max(1, Math.min(50, Math.floor(Number(b.nv) || 1))), agora),
    env.DB.prepare('INSERT INTO rede_parceiro (aparelho, em, ate, visto) VALUES (?1, ?2, ?3, ?2) ON CONFLICT (aparelho) DO UPDATE SET em = excluded.em, ate = excluded.ate, visto = excluded.visto').bind(ap, agora, agora + REDE.parceiroVale)]);
  PQ_ALGUEM.em = 0; if (!ja) await contar(env, 'querparceiro');
  return h.json({ ok: true, falta: REDE.parceiroVale }, 200, origin);
}

// ---------- GET /rede/jogador?aparelho=&k= — o Cartão do jogador ----------
const MEDALHA = /^[a-z]{3,6}\d{0,3}$/, TEMA = /^[a-z][a-z0-9]{2,15}$/;
function lerCartao(txt) {
  let c = {}; try { c = JSON.parse(txt || '{}') || {}; } catch (e) {}
  return c;
}
export async function jogador(req, env, origin, h, url) {
  const ap = url.searchParams.get('aparelho'), nao = await porta(env, ap);
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const alvo = await acharPorK(env, url.searchParams.get('k')), eu = alvo === ap;
  if (!alvo || await menorDe(env, alvo) || await bloqueado(env, alvo)) return h.json({ erro: 'nao-achei' }, 404, origin);
  const off = await desligou(env, alvo), agora = Date.now();
  if (off && !eu && !(await saoAmigos(env, ap, alvo))) return h.json({ erro: 'nao-aparece' }, 404, origin);
  const g = await um(env, `SELECT r.k, COALESCE(n.nome, r.nome) AS nome, COALESCE(n.av, r.av) AS av, r.nv, r.cartao, p.nv AS pnv, p.tela, p.modo, p.visto_em, j.primeiro, s.ate, x.sx
    FROM rede_gente r LEFT JOIN jogadores_nome n ON n.aparelho = r.aparelho LEFT JOIN presenca p ON p.aparelho = r.aparelho LEFT JOIN jogadores j ON j.aparelho = r.aparelho
      LEFT JOIN planos s ON s.aparelho = r.aparelho LEFT JOIN perfil_sexo x ON x.aparelho = r.aparelho WHERE r.aparelho = ?`, alvo);
  if (!g) return h.json({ erro: 'nao-achei' }, 404, origin);
  const c = lerCartao(g.cartao), socio = g.ate > agora, on = !off && g.visto_em > agora - REDE.online;
  const out = { k: g.k, eu, nome: nomeSeguro(g.nome), av: g.av || null, foto: null, nv: g.pnv || g.nv || 1, socio, f: g.sx === 'f' || undefined, turma: null, desde: g.primeiro || null, on, onde: on ? ondeEsta(g) : null,
    vit: c.vit || 0, galos: c.galos || 0, est: c.est || null, medalhas: Array.isArray(c.medalhas) ? c.medalhas.slice(0, 3) : [], capa: socio ? c.capa || null : null, tem: !!g.cartao };
  try { out.foto = await fotoPublica(env, alvo); } catch (e) {}
  try { out.turma = await nomeDaTurma(env, alvo); } catch (e) {}
  if (!eu) {
    const e = await encontroDe(env, ap, alvo), meu = await temPlano(env, ap);
    // o total é de todos; o histórico completo é do sócio
    out.encontro = e ? meu ? Object.assign({ completo: true }, e) : { total: e.total } : null;
    out.amigo = await saoAmigos(env, ap, alvo);
    const p1 = await um(env, 'SELECT 1 AS x FROM rede_pedidos WHERE de = ? AND para = ?', ap, alvo), p2 = await um(env, "SELECT 1 AS x FROM rede_pedidos WHERE de = ? AND para = ? AND estado = 'aberto'", alvo, ap);
    out.pedido = p1 ? 'enviado' : p2 ? 'recebido' : null;
    out.bloqueei = !!(await um(env, 'SELECT 1 AS x FROM rede_bloq WHERE de = ? AND para = ?', ap, alvo));
    out.pode = !out.amigo && !out.pedido && !out.bloqueei && (!!e || await mesmaTurma(env, ap, alvo));
  }
  return h.json(out, 200, origin);
}
const mesmaTurma = async (env, x, y) => !!(await um(env, 'SELECT 1 AS x FROM turma_membros m JOIN turma_membros n ON n.turma = m.turma WHERE m.aparelho = ? AND n.aparelho = ?', x, y));
// POST /rede/cartao {aparelho, nome, av, nv, vit, galos, est, medalhas, capa} — o que o meu cartão mostra
export async function guardarCartao(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const n = v => Math.max(0, Math.min(999999, Math.floor(Number(v) || 0)));
  const c = { vit: n(b.vit), galos: n(b.galos), est: /^[0-3]{4}[0-2]{3,5}(\.\d{1,3})?$/.test(String(b.est || '')) ? b.est : null,
    medalhas: (Array.isArray(b.medalhas) ? b.medalhas : []).filter(x => MEDALHA.test(String(x))).slice(0, 3), capa: TEMA.test(String(b.capa || '')) ? b.capa : null };
  await env.DB.prepare(`INSERT INTO rede_gente (aparelho, k, nome, av, nv, em, cartao) VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT (aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, nv = excluded.nv, cartao = excluded.cartao`)
    .bind(b.aparelho, await chaveHall(b.aparelho), nomeSeguro(b.nome), /^[a-z0-9_-]{1,16}$/i.test(String(b.av || '')) ? b.av : null, Math.max(1, Math.min(50, n(b.nv) || 1)), Date.now(), JSON.stringify(c)).run();
  return h.json({ ok: true }, 200, origin);
}

// GET /rede/jogou?aparelho=&ks=k1,k2,k3 — "Com quem você jogou", no fim da partida: o que cada um é para mim
export async function jogou(req, env, origin, h, url) {
  const ap = url.searchParams.get('aparelho'), nao = await porta(env, ap);
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const out = [];
  for (const k of String(url.searchParams.get('ks') || '').split(',').filter(kOk).slice(0, 3)) {
    const r = await um(env, 'SELECT aparelho FROM rede_gente WHERE k = ?', k), alvo = r && r.aparelho;
    if (!alvo || alvo === ap || await menorDe(env, alvo) || await desligou(env, alvo) || await barrados(env, ap, alvo)) continue;
    const e = await encontroDe(env, ap, alvo); if (!e) continue;
    const amigo = await saoAmigos(env, ap, alvo), p1 = !amigo && await um(env, 'SELECT 1 AS x FROM rede_pedidos WHERE de = ? AND para = ?', ap, alvo),
      p2 = !amigo && !p1 && await um(env, "SELECT 1 AS x FROM rede_pedidos WHERE de = ? AND para = ? AND estado = 'aberto'", alvo, ap);
    out.push({ k, amigo, pedido: p1 ? 'enviado' : p2 ? 'recebido' : null, juntos: e.juntos, contra: e.eu + e.ele });
  }
  return h.json({ gente: out }, 200, origin);
}

// ---------- POST /rede/pedir {aparelho, k} ----------
async function virarAmigos(env, x, y) {
  const [a, b] = par(x, y);
  const r = await env.DB.batch([env.DB.prepare('INSERT OR IGNORE INTO rede_amigos (a, b, em) VALUES (?, ?, ?)').bind(a, b, Date.now()),
    env.DB.prepare('DELETE FROM rede_pedidos WHERE (de = ?1 AND para = ?2) OR (de = ?2 AND para = ?1)').bind(x, y)]);
  await contar(env, 'amizade', mudou(r && r[0]));
}
async function meuNome(env, ap) { const r = await um(env, 'SELECT COALESCE((SELECT nome FROM jogadores_nome WHERE aparelho = ?1), (SELECT nome FROM rede_gente WHERE aparelho = ?1)) AS nome', ap); return nomeSeguro(r && r.nome); }
export async function pedir(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const ap = b.aparelho, alvo = await acharPorK(env, b.k);
  if (!alvo || await menorDe(env, alvo) || await bloqueado(env, alvo)) return h.json({ erro: 'nao-achei' }, 404, origin);
  if (alvo === ap) return h.json({ erro: 'voce' }, 400, origin);
  if (await saoAmigos(env, ap, alvo)) return h.json({ ok: true, amigo: true }, 200, origin);
  if (await desligou(env, alvo) || await barrados(env, ap, alvo)) return h.json({ erro: 'nao-recebe' }, 409, origin);
  const jogaram = !!(await encontroDe(env, ap, alvo));
  if (!jogaram && !(await mesmaTurma(env, ap, alvo))) return h.json({ erro: 'encontro' }, 409, origin);
  // o outro já tinha pedido (mesmo que você tenha dito "agora não" antes): os dois tocaram, viraram amigos
  if (await um(env, 'SELECT 1 AS x FROM rede_pedidos WHERE de = ? AND para = ?', alvo, ap)) {
    await virarAmigos(env, ap, alvo);
    try { await pushPara(env, alvo, 'rede-sim:' + (await chaveHall(ap)), { titulo: `${await meuNome(env, ap)} aceitou a amizade`, texto: 'Agora vocês podem se chamar para a mesa. Veja em Amigos, ao lado do sino.', url: '/?abrir=rede' }); } catch (e) {}
    return h.json({ ok: true, amigo: true }, 200, origin);
  }
  const ja = await um(env, 'SELECT estado, em FROM rede_pedidos WHERE de = ? AND para = ?', ap, alvo), dia = inicioDoDia();
  if (ja) return h.json({ ok: true, enviado: true }, 200, origin);   // aberto, ou recusado (quem pediu não fica sabendo)
  if (await conta(env, 'SELECT COUNT(*) AS n FROM rede_pedidos WHERE de = ? AND em >= ?', ap, dia) >= REDE.pedidosDia) return h.json({ erro: 'limite' }, 429, origin);
  if (await conta(env, 'SELECT COUNT(*) AS n FROM rede_amigos WHERE a = ?1 OR b = ?1', ap) >= REDE.amigos) return h.json({ erro: 'cheio' }, 409, origin);
  const hoje = await conta(env, 'SELECT COUNT(*) AS n FROM rede_pedidos WHERE para = ? AND em >= ?', alvo, dia);
  const eu = await meuNome(env, ap);
  await env.DB.batch([
    env.DB.prepare('INSERT OR IGNORE INTO rede_gente (aparelho, k, nome, nv, em) VALUES (?, ?, ?, 1, ?)').bind(ap, await chaveHall(ap), eu, Date.now()),
    env.DB.prepare("INSERT OR IGNORE INTO rede_pedidos (de, para, em, estado) VALUES (?, ?, ?, 'aberto')").bind(ap, alvo, Date.now())]);
  await contar(env, 'pedido');
  if (hoje < REDE.pushPedido) { try { await pushPara(env, alvo, 'rede-ped:' + (await chaveHall(ap)), { titulo: `${eu} quer ser seu amigo no dominó`, texto: `${jogaram ? 'Vocês já jogaram na mesma mesa' : 'É da sua Turma'}. Toque para responder.`, url: '/?abrir=rede' }); } catch (e) {} }
  return h.json({ ok: true, enviado: true }, 201, origin);
}
// POST /rede/responder {aparelho, k, aceitar}
export async function responder(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const de = await acharPorK(env, b.k), p = de && await um(env, 'SELECT estado FROM rede_pedidos WHERE de = ? AND para = ?', de, b.aparelho);
  if (!p) return b.aceitar && de && await saoAmigos(env, de, b.aparelho) ? h.json({ ok: true, amigo: true, ja: true }, 200, origin) : h.json({ erro: 'nao-achei' }, 404, origin);   // 25/12
  if (!b.aceitar) { await env.DB.prepare("UPDATE rede_pedidos SET estado = 'nao', em = ? WHERE de = ? AND para = ?").bind(Date.now(), de, b.aparelho).run(); await contar(env, 'nao'); return h.json({ ok: true, amigo: false }, 200, origin); }
  if (await bloqueado(env, de) || await barrados(env, de, b.aparelho)) return h.json({ erro: 'nao-achei' }, 404, origin);
  await virarAmigos(env, b.aparelho, de);
  try { await pushPara(env, de, 'rede-sim:' + (await chaveHall(b.aparelho)), { titulo: `${await meuNome(env, b.aparelho)} aceitou a amizade`, texto: 'Agora vocês podem se chamar para a mesa. Veja em Amigos, ao lado do sino.', url: '/?abrir=rede' }); } catch (e) {}
  return h.json({ ok: true, amigo: true }, 200, origin);
}
// POST /rede/desfazer {aparelho, k}
export async function desfazer(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const alvo = await acharPorK(env, b.k); if (!alvo) return h.json({ erro: 'nao-achei' }, 404, origin);
  const [x, y] = par(b.aparelho, alvo);
  await contar(env, 'desfez', mudou(await env.DB.prepare('DELETE FROM rede_amigos WHERE a = ? AND b = ?').bind(x, y).run()));
  return h.json({ ok: true }, 200, origin);
}
// POST /rede/bloquear {aparelho, k, tirar?, motivo?} — bloquear desfaz a amizade e fecha os pedidos; com motivo, também denuncia ao administrador
const MOTIVOS = { apelido: 'apelido ofensivo', foto: 'foto imprópria', jogo: 'atrapalha a partida de propósito', recado: 'incomoda com recados ou pedidos' };
export async function bloquear(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const ap = b.aparelho, alvo = await acharPorK(env, b.k);
  if (!alvo || alvo === ap) return h.json({ erro: 'nao-achei' }, 404, origin);
  if (b.tirar) { await env.DB.prepare('DELETE FROM rede_bloq WHERE de = ? AND para = ?').bind(ap, alvo).run(); return h.json({ ok: true }, 200, origin); }
  const [x, y] = par(ap, alvo), agora = Date.now();
  await env.DB.batch([env.DB.prepare('INSERT OR IGNORE INTO rede_bloq (de, para, em) VALUES (?, ?, ?)').bind(ap, alvo, agora),
    env.DB.prepare('DELETE FROM rede_amigos WHERE a = ? AND b = ?').bind(x, y),
    env.DB.prepare('DELETE FROM rede_pedidos WHERE (de = ?1 AND para = ?2) OR (de = ?2 AND para = ?1)').bind(ap, alvo),
    env.DB.prepare("UPDATE rede_chamados SET estado = 'cancelado' WHERE ((de = ?1 AND para = ?2) OR (de = ?2 AND para = ?1)) AND estado = 'aberto'").bind(ap, alvo)]);
  await contar(env, 'bloqueou');
  const m = MOTIVOS[b.motivo];
  if (m && await conta(env, 'SELECT COUNT(*) AS n FROM mensagens WHERE marca = ? AND criado_em > ?', 'rede:' + await chaveHall(ap), agora - DIA) < 5) {
    await env.DB.prepare("INSERT INTO mensagens (criado_em, tipo, texto, nome, contato, versao, aparelho, marca, status) VALUES (?, 'problema', ?, ?, '', '', '', ?, 'novo')")
      .bind(agora, `Denúncia pelo Cartão do jogador: "${await meuNome(env, alvo)}" (${m}). Para bloquear, procure o apelido em Jogadores.`, await meuNome(env, ap), 'rede:' + await chaveHall(ap)).run();
  }
  return h.json({ ok: true, denunciado: !!m }, 200, origin);
}

// ---------- POST /rede/chamar {aparelho, k, mesa} ou {aparelho, k, frase} ----------
async function mesaBoa(env, codigo, ap) {   // a mesa existe, é com os amigos, está esperando, quem chama está sentado nela e tem cadeira livre. 30/12: devolve a mesa
  try {
    const r = await (await env.MESA.get(env.MESA.idFromName(codigo)).fetch('https://mesa/info?id=' + encodeURIComponent(ap))).json();
    return r && r.existe && !r.publica && r.fase === 'espera' && r.meu && r.livres > 0 ? r : null;
  } catch (e) { return null; }
}
export async function chamar(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const ap = b.aparelho, alvo = await acharPorK(env, b.k), agora = Date.now(), dia = inicioDoDia();
  // 30/12: quem está em "Quero um parceiro" também pode ser chamado, por quem está na sala da dupla
  const recado = b.mesa == null, frase = Number(b.frase), amigo = !!alvo && alvo !== ap && await saoAmigos(env, ap, alvo), querPar = !!alvo && !amigo && !recado && await estaNaLista(env, ap, alvo);
  if (!alvo || !(amigo || querPar) || await bloqueado(env, alvo)) return h.json({ erro: b.dupla && !recado ? 'saiu-lista' : 'amigo' }, 403, origin);
  if (await desligou(env, alvo)) return h.json({ erro: 'nao-recebe' }, 409, origin);
  let sala = null;
  if (recado && !(Number.isInteger(frase) && FRASES[frase])) return h.json({ erro: 'frase' }, 400, origin);
  if (recado && await conta(env, "SELECT COUNT(*) AS n FROM rede_chamados WHERE de = ? AND para = ? AND tipo = 'recado' AND em >= ?", ap, alvo, dia) >= REDE.recadosDia) return h.json({ erro: 'limite-recado' }, 429, origin);
  if (!recado) {
    if (await conta(env, "SELECT COUNT(*) AS n FROM rede_chamados WHERE de = ? AND para = ? AND tipo = 'mesa' AND em > ?", ap, alvo, agora - 3600000) >= REDE.chamadosHora
      || await conta(env, "SELECT COUNT(*) AS n FROM rede_chamados WHERE de = ? AND tipo = 'mesa' AND em >= ?", ap, dia) >= REDE.chamadosDia) return h.json({ erro: 'limite-chamado' }, 429, origin);
    if (/^\d{5}$/.test(String(b.mesa))) sala = await mesaBoa(env, String(b.mesa), ap);
    if (!sala || (querPar && !(sala.dupla && sala.humanos === 1))) return h.json({ erro: 'mesa' }, 409, origin);
    // os dois se chamaram ao mesmo tempo: quem tocou por último vai para a sala do outro, em vez de um esperar pelo outro
    if (b.dupla && sala.dupla) {
      const cruz = await um(env, "SELECT id, mesa FROM rede_chamados WHERE de = ? AND para = ? AND tipo = 'mesa' AND estado = 'aberto' AND em > ? ORDER BY id DESC LIMIT 1", alvo, ap, agora - REDE.chamadoVale);
      const la = cruz && cruz.mesa && await mesaBoa(env, cruz.mesa, alvo);
      if (la && la.dupla) { await aceitou(env, cruz.id, alvo, ap); return h.json({ ok: true, ir: cruz.mesa }, 200, origin); }
    }
    try { await env.DB.prepare("UPDATE rede_chamados SET estado = 'cancelado' WHERE de = ? AND para = ? AND tipo = 'mesa' AND estado = 'aberto'").bind(ap, alvo).run(); } catch (e) {}
  }
  const r = await env.DB.prepare("INSERT INTO rede_chamados (de, para, tipo, mesa, frase, em, estado) VALUES (?, ?, ?, ?, ?, ?, 'aberto')").bind(ap, alvo, recado ? 'recado' : 'mesa', recado ? null : String(b.mesa), recado ? frase : sala.dupla ? 1 : null, agora).run();
  const id = r && r.meta && r.meta.last_row_id, eu = await meuNome(env, ap);
  if (querPar) { try { await env.DB.prepare('INSERT OR IGNORE INTO rede_gente (aparelho, k, nome, nv, em) VALUES (?, ?, ?, 1, ?)').bind(ap, await chaveHall(ap), eu, agora).run(); } catch (e) {} }   // sem esta linha, o chamado não aparece para o outro
  await contar(env, recado ? 'recado' : 'chamado');
  let avisos = 0;
  // quem está na lista de parceiros com o jogo aberto vê a janela na tela; com o jogo fechado, recebe o aviso no aparelho (31/12)
  const ja = await um(env, 'SELECT visto_em FROM presenca WHERE aparelho = ?', alvo), fora = !(ja && ja.visto_em > agora - REDE.online);
  if (querPar && fora) try { avisos = await pushPara(env, alvo, 'rede-ch:' + id, { titulo: `${eu} quer ser seu parceiro`, texto: 'A mesa da dupla está aberta. Toque para jogar juntos.', url: '/?abrir=rede&ver=mesa' }, { ttl: REDE.chamadoVale / 1000, urgencia: 'high' }); } catch (e) {}
  if (!querPar) try { avisos = await pushPara(env, alvo, 'rede-ch:' + id, recado ? { titulo: `${eu} mandou um recado`, texto: FRASES[frase], url: '/?abrir=rede' } : { titulo: `${eu} te chamou para a mesa`, texto: 'A mesa está aberta esperando você. Toque para entrar.', url: '/?abrir=rede&ver=mesa' }, recado ? undefined : { ttl: REDE.chamadoVale / 1000, urgencia: 'high' }); } catch (e) {}
  const p = await um(env, 'SELECT visto_em FROM presenca WHERE aparelho = ?', alvo);
  return h.json({ ok: true, id, vence: recado ? null : agora + REDE.chamadoVale, on: !!(p && p.visto_em > agora - REDE.online), avisos }, 201, origin);
}
// o chamado aceito: conta e, se era para jogar em dupla, tira os dois da lista de quem quer parceiro
async function aceitou(env, id, de, para) {
  const r = await env.DB.prepare("UPDATE rede_chamados SET estado = 'aceito' WHERE id = ? AND estado = 'aberto'").bind(id).run();
  if (!mudou(r)) return;
  await contar(env, 'entrou');
  if (await um(env, 'SELECT 1 AS x FROM rede_chamados WHERE id = ? AND frase = 1', id)) {
    if (!(await saoAmigos(env, de, para))) await contar(env, 'formoupar');
    await sairDaLista(env, de, para); PQ_ALGUEM.em = 0;
    // os outros chamados abertos dos dois acabam aqui: ninguém fica esperando quem já tem parceiro
    try { await env.DB.prepare("UPDATE rede_chamados SET estado = CASE WHEN de IN (?1, ?2) THEN 'cancelado' ELSE 'recusado' END WHERE tipo = 'mesa' AND estado = 'aberto' AND frase = 1 AND (de IN (?1, ?2) OR para IN (?1, ?2))").bind(de, para).run(); } catch (e) {}
  }
}
// POST /rede/visto {aparelho, id, entrar?} — recado lido, ou o chamado respondido (entrar devolve o número da mesa)
export async function visto(req, env, origin, h) {
  const b = await corpo(req), nao = b ? await porta(env, b.aparelho, b.menor) : ['formato', 400];
  if (nao) return h.json({ erro: nao[0] }, nao[1], origin);
  const c = await um(env, 'SELECT id, de, tipo, mesa, frase, em, estado FROM rede_chamados WHERE id = ? AND para = ?', Number(b.id) || 0, b.aparelho);
  if (!c) return h.json({ erro: 'nao-achei' }, 404, origin);
  if (c.tipo === 'mesa' && b.entrar && (c.estado !== 'aberto' || c.em + REDE.chamadoVale < Date.now())) return h.json({ erro: 'venceu' }, 409, origin);
  if (c.tipo === 'mesa' && b.entrar && c.frase === 1) {   // a sala de quem chamou ainda está lá, com a cadeira do parceiro vazia?
    const la = await mesaBoa(env, c.mesa, c.de);
    if (!la || la.humanos > 1) { await env.DB.prepare("UPDATE rede_chamados SET estado = 'cancelado' WHERE id = ?").bind(c.id).run(); return h.json({ erro: 'saiu-mesa' }, 409, origin); }
  }
  if (c.tipo === 'mesa' && b.entrar) { await aceitou(env, c.id, c.de, b.aparelho); return h.json({ ok: true, mesa: c.mesa }, 200, origin); }
  await env.DB.prepare('UPDATE rede_chamados SET estado = ? WHERE id = ?').bind(c.tipo === 'mesa' ? 'recusado' : 'lido', c.id).run();
  if (c.tipo === 'mesa' && c.estado === 'aberto') await contar(env, 'agoranao');
  return h.json({ ok: true, mesa: null }, 200, origin);
}
// GET /rede/chamado?aparelho=&id= — quem chamou acompanha a resposta
export async function chamado(req, env, origin, h, url) {
  const ap = url.searchParams.get('aparelho'); if (!idOk(ap)) return h.json({ erro: 'aparelho' }, 400, origin);
  const c = await um(env, 'SELECT estado, em FROM rede_chamados WHERE id = ? AND de = ?', Number(url.searchParams.get('id')) || 0, ap);
  return c ? h.json({ estado: c.estado === 'aberto' && c.em + REDE.chamadoVale < Date.now() ? 'vencido' : c.estado }, 200, origin) : h.json({ erro: 'nao-achei' }, 404, origin);
}
// POST /rede/config {aparelho, receber}
export async function config(req, env, origin, h) {
  const b = await corpo(req); if (!b || !idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  if (b.receber) await env.DB.prepare('DELETE FROM rede_off WHERE aparelho = ?').bind(b.aparelho).run();
  else await env.DB.prepare('INSERT OR REPLACE INTO rede_off (aparelho, em) VALUES (?, ?)').bind(b.aparelho, Date.now()).run();
  return h.json({ ok: true, receber: !!b.receber }, 200, origin);
}

// ---------- Troca de aparelho (pagamentos.js, levarIdentidade) e limpeza ----------
export async function levarRede(env, de, para) {
  const tenta = async f => { try { await f(); } catch (e) {} };
  await tenta(async () => {
    const n = await um(env, 'SELECT nome, av, nv, cartao FROM rede_gente WHERE aparelho = ?', de);
    if (n) await env.DB.prepare('INSERT OR IGNORE INTO rede_gente (aparelho, k, nome, av, nv, em, cartao) VALUES (?, ?, ?, ?, ?, ?, ?)').bind(para, await chaveHall(para), n.nome, n.av, n.nv, Date.now(), n.cartao).run();
  });
  for (const r of await todos(env, 'SELECT a, b, em FROM rede_amigos WHERE a = ?1 OR b = ?1', de)) await tenta(async () => {
    const o = r.a === de ? r.b : r.a; await env.DB.prepare('DELETE FROM rede_amigos WHERE a = ? AND b = ?').bind(r.a, r.b).run();
    if (o !== para) { const [a, b] = par(o, para); await env.DB.prepare('INSERT OR IGNORE INTO rede_amigos (a, b, em) VALUES (?, ?, ?)').bind(a, b, r.em).run(); }
  });
  for (const r of await todos(env, 'SELECT * FROM rede_encontros WHERE a = ?1 OR b = ?1', de)) await tenta(async () => {
    const o = r.a === de ? r.b : r.a; await env.DB.prepare('DELETE FROM rede_encontros WHERE a = ? AND b = ?').bind(r.a, r.b).run();
    if (o === para) return;
    const [a, b] = par(o, para), meu = r.a === de ? r.va : r.vb, dele = r.a === de ? r.vb : r.va;
    await env.DB.prepare(`INSERT INTO rede_encontros (a, b, juntos, juntos_v, va, vb, em) VALUES (?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT (a, b) DO UPDATE SET juntos = juntos + excluded.juntos, juntos_v = juntos_v + excluded.juntos_v, va = va + excluded.va, vb = vb + excluded.vb, em = MAX(em, excluded.em)`)
      .bind(a, b, r.juntos, r.juntos_v, a === para ? meu : dele, a === para ? dele : meu, r.em).run();
  });
  for (const c of ['de', 'para']) for (const t of ['rede_pedidos', 'rede_bloq']) await tenta(() => env.DB.prepare(`UPDATE OR IGNORE ${t} SET ${c} = ? WHERE ${c} = ?`).bind(para, de).run());
  await tenta(() => env.DB.prepare('INSERT OR IGNORE INTO rede_off (aparelho, em) SELECT ?, em FROM rede_off WHERE aparelho = ?').bind(para, de).run());
}
// ---------- GET /dono/rede — o administrador vê se a rede está funcionando ----------
// A conta por dia não diz quem. A lista do que acabou de acontecer mostra os apelidos das amizades e dos chamados (os 7 dias guardados);
// o recado, a recusa e o bloqueio ficam só na conta
export async function donoRede(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const agora = Date.now(), hoje = diaDe(agora), d7 = diaDe(agora - 6 * DIA), d30 = diaDe(agora - 29 * DIA), conta3 = {};
  for (const r of await todos(env, 'SELECT tipo, SUM(CASE WHEN dia = ?1 THEN n ELSE 0 END) AS hoje, SUM(CASE WHEN dia >= ?2 THEN n ELSE 0 END) AS d7, SUM(n) AS d30 FROM rede_dia WHERE dia >= ?3 GROUP BY tipo', hoje, d7, d30)) conta3[r.tipo] = [r.hoje, r.d7, r.d30];
  const fora = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)";
  const n = await um(env, `SELECT (SELECT COUNT(*) FROM rede_amigos) AS amizades, (SELECT COUNT(*) FROM rede_pedidos WHERE estado = 'aberto') AS esperando,
    (SELECT COUNT(*) FROM jogadores WHERE ultimo > ?1 AND ${fora}) AS ativos,
    (SELECT COUNT(*) FROM jogadores WHERE ultimo > ?1 AND ${fora} AND aparelho IN (SELECT a FROM rede_amigos UNION SELECT b FROM rede_amigos)) AS com_amigo,
    (SELECT COUNT(*) FROM rede_off) AS desligados`, agora - 7 * DIA);
  const nome = "(SELECT COALESCE((SELECT nome FROM jogadores_nome WHERE aparelho = X), (SELECT nome FROM rede_gente WHERE aparelho = X)))", nm = c => nome.split('X').join(c);
  const am = await todos(env, `SELECT 'amizade' AS tipo, em, ${nm('f.a')} AS a, ${nm('f.b')} AS b, NULL AS estado FROM rede_amigos f WHERE em > ? ORDER BY em DESC LIMIT 40`, agora - 7 * DIA);
  const pe = await todos(env, `SELECT 'pedido' AS tipo, em, ${nm('q.de')} AS a, ${nm('q.para')} AS b, NULL AS estado FROM rede_pedidos q WHERE estado = 'aberto' AND em > ? ORDER BY em DESC LIMIT 40`, agora - 7 * DIA);
  const ch = await todos(env, `SELECT 'chamado' AS tipo, em, ${nm('c.de')} AS a, ${nm('c.para')} AS b, estado FROM rede_chamados c WHERE tipo = 'mesa' AND em > ? ORDER BY em DESC LIMIT 40`, agora - 7 * DIA);
  const ev = am.concat(pe, ch).sort((x, y) => y.em - x.em).slice(0, 40).map(x => ({ t: x.tipo, em: x.em, a: nomeSeguro(x.a), b: nomeSeguro(x.b), e: x.tipo === 'chamado' ? x.estado === 'aberto' && x.em + REDE.chamadoVale < agora ? 'vencido' : x.estado : undefined }));
  return h.json({ conta: conta3, amizades: (n && n.amizades) || 0, esperando: (n && n.esperando) || 0, ativos: (n && n.ativos) || 0, comAmigo: (n && n.com_amigo) || 0, desligados: (n && n.desligados) || 0, ev }, 200, origin);
}

export async function limparRede(env) {
  const agora = Date.now();
  try { await env.DB.prepare('DELETE FROM rede_dia WHERE dia < ?').bind(diaDe(agora - 400 * DIA)).run(); } catch (e) {}
  for (const [sql, v] of [['DELETE FROM rede_chamados WHERE em < ?', agora - 7 * DIA], ['DELETE FROM rede_parceiro WHERE ate < ?', agora - 3600000], ['DELETE FROM rede_pedidos WHERE em < ?', agora - REDE.recusaVale],
    ['DELETE FROM rede_encontros WHERE em < ? AND NOT EXISTS (SELECT 1 FROM rede_amigos f WHERE f.a = rede_encontros.a AND f.b = rede_encontros.b)', agora - REDE.guardaEncontro]])
    { try { await env.DB.prepare(sql).bind(v).run(); } catch (e) {} }
}
