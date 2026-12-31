// 13/11 (pedido do dono: "IA e gestão do app", com o dono aprovando o que importa). Três partes:
// 1) RELATÓRIO DO DIA: às 9h (Manaus) o servidor fecha os números de ontem (pessoas, novos, partidas, vendas, sócios,
//    mensagens, possíveis fraudes), guarda no banco e manda um aviso no celular do dono. O painel mostra os últimos 7 dias.
//    Os números são contados direto no banco (sem IA): o relatório não inventa nada.
// 2) ALERTAS: nas rodadas do agendado, se os pagamentos pararem (pedidos abertos e nenhum pago) ou o movimento da noite
//    cair muito em relação aos 7 dias anteriores, o dono recebe um aviso (no máximo um de cada por dia).
// 3) RASCUNHO DE RESPOSTA: cada mensagem nova do suporte ganha uma sugestão de resposta escrita pela IA do Cloudflare,
//    com os fatos do jogo e o contexto de quem mandou. Ela nunca é enviada sozinha: aparece no painel, o dono confere,
//    muda o que quiser e toca em "Responder no app".
import { avisarDono } from './pessoa.js';
import { sugerir, escrever, contextoPessoa, novidadesUteis, primeiroNome } from './atende.js';   // 29/12
import { PRESENTE_SQL } from './natal.js';   // 21/12
import { contarSocios, socioSQL } from './socios.js';   // 08/12: a conta única de sócios
import { grupos } from './pessoas.js';   // 22/12: os códigos da mesma pessoa

const MANAUS = 4 * 3600000, DIA = 86400000;
const diaManaus = t => new Date(t - MANAUS).toISOString().slice(0, 10);
const inicioDia = d => Date.parse(d + 'T00:00:00Z') + MANAUS;   // 00:00 de Manaus do dia 'AAAA-MM-DD', em ms
const dm = d => d.slice(8, 10) + '/' + d.slice(5, 7);
const reais = v => 'R$ ' + Number(v || 0).toFixed(2).replace('.', ',');

async function um(env, q, ...a) { try { return (await env.DB.prepare(q).bind(...a).first()) || {}; } catch (e) { return {}; } }
async function todos(env, q, ...a) { try { return (await env.DB.prepare(q).bind(...a).all()).results || []; } catch (e) { return []; } }

