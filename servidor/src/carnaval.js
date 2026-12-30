// 30/12 (dono: "Quero todas as suas recomendações"): Desafio Carnaval, de 11/01 a 28/02/2027 (horário de Manaus), 7 semanas de segunda
// a domingo. Toda segunda sai um confronto entre duas Turmas de tamanho parecido. Vitória em qualquer mesa online vale 1 ponto para a
// Turma de quem ganhou, até 2 por dia e até 10 na semana por pessoa (a ideia é jogar um pouco todo dia). A Turma que vencer mais semanas
// ganha uma estrela. Tudo anda sozinho: a primeira visita (ou o aviso da manhã) da segunda fecha a semana que passou e faz o sorteio.
import { nomeOfensivo } from './motor.js';
import { turmaDoAparelho, nomeSeguro, MENOR_SQL } from './turmas.js';

const MANAUS = 4 * 3600000, DIA = 86400000;
export const CARNAVAL = { edicao: 2027, aviso: Date.UTC(2027, 0, 4) + MANAUS, inicio: Date.UTC(2027, 0, 11) + MANAUS, fim: Date.UTC(2027, 2, 1) + MANAUS, some: Date.UTC(2027, 2, 8) + MANAUS,
  semanas: 7, porDia: 2, porSemana: 10, minimo: 2, ativo: 14, encaixe: 3 };
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const diaDe = t => new Date(t - MANAUS).toISOString().slice(0, 10);
export function quandoCarnaval(env, agora) {
  agora = agora ?? (Number(env && env.DESAFIO_AGORA) || Date.now());
  const C = CARNAVAL; if (agora < C.aviso || agora >= C.some) return null;
  const n = Math.floor((agora - C.inicio) / DIA), aberto = agora >= C.inicio && agora < C.fim;
  return { agora, fase: aberto ? 'aberto' : agora < C.inicio ? 'antes' : 'depois', aberto, semana: aberto ? Math.floor(n / 7) + 1 : agora < C.inicio ? 0 : C.semanas + 1, hoje: aberto ? n % 7 : 0, dia: diaDe(agora) };
}
const diasDa = s => Array.from({ length: 7 }, (_, i) => diaDe(CARNAVAL.inicio + ((s - 1) * 7 + i) * DIA + 3600000));
const q = l => l.map(() => '?').join(',');
const D1 = l => { const o = []; for (let i = 0; i < l.length; i += 40) o.push(l.slice(i, i + 40)); return o; };   // o banco aceita até 100 valores por consulta

// Vitórias de cada um na semana, por Turma: Map turma -> [{ap, n, em}] (do que mais venceu para o que menos venceu; cada um até 10)
async function vitorias(env, semana, turmas) {
  const m = new Map(), dias = diasDa(semana);
  for (const lote of D1([...new Set(turmas.filter(Boolean))])) {
    const { results } = await env.DB.prepare(`SELECT turma, aparelho, SUM(n) AS n, MAX(em) AS em FROM carnaval_vit WHERE turma IN (${q(lote)}) AND dia IN (${q(dias)}) GROUP BY turma, aparelho`).bind(...lote, ...dias).all();
    for (const r of results || []) { if (!m.has(r.turma)) m.set(r.turma, []); m.get(r.turma).push({ ap: r.aparelho, n: Math.min(CARNAVAL.porSemana, r.n || 0), em: r.em || 0 }); }
  }
  for (const l of m.values()) l.sort((a, b) => b.n - a.n || a.em - b.em);
  return m;
}
// o placar da semana: valem os N que mais venceram de cada lado (N = quantos jogam na Turma menor), para o tamanho não decidir
const placar = (l, vale) => (l || []).slice(0, vale).reduce((s, x) => s + x.n, 0);

