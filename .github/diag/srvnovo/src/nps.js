// 08/12 (pedido do dono, com as instruções do NPS): a nota de 0 a 10 ("o quanto você recomendaria...") e o questionário
// opcional. Sem dado pessoal: nem IP, nem nome. Só quem marca "Sim" na P10 (topa ser chamado) deixa o nome no jogo e fica
// ligado ao código aleatório do aparelho, para o dono responder no "Ajuda e suporte" (09/12, pedido do dono: as tratativas).
// Cada resposta tem uma chave sorteada no celular, só para juntar o questionário à nota. O painel do dono mostra o NPS
// (% de notas 9–10 menos % de 0–6), por grupo, por semana, e as respostas do questionário.
import { enviarPush } from './webpush.js';
const DIA = 86400000, MANAUS = 4 * 3600000;
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
export const NPS_GATILHOS = ['3a-partida', 'limite', 'renovacao', 'timeout', 'nao-conta', 'mais'];   // mais: a pessoa tocou em Mais › Dar minha opinião
const OPC = {
  p2: ['amigos', 'mesas', 'eventos', 'ranking', 'missoes', 'offline', 'outro'],
  p3: ['timer', 'zoom', 'missoes', 'contador', 'revanche', 'lento', 'outro', 'nada'],
  p5: ['sim', 'asvezes', 'nao', 'naosei'],
  p6: ['todo-dia', 'semana-varias', 'semana-uma', 'mes', 'primeira'],
  p7: ['sem-limite', 'ranking', 'mesas', 'eventos', 'nada', 'outro'],
  p8: ['sem-limite', 'ranking', 'mesas', 'eventos', 'outro'],
  p10: ['sim', 'nao']
};
const chaveOk = c => /^[a-z0-9]{16,32}$/.test(String(c || ''));
const classe = n => n >= 9 ? 'promotor' : n >= 7 ? 'neutro' : 'detrator';
const versaoOk = v => /^\d{1,2}\.\d{1,3}\.\d{1,3}$/.test(String(v || '')) ? String(v) : null;
// texto livre: sem e-mail, telefone, @ nem link (troca por uma marca), sem quebra de linha, até max letras
export const limpaTx = (s, max) => String(s || '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\S+@\S+\.\S+/g, '[e-mail]').replace(/@\w+/g, '[@]')
  .replace(/https?:\/\/\S+|www\.\S+/gi, '[link]').replace(/\+?\d[\d\s().-]{6,}\d/g, '[número]').replace(/\s+/g, ' ').trim().slice(0, max);
const umaDe = (l, v) => l.includes(v) ? v : null;
const varias = (l, v) => Array.isArray(v) ? [...new Set(v.filter(x => l.includes(x)))] : [];
export async function npsVisto(env, b) {
  const g = NPS_GATILHOS.includes(b && b.gatilho) ? b.gatilho : 'outro', dia = new Date(Date.now() - MANAUS).toISOString().slice(0, 10);
  try { await env.DB.prepare('INSERT INTO nps_visto (dia, gatilho, socio, n) VALUES (?, ?, ?, 1) ON CONFLICT (dia, gatilho, socio) DO UPDATE SET n = n + 1').bind(dia, g, b && b.socio ? 1 : 0).run(); } catch (e) {}
  return { ok: true };
}
export async function npsNota(env, b) {
  const nota = Number(b && b.nota);
  if (!chaveOk(b && b.chave) || !Number.isInteger(nota) || nota < 0 || nota > 10) return { erro: 'dados' };
  const g = NPS_GATILHOS.includes(b.gatilho) ? b.gatilho : 'outro';
  try {
    await env.DB.prepare('INSERT OR IGNORE INTO nps (chave, criado, nota, classe, versao, socio, gatilho, completo) VALUES (?, ?, ?, ?, ?, ?, ?, 0)')
      .bind(b.chave, Date.now(), nota, classe(nota), versaoOk(b.versao), b.socio ? 1 : 0, g).run();
  } catch (e) { return { erro: 'banco' }; }
  return { ok: true };
}
// o questionário maior: só junta à nota da mesma chave (até 2 dias depois); o que não é das alternativas fica de fora
export async function npsQuestionario(env, b) {
  if (!chaveOk(b && b.chave)) return { erro: 'dados' };
  const q = b.q || {}, o = {};
  for (const k of ['p2', 'p3', 'p7', 'p8']) { const v = varias(OPC[k], q[k]); if (v.length) o[k] = v; const t = limpaTx(q[k + 'o'], 200); if (t && v.includes('outro')) o[k + 'o'] = t; }
  if (o.p3 && o.p3.includes('nada')) o.p3 = ['nada'];
  const p4 = Number(q.p4); if (Number.isInteger(p4) && p4 >= 1 && p4 <= 5) o.p4 = p4;
  for (const k of ['p5', 'p6', 'p10']) { const v = umaDe(OPC[k], q[k]); if (v) o[k] = v; }
  const p9 = limpaTx(q.p9, 300); if (p9) o.p9 = p9;
  // 08/12 (dono: "se a nota for baixa em algum dos itens, é importante explicar por que" e "um texto livre no final"): o porquê
  // da nota 0–6, da primeira partida difícil (1–2), das partidas injustas, e o recado final
  for (const k of ['p1por', 'p4por', 'p5por', 'p11']) { const t = limpaTx(q[k], k === 'p11' ? 500 : 300); if (t) o[k] = t; }
  if (o.p10 === 'sim') { const nm = limpaTx(q.p10nome, 16); if (nm) o.p10nome = nm; }
  try {
    const ap = o.p10 === 'sim' && idOk(b.aparelho) ? String(b.aparelho) : null;   // só com o "Sim" da P10
    await env.DB.prepare('UPDATE nps SET q = ?, completo = ?, aparelho = ? WHERE chave = ? AND criado > ?').bind(JSON.stringify(o), b.completo ? 1 : 0, ap, b.chave, Date.now() - 2 * DIA).run();
  } catch (e) { return { erro: 'banco' }; }
  return { ok: true };
}
// 15/12 (auditoria: as versões não somavam o total): as 7 mais novas e o resto junto em "Anteriores"
const verN = v => String(v || '').split('.').map(n => +n || 0).reduce((s, n) => s * 1000 + n, 0);
function porVersao(l) {
  const m = {}; for (const x of l) { const k = x.versao || '—'; (m[k] = m[k] || []).push(x); }
  const ks = Object.keys(m).sort((a, b) => verN(b) - verN(a));
  const linha = (k, v) => Object.assign({ k }, calc(v));
  const out = ks.slice(0, 7).map(k => linha(k, m[k]));
  if (ks.length > 7) out.push(linha('Anteriores', ks.slice(7).flatMap(k => m[k])));
  return out;
}
const calc = l => { const n = l.length; if (!n) return { nps: null, n: 0, p: 0, ne: 0, d: 0 }; const p = l.filter(x => x.nota >= 9).length, d = l.filter(x => x.nota <= 6).length; return { nps: Math.round(100 * (p - d) / n), n, p, ne: n - p - d, d }; };
const semanaDe = t => { const d = new Date(t - MANAUS), volta = (d.getUTCDay() + 6) % 7; return new Date(d.getTime() - volta * DIA).toISOString().slice(0, 10); };   // a segunda-feira
// o painel do dono (Área do dono › Satisfação)
export async function npsPainel(env) {
  let l = [], vistos = [];
  try { l = ((await env.DB.prepare('SELECT chave, criado, nota, versao, socio, gatilho, q, completo, aparelho IS NOT NULL AS pode, status, obs, respondido FROM nps ORDER BY criado DESC LIMIT 20000').all()).results || []); } catch (e) {}
  try { vistos = ((await env.DB.prepare('SELECT dia, gatilho, socio, n FROM nps_visto').all()).results || []); } catch (e) {}
  // 09/12 (auditoria: "duas respostas Teste seguem no NPS de produção"): as marcadas como teste ficam fora de todas as contas
  // (continuam na lista, no filtro Teste, para desfazer)
  const todas = l; l = l.filter(x => x.status !== 'teste');
  const agora = Date.now(), d30 = agora - 30 * DIA, dia30 = new Date(d30 - MANAUS).toISOString().slice(0, 10);
  const l30 = l.filter(x => x.criado >= d30);
  const mostradas = vistos.reduce((s, v) => s + v.n, 0), mostradas30 = vistos.filter(v => v.dia >= dia30).reduce((s, v) => s + v.n, 0);
  const grupo = (lista, f) => { const m = {}; for (const x of lista) { const k = f(x) || '—'; (m[k] = m[k] || []).push(x); } return Object.entries(m).map(([k, v]) => Object.assign({ k }, calc(v))).sort((a, b) => b.n - a.n); };
  const semanas = grupo(l.filter(x => x.criado >= agora - 84 * DIA), x => semanaDe(x.criado)).sort((a, b) => a.k < b.k ? -1 : 1);
  // o questionário: contagem por alternativa, as respostas abertas e quem topou conversar
  const qs = l.map(x => { let q = null; try { q = x.q ? JSON.parse(x.q) : null; } catch (e) {} return q ? Object.assign({ criado: x.criado }, q) : null; }).filter(Boolean);
  const cont = {};
  for (const k of ['p2', 'p3', 'p4', 'p5', 'p6', 'p7', 'p8', 'p10']) {
    const c = {}; let resp = 0;
    for (const q of qs) { const v = q[k]; if (v == null) continue; resp++; for (const x of [].concat(v)) c[x] = (c[x] || 0) + 1; }
    cont[k] = { resp, c };
  }
  const abertas = qs.filter(q => q.p9).slice(0, 80).map(q => ({ t: q.criado, tx: q.p9 }));
  const nota = new Map(l.map(x => [x.criado, x.nota]));
  const porque = {};
  for (const k of ['p1por', 'p4por', 'p5por', 'p11']) porque[k] = qs.filter(q => q[k]).slice(0, 80).map(q => ({ t: q.criado, tx: q[k], nota: k === 'p1por' ? nota.get(q.criado) : k === 'p4por' ? q.p4 : k === 'p5por' ? q.p5 : null }));
  const outros = qs.flatMap(q => ['p2o', 'p3o', 'p7o', 'p8o'].filter(k => q[k]).map(k => ({ t: q.criado, k: k.slice(0, 2), tx: q[k] }))).slice(0, 60);
  const conversar = qs.filter(q => q.p10 === 'sim' && q.p10nome).slice(0, 60).map(q => ({ t: q.criado, nome: q.p10nome }));
  // 09/12 (dono: "como daremos as tratativas e respostas?"): cada resposta com texto escrito vira um item para tratar
  const ROT = { p1por: 'Por que a nota', p4por: 'Por que a primeira partida foi difícil', p5por: 'Por que pareceu injusto', p9: 'O que mudaria primeiro', p11: 'Recado', p2o: 'Gosta (outro)', p3o: 'Incomoda (outro)', p7o: 'Viraria sócio (outro)', p8o: 'Vale no Sócio (outro)' };
  const escritos = [];
  for (const x of todas) {
    let q = null; try { q = x.q ? JSON.parse(x.q) : null; } catch (e) {}
    q = q || {};
    const textos = Object.keys(ROT).filter(k => q[k]).map(k => ({ r: ROT[k], tx: q[k] }));
    // 15/12 (auditoria): nota até 8 sem texto também entra para tratar (antes sumia do painel)
    if (!textos.length && !(q.p10 === 'sim' && q.p10nome) && !(typeof x.nota === 'number' && x.nota <= 8)) continue;
    escritos.push({ c: x.chave, t: x.criado, v: x.versao || null, nota: x.nota, socio: !!x.socio, g: x.gatilho, textos, nome: q.p10 === 'sim' ? (q.p10nome || null) : null, pode: !!x.pode, status: x.status || 'nova', obs: x.obs || '', resp: x.respondido || null });
    if (escritos.length >= 300) break;
  }
  return {
    escritos, novas: escritos.filter(e => e.status === 'nova').length,
    geral30: calc(l30), geral: calc(l), mostradas, mostradas30,
    questionarios: qs.length, completos: l.filter(x => x.completo).length,
    porSocio: grupo(l, x => x.socio ? 'Sócio' : 'Não sócio'), porGatilho: grupo(l, x => x.gatilho), porVersao: porVersao(l),
    semanas, cont, abertas, outros, conversar, porque
  };
}
// o CSV para o dono baixar (uma linha por resposta, sem nada que identifique o jogador)
export async function npsCsv(env) {
  let l = [];
  try { l = ((await env.DB.prepare("SELECT criado, nota, classe, versao, socio, gatilho, q, completo FROM nps WHERE status IS NULL OR status != 'teste' ORDER BY criado").all()).results || []); } catch (e) {}   // 09/12: sem as de teste
  const cel = v => { const s = v == null ? '' : String(v); return /[",;\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const linhas = [['data', 'hora', 'nota', 'classificacao', 'versao', 'perfil', 'gatilho', 'questionario', 'p2_gosta', 'p2_outro', 'p3_incomoda', 'p3_outro', 'p4_primeira_partida', 'p5_justas', 'p6_frequencia', 'p7_virar_socio', 'p7_outro', 'p8_vale_no_socio', 'p8_outro', 'p9_mudaria', 'p10_conversar', 'p10_nome_no_jogo', 'por_que_nota_baixa', 'p4_por_que', 'p5_por_que', 'p11_recado']];
  for (const x of l) {
    let q = {}; try { q = x.q ? JSON.parse(x.q) : {}; } catch (e) {}
    const d = new Date(x.criado - MANAUS).toISOString();
    const j = a => Array.isArray(a) ? a.join('|') : (a == null ? '' : a);
    linhas.push([d.slice(0, 10), d.slice(11, 16), x.nota, x.classe, x.versao || '', x.socio ? 'socio' : 'nao-socio', x.gatilho || '', x.completo ? 'completo' : (x.q ? 'parcial' : 'so-nota'),
      j(q.p2), q.p2o || '', j(q.p3), q.p3o || '', q.p4 || '', q.p5 || '', q.p6 || '', j(q.p7), q.p7o || '', j(q.p8), q.p8o || '', q.p9 || '', q.p10 || '', q.p10nome || '', q.p1por || '', q.p4por || '', q.p5por || '', q.p11 || '']);
  }
  return '﻿' + linhas.map(r => r.map(cel).join(';')).join('\n') + '\n';
}

// ---- 09/12: as tratativas do dono ----
// POST /dono/nps/tratar {chave, status, obs}: Nova, Em análise ou Resolvida, e uma nota interna (só o dono vê)
export async function npsTratar(env, b) {
  if (!/^[a-z0-9]{16,32}$/.test(String(b && b.chave || ''))) return { erro: 'dados' };
  // 15/12 (dono: "apague as respostas teste"): só a que já está marcada como Teste sai do banco de vez
  if (b.apagar === true) {
    try { const r = await env.DB.prepare("DELETE FROM nps WHERE chave = ? AND status = 'teste'").bind(b.chave).run(); return (r.meta && r.meta.changes) ? { ok: true } : { erro: 'nao-e-teste' }; }
    catch (e) { return { erro: 'banco' }; }
  }
  const st = ['nova', 'analise', 'resolvida', 'teste'].includes(b.status) ? b.status : null;   // 09/12: teste = fora da conta
  const obs = b.obs == null ? null : String(b.obs).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 300);
  try {
    if (st) await env.DB.prepare('UPDATE nps SET status = ? WHERE chave = ?').bind(st, b.chave).run();
    if (obs != null) await env.DB.prepare('UPDATE nps SET obs = ? WHERE chave = ?').bind(obs, b.chave).run();
  } catch (e) { return { erro: 'banco' }; }
  return { ok: true };
}
// POST /dono/nps/responder {chave, texto}: só para quem marcou "Sim" na P10. Entra na conversa do "Ajuda e suporte" do jogador
// (primeiro o que ele escreveu na pesquisa, para ele lembrar; depois a resposta) e chega no celular, se os avisos estiverem ligados
export async function npsResponder(env, b) {
  const texto = String((b && b.texto) || '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').trim().slice(0, 1500);
  if (texto.length < 2) return { erro: 'texto-curto' };
  if (!/^[a-z0-9]{16,32}$/.test(String(b && b.chave || ''))) return { erro: 'dados' };
  const x = await env.DB.prepare('SELECT aparelho, q, nota FROM nps WHERE chave = ?').bind(b.chave).first();
  if (!x || !x.aparelho) return { erro: 'anonima' };
  let q = {}; try { q = x.q ? JSON.parse(x.q) : {}; } catch (e) {}
  const dele = q.p1por || q.p9 || q.p11 || q.p5por || q.p4por || '';
  const agora = Date.now();
  await env.DB.prepare("INSERT INTO suporte (msg, aparelho, de, texto, em) VALUES (NULL, ?, 'j', ?, ?)").bind(x.aparelho, `Na pesquisa de satisfação (nota ${x.nota})${dele ? `, você escreveu: "${dele}"` : ''}`.slice(0, 1000), agora - 1).run();
  await env.DB.prepare("INSERT INTO suporte (msg, aparelho, de, texto, em) VALUES (NULL, ?, 'd', ?, ?)").bind(x.aparelho, texto, agora).run();
  await env.DB.prepare("UPDATE nps SET respondido = ?, status = CASE WHEN status IS NULL OR status = 'nova' THEN 'analise' ELSE status END WHERE chave = ?").bind(agora, b.chave).run();
  let avisados = 0;
  try {
    const { results } = await env.DB.prepare('SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint WHERE i.aparelho = ? LIMIT 5').bind(x.aparelho).all();
    const curto = texto.length > 110 ? texto.slice(0, 107).trimEnd() + '…' : texto;
    for (const s of results || []) { let r = 0; try { r = await enviarPush(s, { titulo: 'Resposta do Dominó Manauara', texto: curto, url: '/?abrir=suporte' }, env); } catch (e) {} if (r >= 200 && r < 300) avisados++; }
  } catch (e) {}
  return { ok: true, avisados };
}