// ---------- 1) Relatório do dia ----------
export async function montarRelatorio(env, dia) {
  const ini = inicioDia(dia), fim = ini + DIA, agora = Date.now();
  // 08/12 (dono: duas médias de 7 dias diferentes): a média é a dos 7 dias que terminam no dia do relatório, a mesma do Crescimento
  const dias7 = []; for (let k = 6; k >= 0; k--) dias7.push(diaManaus(ini - k * DIA + 1));
  const pessoas = (await um(env, 'SELECT COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia = ?', dia)).n || 0;
  const pessoas7 = await todos(env, `SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia IN (${dias7.map(() => '?').join(',')}) GROUP BY dia`, ...dias7);
  const novos = (await um(env, 'SELECT COUNT(*) AS n FROM jogadores WHERE semente = 0 AND primeiro >= ? AND primeiro < ?', ini, fim)).n || 0;
  const vivo = await um(env, 'SELECT partidas, galos FROM vivo_dia WHERE dia = ?', dia);
  const vivo7 = await todos(env, `SELECT dia, partidas FROM vivo_dia WHERE dia IN (${dias7.map(() => '?').join(',')})`, ...dias7);
  const pico = await um(env, 'SELECT hora, maximo FROM pico_hora WHERE dia = ? ORDER BY maximo DESC, em ASC LIMIT 1', dia);
  const vendasL = await todos(env, "SELECT produto, COUNT(*) AS n, SUM(valor) AS total FROM pedidos WHERE status = 'pago' AND pago_em >= ? AND pago_em < ? GROUP BY produto", ini, fim);
  const socios = (await contarSocios(env, agora)).pessoas;   // 08/12: a conta única, na hora em que o relatório é feito (sociosEm)
  // 22/12 (conferência do dono): por pessoa, e sem quem já tem outro código valendo (pagou de novo em outro aparelho), sem os
  // aparelhos de teste e sem os do administrador (antes contava cada código que venceu no dia)
  const venceram = await todos(env, 'SELECT codigo FROM planos WHERE ate >= ? AND ate < ? AND ate < ? AND aparelho NOT LIKE \'teste-%\' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = planos.aparelho AND g.ate = planos.ate AND g.tirado IS NULL AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = \'pago\')) AND NOT ' + PRESENTE_SQL('planos', fim), ini, fim, agora);
  let acabaram = 0;
  { let g = null; try { g = await grupos(env); } catch (e) {}
    const gr = c => (g && g.cod.get(c)) || c, ativos = new Set((await todos(env, `SELECT p.codigo ${socioSQL(agora)}`, agora)).map(r => gr(r.codigo)));
    acabaram = new Set(venceram.map(r => gr(r.codigo)).filter(x => !ativos.has(x))).size; }
  const msgs = (await um(env, "SELECT COUNT(*) AS n FROM mensagens WHERE criado_em >= ? AND criado_em < ? AND tipo <> 'patrocinio'", ini, fim)).n || 0;
  const pendentes = (await um(env, "SELECT COUNT(*) AS n FROM mensagens WHERE status = 'novo' AND tipo <> 'patrocinio'")).n || 0;
  const respondidas = (await um(env, "SELECT COUNT(*) AS n FROM suporte WHERE de = 'd' AND em >= ? AND em < ?", ini, fim)).n || 0;
  const bloqueios = (await um(env, 'SELECT COUNT(*) AS n FROM bloqueios WHERE em >= ? AND em < ?', ini, fim)).n || 0;
  const vigia = (await um(env, 'SELECT COUNT(*) AS n FROM apelidos_vigia WHERE desde >= ? AND desde < ?', ini, fim)).n || 0;
  const burlas = (await um(env, 'SELECT COUNT(DISTINCT aparelho) AS n FROM burlas WHERE dia = ?', dia)).n || 0;
  const convites = (await um(env, 'SELECT COUNT(*) AS n FROM convites WHERE em >= ? AND em < ?', ini, fim)).n || 0;
  const robo = await um(env, 'SELECT versao, ganho FROM robo_pesos WHERE ativo = 1 AND em >= ? AND em < ? ORDER BY versao DESC LIMIT 1', ini, fim);   // 13/11
  const media = (l, casas) => { const v = l.map(x => Number(x.n != null ? x.n : x.partidas) || 0).filter(x => x > 0), f = casas ? 10 : 1; return v.length ? Math.round(f * v.reduce((s, x) => s + x, 0) / v.length) / f : 0; };
  const vendas = { n: vendasL.reduce((s, x) => s + (x.n || 0), 0), total: Math.round(100 * vendasL.reduce((s, x) => s + (Number(x.total) || 0), 0)) / 100, produtos: vendasL.map(x => ({ p: x.produto, n: x.n, total: Number(x.total) || 0 })) };
  const r = {
    v: 2, janela: { de: dias7[0], ate: dias7[dias7.length - 1] }, sociosEm: agora,   // 08/12
    dia, pessoas, pessoasMedia: media(pessoas7, 1), novos, partidas: (vivo && vivo.partidas) || 0, partidasMedia: media(vivo7), galos: (vivo && vivo.galos) || 0,
    pico: pico && pico.maximo ? { hora: pico.hora, n: pico.maximo } : null, vendas, socios, acabaram,
    mensagens: { novas: msgs, pendentes, respondidas }, fraude: { bloqueios, vigia, burlas }, convites,
    robo: robo && robo.versao ? { versao: robo.versao, ganho: robo.ganho } : null
  };
  // destaques simples (regras, não IA): o que mudou muito em relação à média dos 7 dias anteriores
  const d = [];
  const comp = (v, m, nome) => { if (m >= 5 && v <= m * 0.6) d.push(`${nome} abaixo da média (${v} contra ${m})`); else if (m >= 5 && v >= m * 1.4) d.push(`${nome} acima da média (${v} contra ${m})`); };
  if (agora >= fim) { comp(pessoas, Math.round(r.pessoasMedia), 'Pessoas'); comp(r.partidas, r.partidasMedia, 'Partidas'); }   // 31/12: só com o dia inteiro (de manhã, hoje sempre parecia abaixo da média)
  if (pendentes) d.push(`${pendentes} ${pendentes === 1 ? 'mensagem esperando' : 'mensagens esperando'} resposta`);
  if (bloqueios + vigia) d.push(`Fraude: ${bloqueios} ${bloqueios === 1 ? 'bloqueio' : 'bloqueios'} e ${vigia} ${vigia === 1 ? 'apelido' : 'apelidos'} em vigia`);
  if (r.robo) d.push(`🤖 O robô melhorou (versão ${r.robo.versao}): ganha ${String(Math.round(10 * r.robo.ganho) / 10).replace('.', ',')} ${Math.abs(r.robo.ganho) === 1 ? 'ponto' : 'pontos'} por mão do anterior`);
  if (acabaram) d.push(`${acabaram} ${acabaram === 1 ? 'plano acabou' : 'planos acabaram'} sem renovar`);
  r.destaques = d;
  return r;
}
export function textoRelatorio(r) {
  const v = r.vendas.n ? `💰 ${r.vendas.n} ${r.vendas.n === 1 ? 'venda' : 'vendas'}, ${reais(r.vendas.total)}` : '💰 nenhuma venda';
  return `👥 ${r.pessoas} ${r.pessoas === 1 ? 'pessoa' : 'pessoas'} (${r.novos} ${r.novos === 1 ? 'nova' : 'novas'}) · 🎲 ${r.partidas} partidas · ${v} · ★ ${r.socios} sócios`
    + (r.mensagens.pendentes ? ` · ✉️ ${r.mensagens.pendentes} ${r.mensagens.pendentes === 1 ? 'mensagem' : 'mensagens'} para responder` : '');
}
// No agendado das 9h (Manaus): fecha o dia de ontem uma vez só e avisa o dono
export async function relatorioDiario(env) {
  const agora = Date.now(), ontem = diaManaus(agora - DIA);
  const ja = await um(env, 'SELECT dia FROM relatorios WHERE dia = ?', ontem);
  if (ja && ja.dia) return;
  const r = await montarRelatorio(env, ontem);
  try { await env.DB.prepare('INSERT OR IGNORE INTO relatorios (dia, dados, em) VALUES (?, ?, ?)').bind(ontem, JSON.stringify(r), agora).run(); } catch (e) { return; }
  try { await env.DB.prepare('DELETE FROM relatorios WHERE dia < ?').bind(diaManaus(agora - 90 * DIA)).run(); } catch (e) {}
  await avisarDono(env, `relatorio:${ontem}`, `📊 Como foi ontem (${dm(ontem)})`, textoRelatorio(r), '/?abrir=relatorio');
}
// GET /dono/relatorio: os últimos 7 relatórios (se ainda não tem o de ontem, monta na hora, sem avisar) e o parcial de hoje
export async function donoRelatorio(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const agora = Date.now(), ontem = diaManaus(agora - DIA), hoje = diaManaus(agora);
  let lista = (await todos(env, 'SELECT dia, dados FROM relatorios ORDER BY dia DESC LIMIT 7')).map(x => { try { return JSON.parse(x.dados); } catch (e) { return null; } }).filter(Boolean);
  // 08/12: o de ontem feito antes da média nova (sem v: 2) é refeito na hora, para as duas médias baterem já
  if (!lista.length || lista[0].dia !== ontem || !lista[0].v) lista = [await montarRelatorio(env, ontem), ...lista.filter(x => x.dia !== ontem)].slice(0, 7);
  const parcial = await montarRelatorio(env, hoje);
  return h.json({ hoje: parcial, dias: lista }, 200, origin);
}