// Fecha as semanas que passaram (quem fez mais pontos vence; empate não dá a semana para ninguém; na folga, 1 vitória garante)
async function fechar(env, ate) {
  const { results } = await env.DB.prepare('SELECT semana, a, b, vale FROM carnaval_conf WHERE edicao = ? AND semana < ? AND fechado = 0').bind(CARNAVAL.edicao, ate).all();
  const l = results || []; if (!l.length) return 0;
  for (const s of [...new Set(l.map(x => x.semana))]) {
    const cs = l.filter(x => x.semana === s), v = await vitorias(env, s, cs.flatMap(x => [x.a, x.b]));
    const st = env.DB.prepare('UPDATE carnaval_conf SET pa = ?, pb = ?, venceu = ?, fechado = 1 WHERE edicao = ? AND semana = ? AND a = ? AND fechado = 0');
    const up = cs.map(c => { const pa = placar(v.get(c.a), c.vale), pb = c.b ? placar(v.get(c.b), c.vale) : 0; return st.bind(pa, pb, c.b ? (pa > pb ? c.a : pb > pa ? c.b : null) : (pa > 0 ? c.a : null), CARNAVAL.edicao, s, c.a); });
    for (const lote of D1(up)) await env.DB.batch(lote);
  }
  return l.length;
}
const sorte = (cod, s) => { let h = 2166136261 ^ s; for (const c of String(cod)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h ^ (h >>> 13)) >>> 0; };
// Os pares da semana: Turmas em ordem de tamanho, cada uma com a mais parecida que ela ainda não enfrentou.
// lista: [{turma, n}] · jogou: Map turma -> Set das que já enfrentou · folgou: Set · comFolga: se for ímpar, uma folga
export function parear(lista, jogou, folgou, semana, comFolga) {
  const l = lista.slice().sort((x, y) => y.n - x.n || sorte(x.turma, semana) - sorte(y.turma, semana)), out = [];
  let folga = null;
  if (l.length % 2) {   // ímpar: folga a menor que ainda não folgou (fora do sorteio de segunda, ela espera a próxima)
    let i = l.length - 1; while (i > 0 && folgou.has(l[i].turma)) i--; if (folgou.has(l[i].turma)) i = l.length - 1;
    folga = l.splice(i, 1)[0];
  }
  while (l.length) {
    const a = l.shift(), ja = jogou.get(a.turma) || new Set();
    let i = l.findIndex(x => !ja.has(x.turma)); if (i < 0) i = 0;
    out.push([a, l.splice(i, 1)[0]]);
  }
  // sobrou um par repetido no fim da fila: troca com um par vizinho, se os dois ficarem inéditos
  const ja = (x, y) => (jogou.get(x.turma) || new Set()).has(y.turma);
  for (let i = 0; i < out.length; i++) if (ja(...out[i])) for (let k = out.length - 1; k >= 0; k--) {
    if (k === i) continue; const [a, b] = out[i], [c, d] = out[k];
    if (!ja(a, c) && !ja(b, d)) { out[i] = [a, c]; out[k] = [b, d]; break; }
    if (!ja(a, d) && !ja(b, c)) { out[i] = [a, d]; out[k] = [c, b]; break; }
  }
  return { pares: out, folga: comFolga ? folga : null };
}
// O sorteio: na segunda (vez 0), todas as Turmas com 2 pessoas ou mais jogando; de terça a quinta (vez 1 a 3), só as que se formaram
// depois, entre elas. Uma linha por sorteio em carnaval_sem: se duas visitas chegarem juntas, só a primeira grava (tudo ou nada)
async function sortear(env, c) {
  const ed = CARNAVAL.edicao, vez = c.hoje;
  if (vez > CARNAVAL.encaixe) return false;
  const feito = await env.DB.prepare('SELECT MAX(vez) AS v FROM carnaval_sem WHERE edicao = ? AND semana = ?').bind(ed, c.semana).first();
  const ult = feito && feito.v != null ? feito.v : -1; if (ult >= vez) return false;
  const { results: ats } = await env.DB.prepare('SELECT m.turma AS turma, COUNT(DISTINCT m.aparelho) AS gente FROM partidas_dia p JOIN turma_membros m ON m.aparelho = p.aparelho WHERE p.dia >= ? GROUP BY m.turma HAVING COUNT(DISTINCT m.aparelho) >= ?').bind(diaDe(c.agora - CARNAVAL.ativo * DIA), CARNAVAL.minimo).all();
  const { results: cs } = await env.DB.prepare('SELECT semana, a, b FROM carnaval_conf WHERE edicao = ?').bind(ed).all();
  const jogou = new Map(), folgou = new Set(), nesta = new Set(), par = (x, y) => { if (!jogou.has(x)) jogou.set(x, new Set()); jogou.get(x).add(y); };
  for (const x of cs || []) { if (x.b) { par(x.a, x.b); par(x.b, x.a); } else folgou.add(x.a); if (x.semana === c.semana) { nesta.add(x.a); if (x.b) nesta.add(x.b); } }
  const { pares, folga } = parear((ats || []).map(x => ({ turma: x.turma, n: x.gente })).filter(x => !nesta.has(x.turma)), jogou, folgou, c.semana, ult < 0);
  const st = env.DB.prepare('INSERT INTO carnaval_conf (edicao, semana, a, b, vale, vez) VALUES (?, ?, ?, ?, ?, ?)');
  const l = [env.DB.prepare('INSERT INTO carnaval_sem (edicao, semana, vez, em) VALUES (?, ?, ?, ?)').bind(ed, c.semana, vez, c.agora)];
  for (const [a, b] of pares) l.push(st.bind(ed, c.semana, a.turma, b.turma, Math.max(CARNAVAL.minimo, Math.min(a.n, b.n)), vez));
  if (folga) l.push(st.bind(ed, c.semana, folga.turma, null, folga.n, vez));
  await env.DB.batch(l);   // se outra visita gravou antes, a primeira linha já existe e nada daqui entra
  return true;
}
// A campeã: mais semanas vencidas; no empate, mais pontos por pessoa (a Turma grande soma mais, e isso não seria justo); depois, quem chegou primeiro
async function tabela(env, c) {
  const ed = CARNAVAL.edicao;
  const { results: cs } = await env.DB.prepare('SELECT semana, a, b, vale, pa, pb, venceu, fechado, vez FROM carnaval_conf WHERE edicao = ? ORDER BY semana').bind(ed).all();
  const l = cs || [], T = new Map(), de = t => { if (!T.has(t)) T.set(t, { turma: t, venceu: 0, pontos: 0, vale: 0, em: 0 }); return T.get(t); };
  const atual = l.filter(x => !x.fechado), v = atual.length ? await vitorias(env, atual[0].semana, atual.flatMap(x => [x.a, x.b])) : new Map();
  for (const x of atual) { x.pa = placar(v.get(x.a), x.vale); x.pb = x.b ? placar(v.get(x.b), x.vale) : 0; }
  for (const x of l) { const A = de(x.a); A.pontos += x.pa || 0; A.vale += x.vale; if (x.b) { const B = de(x.b); B.pontos += x.pb || 0; B.vale += x.vale; } if (x.venceu) de(x.venceu).venceu++; }
  for (const x of T.values()) x.media = x.vale ? x.pontos / x.vale : 0;
  if (T.size) { const { results: us } = await env.DB.prepare('SELECT turma, MAX(em) AS em FROM carnaval_vit GROUP BY turma').all(); for (const u of us || []) if (T.has(u.turma)) T.get(u.turma).em = u.em || 0; }
  const rk = [...T.values()].filter(x => x.venceu || x.pontos).sort((x, y) => y.venceu - x.venceu || y.media - x.media || x.em - y.em || (x.turma < y.turma ? -1 : 1));
  return { conf: l, rk, v };
}
async function premiar(env) {
  const ed = CARNAVAL.edicao;
  const ja = await env.DB.prepare('SELECT turma, venceu, pontos FROM carnaval_campea WHERE edicao = ?').bind(ed).first(); if (ja) return ja;
  const { rk } = await tabela(env), t = rk[0] || null;
  const r = await env.DB.prepare('INSERT OR IGNORE INTO carnaval_campea (edicao, turma, venceu, pontos, em) VALUES (?, ?, ?, ?, ?)').bind(ed, t ? t.turma : null, t ? t.venceu : 0, t ? t.pontos : 0, Date.now()).run();
  if (t && r && ((r.meta && r.meta.changes) || r.changes)) await env.DB.prepare('UPDATE turmas SET titulos = titulos + 1 WHERE codigo = ?').bind(t.turma).run();
  return t || { turma: null, venceu: 0, pontos: 0 };
}
// O que precisa acontecer nesta hora (fechar, sortear, premiar); depois de feito, esta cópia do servidor não pergunta de novo
let FEITO = '';
export async function andarCarnaval(env, agora) {
  const c = quandoCarnaval(env, agora); if (!c || c.fase === 'antes') return c;
  const k = `${c.semana}:${Math.min(c.hoje, CARNAVAL.encaixe)}`; if (FEITO === k && !(env && env.DESAFIO_AGORA)) return c;
  try { await fechar(env, c.semana); if (c.aberto) { try { await sortear(env, c); } catch (e) { /* outra visita sorteou primeiro */ } } else await premiar(env); FEITO = k; } catch (e) {}
  return c;
}
// Fim de uma partida online: quem venceu (jogando a partida inteira) leva 1 ponto para a Turma, até 2 por dia e 10 na semana.
// -> { aparelho: { turma, hoje, semana, valeu } }
export async function vitoriaCarnaval(env, aparelhos, agora) {
  const c = quandoCarnaval(env, agora), out = {}; if (!c || !c.aberto) return out;
  const dias = diasDa(c.semana);
  for (const ap of [...new Set((aparelhos || []).filter(idOk))]) {
    try {
      const t = await turmaDoAparelho(env, ap); if (!t) { out[ap] = { turma: null }; continue; }
      const f = await env.DB.prepare(`SELECT COALESCE(SUM(n), 0) AS s, COALESCE(SUM(CASE WHEN dia = ? THEN n END), 0) AS h FROM carnaval_vit WHERE aparelho = ? AND dia IN (${q(dias)})`).bind(c.dia, ap, ...dias).first();
      const valeu = f.h < CARNAVAL.porDia && f.s < CARNAVAL.porSemana;
      if (valeu) await env.DB.prepare('INSERT INTO carnaval_vit (dia, aparelho, turma, n, em) VALUES (?, ?, ?, 1, ?) ON CONFLICT (dia, aparelho, turma) DO UPDATE SET n = n + 1, em = excluded.em').bind(c.dia, ap, t.codigo, c.agora).run();
      out[ap] = { turma: nomeSeguro(t.nome), hoje: f.h + (valeu ? 1 : 0), semana: f.s + (valeu ? 1 : 0), valeu };
    } catch (e) {}
  }
  return out;
}
async function nomes(env, cods) {
  const m = new Map();
  for (const lote of D1([...new Set(cods.filter(Boolean))])) { const { results } = await env.DB.prepare(`SELECT codigo, nome, titulos FROM turmas WHERE codigo IN (${q(lote)})`).bind(...lote).all(); for (const r of results || []) m.set(r.codigo, { nome: nomeSeguro(r.nome), titulos: r.titulos || 0 }); }
  return m;
}
// O que o app mostra (vai junto da Turma): a semana, o confronto, as vitórias de quem pediu e quem da Turma já jogou hoje
export async function resumoCarnaval(env, ap, agora) {
  const c = await andarCarnaval(env, agora); if (!c) return null;
  const C = CARNAVAL, r = { fase: c.fase, semana: c.semana, semanas: C.semanas, hoje: c.hoje, porDia: C.porDia, porSemana: C.porSemana };
  const t = idOk(ap) ? await turmaDoAparelho(env, ap) : null;
  let tb = { conf: [], rk: [] }; if (c.fase !== 'antes') tb = await tabela(env, c);
  const minhas = t ? tb.conf.filter(x => x.a === t.codigo || x.b === t.codigo) : [];
  const N = await nomes(env, [...tb.rk.slice(0, 10).map(x => x.turma), ...minhas.flatMap(x => [x.a, x.b]), t && t.codigo]);
  const nome = k => (N.get(k) || {}).nome || 'Turma sem nome', linha = (x, i) => ({ pos: i + 1, nome: nome(x.turma), venceu: x.venceu, pontos: x.pontos, eu: !!t && x.turma === t.codigo || undefined });
  r.total = tb.rk.length; r.rank = tb.rk.slice(0, 10).map(linha);
  if (t) { const i = tb.rk.findIndex(x => x.turma === t.codigo); if (i > 9) { const n = N.get(t.codigo); r.rank.push(Object.assign(linha(tb.rk[i], i), n ? { nome: n.nome } : {})); } }
  if (c.fase === 'depois') { const k = await premiar(env); if (k && k.turma) { const n = (await nomes(env, [k.turma])).get(k.turma); r.campea = { nome: n ? n.nome : 'Turma sem nome', venceu: k.venceu, pontos: k.pontos, eu: !!t && t.codigo === k.turma || undefined }; } }
  if (!t) return r;
  const meu = x => { const eu = x.a === t.codigo; return { pts: eu ? x.pa || 0 : x.pb || 0, dela: eu ? x.pb || 0 : x.pa || 0, outra: x.b ? nome(eu ? x.b : x.a) : null }; };
  r.passadas = minhas.filter(x => x.fechado).map(x => { const m = meu(x); return { semana: x.semana, outra: m.outra, pts: m.pts, dela: m.dela, r: x.venceu === t.codigo ? 'v' : x.b && x.venceu ? 'd' : x.b ? 'e' : 'f' }; });
  r.venceu = minhas.filter(x => x.venceu === t.codigo).length;
  // quem da Turma jogou hoje e em quantos dias da semana (qualquer partida terminada, online ou offline)
  const s = Math.min(C.semanas, Math.max(1, c.semana)), dias = c.fase === 'antes' ? Array.from({ length: 7 }, (_, i) => diaDe(C.aviso + i * DIA + 3600000)) : diasDa(s);
  const { results: ms } = await env.DB.prepare(`SELECT m.aparelho AS ap, m.nome AS nome, (SELECT COUNT(*) FROM partidas_dia p WHERE p.aparelho = m.aparelho AND p.dia IN (${q(dias)}) AND p.n > 0) AS dias,
      (SELECT COUNT(*) FROM partidas_dia p WHERE p.aparelho = m.aparelho AND p.dia = ? AND p.n > 0) AS hoje,
      (SELECT COUNT(DISTINCT p.dia) FROM partidas_dia p WHERE p.aparelho = m.aparelho AND p.dia >= ?) AS viva
    FROM turma_membros m WHERE m.turma = ? AND NOT ${MENOR_SQL} ORDER BY m.entrou LIMIT 60`).bind(...dias, c.dia, diaDe(c.agora - C.ativo * DIA), t.codigo).all();
  const vs = c.aberto ? ((await vitorias(env, c.semana, [t.codigo])).get(t.codigo) || []) : [], vit = new Map(vs.map(x => [x.ap, x.n]));
  r.lista = (ms || []).map(x => ({ nome: nomeOfensivo(x.nome) ? 'Jogador' : x.nome, eu: x.ap === ap || undefined, hoje: !!x.hoje, dias: x.dias || 0, vit: vit.get(x.ap) || 0 }));
  r.ativos = (ms || []).filter(x => x.viva > 0).length;
  if (!c.aberto) { r.estado = r.ativos >= C.minimo ? 'pronta' : 'pouca'; return r; }
  const { results: eu } = await env.DB.prepare(`SELECT dia, SUM(n) AS n FROM carnaval_vit WHERE aparelho = ? AND dia IN (${q(dias)}) GROUP BY dia`).bind(ap, ...dias).all();
  const pd = new Map((eu || []).map(x => [x.dia, x.n])); r.meus = dias.map(d => pd.get(d) || 0);
  const x = minhas.find(y => y.semana === c.semana);
  if (!x) { r.estado = r.ativos >= C.minimo ? 'espera' : 'pouca'; return r; }
  const m = meu(x); r.vale = x.vale; r.a = { nome: nome(t.codigo), pontos: m.pts };
  if (x.b) { r.estado = 'confronto'; r.b = { nome: m.outra, pontos: m.dela }; } else r.estado = 'folga';
  return r;
}
// Avisos no celular: na manhã do sorteio, só para quem é das duas Turmas (ou da que folga); na segunda depois do fim, a campeã
export async function avisosCarnaval(env, agora) {
  const c = await andarCarnaval(env, agora); if (!c || c.fase === 'antes') return [];
  const h = new Date(c.agora - MANAUS).getUTCHours(); if (h < 9 || h > 11) return [];
  const nomeT = n => /^turma\b/i.test(String(n || '').trim()) ? n : 'Turma ' + n, url = '/?abrir=turma', ed = CARNAVAL.edicao;
  if (c.fase === 'depois') {
    if (c.agora - CARNAVAL.fim >= DIA) return [];
    const k = await premiar(env); if (!k || !k.turma) return [];
    const n = (await nomes(env, [k.turma])).get(k.turma);
    return [{ chave: `cv:${ed}:campea`, para: 'turmas', msg: { titulo: 'O Desafio Carnaval tem campeã', texto: `A ${nomeT(n ? n.nome : 'campeã')} venceu ${k.venceu} ${k.venceu === 1 ? 'confronto' : 'confrontos'} e ganhou uma estrela. Veja como ficou a sua Turma.`, url } }];
  }
  if (c.hoje > CARNAVAL.encaixe) return [];
  const { results } = await env.DB.prepare('SELECT a, b FROM carnaval_conf WHERE edicao = ? AND semana = ? AND vez = ?').bind(ed, c.semana, c.hoje).all();
  const cs = results || []; if (!cs.length) return [];
  const cods = cs.flatMap(x => [x.a, x.b]).filter(Boolean), N = await nomes(env, cods), gente = new Map();
  for (const lote of D1(cods)) { const { results: ms } = await env.DB.prepare(`SELECT turma, aparelho FROM turma_membros WHERE turma IN (${q(lote)})`).bind(...lote).all(); for (const m of ms || []) { if (!gente.has(m.turma)) gente.set(m.turma, []); gente.get(m.turma).push(m.aparelho); } }
  const nome = k => (N.get(k) || {}).nome || 'Turma sem nome', out = [];
  for (const x of cs) for (const [eu, outra] of x.b ? [[x.a, x.b], [x.b, x.a]] : [[x.a, null]]) {
    const aps = gente.get(eu) || []; if (!aps.length) continue;
    out.push({ chave: `cv:${ed}:${c.semana}:${eu}`, para: { aparelhos: aps.slice(0, 60) }, msg: outra
      ? { titulo: `${nome(eu)} × ${nome(outra)}`, texto: 'Saiu o confronto da semana no Desafio Carnaval. Cada vitória online vale 1 ponto para a sua Turma, até 2 por dia.', url }
      : { titulo: 'Semana de folga da sua Turma', texto: 'No Desafio Carnaval, uma vitória online de qualquer um da Turma já garante a semana.', url } });
  }
  return out;
}