// ---------- 2) Alertas ----------
export async function alertas(env) {
  const agora = Date.now(), hoje = diaManaus(agora);
  // pagamentos parados: 3 ou mais pedidos abertos nas últimas 6 h e nenhum pago nas últimas 24 h, num jogo que vende
  try {
    const abertos = (await um(env, "SELECT COUNT(*) AS n FROM pedidos WHERE criado_em > ? AND status <> 'pago'", agora - 6 * 3600000)).n || 0;
    const pagos24 = (await um(env, "SELECT COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND pago_em > ?", agora - DIA)).n || 0;
    const pagos7 = (await um(env, "SELECT COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND pago_em > ?", agora - 7 * DIA)).n || 0;
    if (abertos >= 3 && !pagos24 && pagos7 >= 2)
      await avisarDono(env, `alerta-pag:${hoje}`, '⚠️ Pagamentos parados?', `${abertos} pedidos abertos nas últimas 6 horas e nenhum pagamento confirmado em 24 horas. Vale conferir o Asaas.`);
  } catch (e) {}
  // movimento da noite: das 18h às 20h (Manaus), pessoas de hoje até agora bem abaixo da média dos 7 dias na mesma hora
  try {
    const h = new Date(agora - MANAUS).getUTCHours();
    if (h >= 18 && h <= 20) {
      const dias7 = []; for (let k = 7; k >= 1; k--) dias7.push(diaManaus(agora - k * DIA));
      const hojeN = (await um(env, 'SELECT COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia = ? AND hora <= ?', hoje, h)).n || 0;
      const l = await todos(env, `SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE hora <= ? AND dia IN (${dias7.map(() => '?').join(',')}) GROUP BY dia`, h, ...dias7);
      const vals = l.map(x => x.n || 0).filter(x => x > 0), m = vals.length >= 3 ? vals.reduce((s, x) => s + x, 0) / vals.length : 0;
      if (m >= 15 && hojeN < m * 0.5)
        await avisarDono(env, `alerta-mov:${hoje}`, '⚠️ Movimento baixo hoje', `Até as ${h}h vieram ${hojeN} pessoas; nos últimos 7 dias, a média até essa hora é ${Math.round(m)}. Vale ver se o jogo está abrindo normal.`);
    }
  } catch (e) {}
}

// ---------- 3) Rascunho de resposta do suporte ----------
// 29/12: o pedido, os fatos do jogo, o contexto de quem mandou e a conferência da resposta ficam em atende.js
// 15/12 (dono: "melhore as respostas do fale conosco"): as Novidades dos últimos 10 dias, lidas do site (novidades.json, que
// sai junto com cada versão) e guardadas por 15 minutos. Vão na sugestão automática e na que o administrador pede.
let NOVS = { em: 0, l: [] };
async function novidadesSite() {
  if (Date.now() - NOVS.em < 15 * 60000) return NOVS.l;
  try {
    const r = await fetch('https://dominomanauara.com.br/novidades.json', { cf: { cacheTtl: 600 } });
    const j = r.ok ? await r.json() : null, lim = Date.now() - 10 * DIA_MS, l = [];
    for (const n of (j && j.versoes) || []) {
      const [d, m, a] = String(n.data || '').split('/').map(Number); if (!a || Date.UTC(a, m - 1, d) + 86400000 < lim) continue;
      for (const it of n.itens || []) if (l.length < 40) l.push(String(it).slice(0, 240));
    }
    NOVS = { em: Date.now(), l };
  } catch (e) { NOVS.em = Date.now() - 10 * 60000; }   // tenta de novo em 5 minutos
  return NOVS.l;
}
const DIA_MS = 86400000;
// 15/12 (dono: "consegue escrever já nos campos de respostas?"): o administrador pede uma sugestão nova para uma mensagem do
// Fale com a gente (msg) ou para uma resposta do NPS (chave). Vai junto o que mudou no jogo nos últimos dias (as Novidades),
// para a resposta dizer "isso já mudou" quando for o caso. Nunca é enviada sozinha: só preenche o campo no painel.
export async function sugestaoDono(env, b) {
  if (!env.AI) return { erro: 'sem-ia' };
  let nov = (Array.isArray(b && b.novidades) ? b.novidades : []).slice(0, 40).map(x => String(x || '').replace(/[\u0000-\u001f]/g, ' ').slice(0, 240)).filter(Boolean);
  if (!nov.length) nov = await novidadesSite();
  try {
    if (b && b.msg != null) {
      const id = Number(b.msg); if (!Number.isInteger(id) || id <= 0) return { erro: 'dados' };
      const m = await um(env, 'SELECT tipo, texto, nome FROM mensagens WHERE id = ?', id); if (!m.texto) return { erro: 'nao-achei' };
      const ap = await um(env, 'SELECT aparelho FROM suporte WHERE msg = ? LIMIT 1', id);
      const { saida, modelo } = await sugerir(env, { id, aparelho: ap.aparelho, texto: m.texto, tipo: m.tipo, nome: m.nome, novidades: nov }); if (!saida) return { erro: 'ia' };
      await env.DB.prepare('DELETE FROM suporte_sugestao WHERE msg = ?').bind(id).run();
      await env.DB.prepare('INSERT INTO suporte_sugestao (msg, texto, modelo, em) VALUES (?, ?, ?, ?)').bind(id, saida, modelo, Date.now()).run();
      return { texto: saida };
    }
    if (b && /^[a-z0-9]{16,32}$/.test(String(b.chave || ''))) {
      const x = await um(env, 'SELECT nota, socio, aparelho FROM nps WHERE chave = ?', b.chave); if (x.nota == null) return { erro: 'nao-achei' };
      const texto = String(b.texto || '').replace(/[\u0000-\u0009\u000b-\u001f]/g, ' ').slice(0, 1500);
      const ctx = (x.aparelho ? await contextoPessoa(env, x.aparelho, b.nome, 0) : (x.socio ? 'É SÓCIO.' : 'NÃO tem plano.')) + `\nEsta mensagem é a resposta dela na pesquisa de satisfação: nota ${x.nota} de 0 a 10. Não cite a nota.`;
      const { saida } = await escrever(env, { texto, tipo: 'pesquisa', nome: primeiroNome(b.nome), ctx, nov: novidadesUteis(nov, texto) }); if (!saida) return { erro: 'ia' };
      return { texto: saida };
    }
  } catch (e) { return { erro: 'banco' }; }
  return { erro: 'dados' };
}
export async function sugerirResposta(env, msg, aparelho, texto, tipo, nome) {
  if (!msg) return;
  try {
    const ja = await um(env, 'SELECT msg FROM suporte_sugestao WHERE msg = ?', msg); if (ja && ja.msg) return;
    const { saida, modelo } = await sugerir(env, { id: msg, aparelho, texto, tipo, nome, novidades: await novidadesSite() });
    if (!saida) return;
    await env.DB.prepare('INSERT OR IGNORE INTO suporte_sugestao (msg, texto, modelo, em) VALUES (?, ?, ?, ?)').bind(msg, saida, modelo, Date.now()).run();
  } catch (e) {}
}
