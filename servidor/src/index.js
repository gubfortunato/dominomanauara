// Servidor do Dominó Manauara (Cloudflare Workers + D1 + Durable Objects).
// Caixa de mensagens "Fale com a gente", lembretes para jogar (Web Push), painel do dono e mesa online por convite.
import { enviarPush } from './webpush.js';
import { Mesa, chavePessoa, outraMesaDe, liberarEm } from './mesa.js';
import { ligarPlano, pagar, pedido, plano, trazerPlano, irmaoVer, irmaoTrazer, mesmoApelido, webhook, donoPagamentos, donoDevolver, donoAssinaturas, auditarAssinaturas, cobrancaFalhou, manterChaveAsaas, donoCortesia, donoPresenteBuscar, donoPresentear, donoPresenteTirar, guardarProgresso, verProgresso, donoApoiadores, cancelarAssinatura, precos, reajustesPendentes, contaDe, novoCodigo, resumoWidget } from './pagamentos.js';
import { avisosCaminho } from './caminho.js';   // 31/12: os 6 dias do sócio novo
import { amigo } from './amigo.js';   // 31/12: Traga um amigo
import { natal, avisosNatal, publicoNatal, donoNatal, donoNatalPausar, PRESENTE_SQL } from './natal.js';   // 21/12: presente de fim de ano
import { atuais, imagem, contar, donoLista, donoImagem, donoSalvar, donoApagar } from './patrocinadores.js';
import { avisarDono } from './pessoa.js';
import { anotarFalha, limparFalhas } from './falhas.js';   // 25/12
import { irPerto, fazPerto, saudePerto } from './perto.js';   // 25/12
import * as fotos from './fotos.js';
import * as turmas from './turmas.js';
import { avisosCarnaval } from './carnaval.js';
import * as offline from './offline.js';
import * as vivo from './vivo.js';
import * as presenca from './presenca.js';
import { nomeOfensivo } from './motor.js';   // 24/12
import { completarPagadores } from './pessoas.js';   // 22/12: quem pagou cada pedido antigo (contar sócios por pessoa)
import { anotarFunil } from './funil.js';   // 02/12: o caminho de entrada, sem saber quem
import { anotarMesa, donoNumeros, limparNumeros, donoCrescimento, donoRitmo } from './numeros.js';
import * as rk from './ranking.js';
import * as campeoes from './campeoes.js';   // 24/11: Galeria dos Campeões e Hall da Fama
import { avisosDicas } from './dicas.js';   // 25/11: a dica da semana (sexta de manhã)
import * as rede from './rede.js';   // 23/12: amigos, cartão do jogador e chamados
import { naoJuntos } from './rede.js';   // 24/12: pelo nome: em mesaRapida, 'rede' é a marca da rede de internet
import * as duelos from './duelos.js';   // 25/11: Duelo entre sócios
import { bloqueado, bloqueioPorBurla, donoJogadores, donoBloquear, donoDesbloquear, limparVistos, apelidoBarrado, donoApelido, exigeApp, appAberto, anotarRitmo, donoRobos, pegaPeloApelido, donoApelidos } from './bloqueio.js';
import { donoPapo, donoPapoApagar } from './papo.js';
import { limitesValem, limitesAgora, happyHour, temPlano, usoDoDia, somarUso, LIMITE, tipoRapida, limiteRapida, marcaRede, aparelhoDesde, limiteHerdado, limiteDoIrmao, donoBurlas, donoParados, bonusConfig, salRede } from './planos.js';
import { limitePessoa, donoVigiaTirar, donoVigiaVoltar, vigiados } from './pessoa.js';
import { donoQuarta, quartaPlacar } from './quarta.js';   // 12/11: Quarta dos Amigos (13/11: e as Duplas da Quarta)
import { anotarSuporte, suporteDoAparelho, suporteLido, donoResponder, juntarSuporte } from './suporte.js';   // 12/11: conversa com o suporte
import { relatorioDiario, donoRelatorio, alertas, sugerirResposta, sugestaoDono } from './gestor.js';
import { donoRobo, donoRoboVoltar } from './robo.js';   // 13/11: robô que treina toda noite
import { segundaPlacar } from './segunda.js';
import { intervaloPlacar } from './intervalo.js';
import { hhPlacar } from './hh.js';   // 16/12
import { quintaValendo, quintaPlacar } from './quinta.js';
import { npsVisto, npsNota, npsQuestionario, npsPainel, npsCsv, npsTratar, npsResponder } from './nps.js';   // 08/12: NPS   // 08/12: Quinta das Duplas   // 01/12: Intervalo da Facul
import { sabadoPlacar, avisosSabado, temaDoSabado } from './sabado.js';   // 17/11: Sábado dos Torneios   // 17/11: Placar da Segunda (Segunda é de Lei)
import { sextaPlacar } from './sexta.js';   // 13/11: Placar da Sexta   // 13/11: relatório do dia, alertas e rascunho de resposta
import { travaCodigo, anotarCodigoErrado, limparCodigos } from './codigos.js';
import { saudeVoz, donoPapoVoz, limparVozesDenunciadas } from './voz.js';
import { copaInfo, apurarCopa, avisosAgendados, copaAgora } from './copa.js';   // 10/11: Copa dos Sócios, Sexta da Calçada e tempo de casa
export { Mesa };

const SITE = 'https://dominomanauara.com.br';
const TIPOS = ['problema', 'ideia', 'elogio', 'outro'];
const INTERESSES = { banner: 'Banner no início', mesa: 'Mesa com a marca', fim: 'Fim de partida', naosei: 'Ainda não sei' };
const STATUS = ['novo', 'lido', 'resolvido'];
const LIMITE_POR_HORA = 6;
// 15/12 (auditoria de segurança): o NPS por internet. A nota fica no banco (10 por dia); o "visto" e o questionário, na memória (40 por hora)
const NPS_POR_DIA = 10, NPS_RITMO = { h: 0, m: new Map() };
function npsRitmoOk(marca) {
  const h = Math.floor(Date.now() / 3600000); if (NPS_RITMO.h !== h) { NPS_RITMO.h = h; NPS_RITMO.m.clear(); }
  const n = (NPS_RITMO.m.get(marca) || 0) + 1; NPS_RITMO.m.set(marca, n); return n <= 40;
}
const MESAS_POR_HORA = 20;

// 28/10: as listas iguais para todos (mesas ao vivo, mesa rápida) ficam alguns segundos guardadas no próprio Worker:
// a pergunta de cada celular não acorda a fila. No teste local, CACHE_LISTA_MS (ou CACHE_VIVO_MS) muda o tempo.
const LISTAS = new Map();
// 24/12 (dono: "mostrar as mesas offline iguais às online"): quem está jogando offline agora: quantos e, de até 12, o apelido, o avatar, a
// mesa e o placar (o que o app já avisa a cada minuto). Menor de 18, quem não tem cadastro e quem precisa trocar o apelido: só na conta.
// Lido no máximo uma vez a cada 30 s; se o banco falhar, a lista das mesas vai sem ele
let FORA = { t: 0, v: null };
// 21h23 (dono: o número não batia com a lista "No app agora"): app = todos com o app aberto, a mesma conta da lista. ja: lê na hora (administrador)
async function jogandoFora(env, ja) {
  if (!ja && Date.now() - FORA.t < 30000) return FORA.v;
  FORA.t = Date.now();
  try {
    const todos = (await env.DB.prepare(`SELECT p.tela, p.modo, (p.aparelho LIKE 'teste-%') AS te, p.nome, p.av, p.menor, p.detalhe, (SELECT 1 FROM apelidos_trocar t WHERE t.aparelho = p.aparelho) AS oc, (SELECT 1 FROM bloqueios b WHERE b.aparelho = p.aparelho) AS bl
      FROM presenca p WHERE p.visto_em > ? AND p.aparelho NOT LIKE 'teste-publicacao-%' ORDER BY p.visto_em DESC LIMIT 1000`).bind(Date.now() - 120000).all()).results || [];
    const l = todos.filter(x => x.tela === 'game' && x.modo === 'off' && !x.te);
    FORA.v = { app: todos.length, n: l.length, mesas: l.filter(x => !x.menor && x.nome && !x.oc && !x.bl && !nomeOfensivo(x.nome)).slice(0, 12).map(x => {
      const m = String(x.detalhe || '').match(/^(?:(.{1,40}) · )?(\d{1,4}) × (\d{1,4})$/);
      return { nome: x.nome, av: x.av && x.av !== 'foto' ? x.av : null, mesa: m && m[1] || null, placar: m ? [Number(m[2]), Number(m[3])] : [0, 0] };
    }) };
  } catch (e) { FORA.v = null; }
  return FORA.v;
}
async function daFila(env, caminho) {
  const f = Number(env.TEMPO_FATOR) || 1;
  const ms = env.CACHE_LISTA_MS != null ? Number(env.CACHE_LISTA_MS) : env.CACHE_VIVO_MS != null ? Number(env.CACHE_VIVO_MS) : f < 1 ? 0 : 8000;
  const agora = Date.now(), c = LISTAS.get(caminho);
  if (c && agora - c.t < ms) return c.v;
  const v = await (await env.MESA.get(env.MESA.idFromName('fila')).fetch('https://mesa' + caminho)).json();
  LISTAS.set(caminho, { t: agora, v });
  return v;
}
const origemOk = origin => origin === SITE || /^http:\/\/localhost(:\d+)?$/.test(origin || '');
function cors(origin) {
  const ok = origemOk(origin);
  return {
    'Access-Control-Allow-Origin': ok ? origin : SITE,
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'content-type, x-admin-key',
    'Access-Control-Max-Age': '86400',
    'Vary': 'Origin'
  };
}
function json(data, status, origin) {
  return new Response(JSON.stringify(data), {
    status: status || 200,
    headers: Object.assign({ 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }, cors(origin))
  });
}
async function sha256(txt) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(txt));
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}
// Texto limpo: sem caracteres de controle, espaços normais, tamanho máximo.
function limpa(v, max) {
  return String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').replace(/[ \t]+/g, ' ').trim().slice(0, max);
}
// 10/11 (revisão de segurança): a chave do dono pode ser trocada pela própria Área do administrador. O app manda só o
// resumo (SHA-256) da chave nova e o "cofre" (a chave nova cifrada com a senha nova, que nunca sai do celular); os dois
// ficam no banco e passam a valer no lugar do ADMIN_HASH do código. Cada Worker lembra o resumo por 30 segundos.
let DONO_HASH = null;
async function hashDono(env) {
  const agora = Date.now();
  if (DONO_HASH && agora - DONO_HASH.t < 30000) return DONO_HASH.h;
  try {
    const r = await env.DB.prepare('SELECT hash FROM dono_cofre WHERE id = 1').first();
    DONO_HASH = { h: (r && r.hash) || env.ADMIN_HASH || null, t: agora };
  } catch (e) {
    // banco fora do ar: fica com o último resumo lido; sem nenhum, ninguém entra (a chave antiga não volta a valer)
    if (!DONO_HASH) return null;
  }
  return DONO_HASH.h;
}
async function ehDono(req, env) {
  const k = req.headers.get('x-admin-key') || '';
  if (!k) return false;
  const alvo = await hashDono(env);
  return !!alvo && (await sha256(k)) === alvo;
}
const b64ok = (s, min, max) => typeof s === 'string' && s.length >= min && s.length <= max && /^[A-Za-z0-9+/]+={0,2}$/.test(s);
// GET /dono/cofre -> o cofre da chave do dono (público, como o que já fica no código do site; só abre com a senha)
async function donoCofre(env, origin) {
  let cofre = null;
  try { const r = await env.DB.prepare('SELECT cofre FROM dono_cofre WHERE id = 1').first(); if (r && r.cofre) cofre = JSON.parse(r.cofre); } catch (e) {}
  return json({ cofre }, 200, origin);
}
// POST /dono/cofre {hash, cofre: {it, salt, iv, data}} com a chave atual -> a chave nova passa a valer na hora
async function donoCofreTrocar(req, env, origin) {
  if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const hash = String((b && b.hash) || ''), c = (b && b.cofre) || {};
  if (!/^[0-9a-f]{64}$/.test(hash)) return json({ erro: 'hash' }, 400, origin);
  if (!(Number.isInteger(c.it) && c.it >= 600000 && c.it <= 5000000) || !b64ok(c.salt, 22, 24) || !b64ok(c.iv, 16, 16) || !b64ok(c.data, 40, 4000))
    return json({ erro: 'cofre' }, 400, origin);
  if (hash === (await hashDono(env))) return json({ erro: 'mesma-chave' }, 400, origin);
  await env.DB.prepare(`INSERT INTO dono_cofre (id, hash, cofre, trocado_em) VALUES (1, ?, ?, ?)
    ON CONFLICT (id) DO UPDATE SET hash = excluded.hash, cofre = excluded.cofre, trocado_em = excluded.trocado_em`)
    .bind(hash, JSON.stringify({ it: c.it, salt: c.salt, iv: c.iv, data: c.data }), Date.now()).run();
  DONO_HASH = { h: hash, t: Date.now() };
  return json({ ok: true }, 200, origin);
}

// Limite contra spam: por endereço de rede, sem guardar o endereço (só um resumo que muda todo dia).
async function marcaDoDia(req, env) {
  const ip = req.headers.get('cf-connecting-ip') || 'sem-ip';
  const dia = new Date().toISOString().slice(0, 10);
  return (await sha256(ip + '|' + dia + '|' + salRede(env, dia))).slice(0, 24);   // 10/11: tempero secreto a partir de 11/11
}

// ---- Mesa online: cria uma mesa com código de 5 números (cada mesa é um Durable Object) ----
async function novaMesa(req, env, origin) {
  let b;
  try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  if (await bloqueado(env, b && b.id)) return json({ erro: 'bloqueado', burla: (await bloqueioPorBurla(env, b.id)) || undefined }, 403, origin);   // 26/11: por burla, o app convida para ser sócio
  if (await pegaPeloApelido(env, b && b.id, b && b.nome)) return json({ erro: 'bloqueado' }, 403, origin);   // 11/11: voltou com outro aparelho
  if (await apelidoBarrado(env, b && b.id, b && b.nome)) return json({ erro: 'apelido' }, 403, origin);   // 3.41
  // 3.41: só pelo app aberto (robôs de fora não passam)
  if (exigeApp(env) && (!origemOk(origin) || !(await appAberto(env, b && b.id)))) { await anotarRitmo(env, b && b.id, { semApp: 1 }); return json({ erro: 'app' }, 403, origin); }
  const marca = await marcaDoDia(req, env);
  const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM mesas_criadas WHERE marca = ? AND criado_em > ?').bind(marca, Date.now() - 3600000).first();
  if (r && r.n >= MESAS_POR_HORA) return json({ erro: 'muitas' }, 429, origin);
  // planos (28/10): quem não é sócio cria 1 mesa com os amigos por dia (e precisa ter a partida do dia para jogar)
  let uso = null, apoia = false, outrosP = 0;
  const rede = await marcaRede(req.headers.get('cf-connecting-ip'), env);
  // 24/11: uma mesa por vez (quem cria a mesa já senta nela)
  { const pe = await chavePessoa(b && b.nome, rede), outra = await outraMesaDe(env, b && b.id, pe, '');
    if (outra) {
      if (b && b.trocar && String(b.trocar) === outra.codigo) await liberarEm(env, outra.codigo, b.id, pe);
      else return json({ erro: 'outra-mesa', mesa: outra.codigo, publica: outra.publica, mesmo: outra.mesmo }, 409, origin);
    } }
  // 04/11 (dono): mesa de desafio entre Turmas (botão Desafiar): só vale com o Desafio aberto e quem cria numa Turma.
  // Sem plano, não gasta a mesa nem a partida grátis do dia: até LIMITE.desafios partidas de desafio por dia.
  let vs = null;
  if (b && b.desafio && turmas.edicao(env).aberto) { try { vs = await turmas.nomeDaTurma(env, b.id); } catch (e) {} }
  if (limitesValem(env)) {
    apoia = await temPlano(env, b && b.id);
    const hh = happyHour(env);   // 17/11: no Happy Hour, quem não é sócio cria mesa e joga sem limite (nada conta)
    if (!apoia && vs && !hh) {
      uso = await usoDoDia(env, b && b.id);
      if ((uso.desafios || 0) >= LIMITE.desafios) return json({ erro: 'limite-desafio' }, 403, origin);
    } else if (!apoia && !hh && b && b.dupla) {
      // 08/12 (dono): a sala da dupla na mesa rápida (botão "Jogar em dupla", no início) não gasta a mesa com os amigos do dia;
      // vale o limite da mesa rápida, onde as partidas da dupla contam
      uso = await usoDoDia(env, b && b.id);
      if ((uso[tipoRapida(env)] || 0) >= limiteRapida(env)) return json({ erro: 'limite-rapida' }, 403, origin);
    } else if (!apoia && !hh) {
      uso = await usoDoDia(env, b && b.id);
      if (uso.mesas >= LIMITE.mesas) return json({ erro: 'limite-mesa' }, 403, origin);
      if (uso.partidas >= LIMITE.partidas) return json({ erro: 'limite-partida' }, 403, origin);
      // 12/11: o limite grátis é por pessoa (o mesmo apelido em outro aparelho da mesma rede, ou um apelido em vigia)
      const lp = await limitePessoa(env, { rede, tipo: 'partidas', aparelho: b && b.id, nome: b && b.nome, proprio: uso.partidas || 0, limite: LIMITE.partidas });
      if (lp.barrar) return json({ erro: 'limite-partida', pessoa: true, parecido: lp.via === 'parecido' || undefined }, 403, origin);
      if (lp.outros) { uso = Object.assign({}, uso, { partidas: (uso.partidas || 0) + lp.outros }); outrosP = lp.outros; }
      // aparelho novo na mesma rede de quem acabou de bater o limite (apagou os dados do app): o limite continua
      if (!uso.partidas && !uso.mesas && await limiteHerdado(env, rede, 'partidas', b && b.id, b && b.nome)) return json({ erro: 'limite-partida' }, 403, origin);   // 10/11: rede ou apelido
      if (await limiteDoIrmao(env, 'partidas', b && b.id, b && b.nome)) return json({ erro: 'limite-partida' }, 403, origin);   // 10/11 (desligado)
    }
  }
  if (!uso && b && b.id) await aparelhoDesde(env, b.id);
  for (let k = 0; k < 8; k++) {
    const codigo = String(10000 + Math.floor(Math.random() * 90000));
    const stub = env.MESA.get(env.MESA.idFromName(codigo), { locationHint: 'enam' });   // 25/12: a mesa nasce no leste dos EUA (o mais perto do Brasil que existe), de onde quer que o pedido seja atendido
    const res = await stub.fetch('https://mesa/criar', { method: 'POST', body: JSON.stringify({ id: b.id, nome: b.nome, av: b.av, nv: b.nv, codigo, uso, apoiador: apoia, desafio: vs, outros: outrosP, paraDupla: b && b.dupla && !vs ? (b.dupla === 'quinta' ? 'quinta' : true) : undefined }) });
    if (res.status === 201) {
      try { await env.DB.prepare('INSERT INTO mesas_criadas (marca, criado_em) VALUES (?, ?)').bind(marca, Date.now()).run(); } catch (e) {}   // limite do banco: a mesa vale assim mesmo
      if (!/^teste-/.test(String((b && b.id) || ''))) await anotarMesa(env, 'amigos');   // 29/12
      if (uso && !vs && !(b && b.dupla)) await somarUso(env, b.id, 'mesas');   // 08/12: a sala da dupla não conta
      return json({ codigo }, 201, origin);
    }
    if (res.status === 400) return json({ erro: 'dados' }, 400, origin);
  }
  return json({ erro: 'tente-de-novo' }, 503, origin);
}
// ---- Mesa rápida: a fila junta quem quer jogar com qualquer um (e cria mesa pública quando precisa) ----
async function mesaRapida(req, env, origin) {
  let b;
  try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  if (await bloqueado(env, b && b.id)) return json({ erro: 'bloqueado', burla: (await bloqueioPorBurla(env, b.id)) || undefined }, 403, origin);   // 26/11
  if (await pegaPeloApelido(env, b && b.id, b && b.nome)) return json({ erro: 'bloqueado' }, 403, origin);   // 11/11: voltou com outro aparelho
  if (await apelidoBarrado(env, b && b.id, b && b.nome)) return json({ erro: 'apelido' }, 403, origin);   // 3.41
  { const ate = await rk.travaAbandono(env, b && b.id); if (ate) return json({ erro: 'abandonos', ate, porDia: rk.ABANDONO.porDia }, 403, origin); }   // 10/11: quem abandona partidas
  // 3.41: só pelo app aberto (robôs de fora não passam)
  if (exigeApp(env) && (!origemOk(origin) || !(await appAberto(env, b && b.id)))) { await anotarRitmo(env, b && b.id, { semApp: 1 }); return json({ erro: 'app' }, 403, origin); }
  const marca = await marcaDoDia(req, env);
  const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM mesas_criadas WHERE marca = ? AND criado_em > ?').bind(marca, Date.now() - 3600000).first();
  if (r && r.n >= MESAS_POR_HORA) return json({ erro: 'muitas' }, 429, origin);
  // planos (28/10; 03/11: 1 em vez de 5): sem plano, 1 partida completa por dia na mesa rápida (o limite é do aparelho: trocar de apelido
  // não muda nada; aparelho novo na mesma rede de quem acabou de bater o limite fica com o limite também)
  const rede = await marcaRede(req.headers.get('cf-connecting-ip'), env);
  // 08/12 (dono): dupla na mesa rápida. Quem criou a mesa com os amigos chama: a sala diz quem é o parceiro, quem chamou sai
  // de lá (trocar) e abre uma mesa rápida nova com a cadeira da frente guardada para o parceiro; depois a sala avisa o parceiro
  let duplaCom = null, duplaSala = null, duplaPess = null;
  if (b && /^\d{5}$/.test(String(b.duplaSala || ''))) {
    duplaSala = String(b.duplaSala);
    const rp = await env.MESA.get(env.MESA.idFromName(duplaSala)).fetch('https://mesa/dupla-parceiro', { method: 'POST', body: JSON.stringify({ id: b.id }) });
    const jp = await rp.json().catch(() => ({}));
    if (!rp.ok || !jp.id) return json({ erro: jp.erro || 'dupla' }, 409, origin);
    duplaCom = jp.id; duplaPess = Array.isArray(jp.pess) ? jp.pess : null; b.nova = 1; b.agora = undefined; b.trocar = duplaSala;
  }
  // 24/11 (dono, print do papo: "tava jogando em duas mesas"): uma mesa por vez. Sentado e conectado em outra mesa: o app
  // pergunta se volta para ela ou sai de lá (trocar = o número da mesa de lá)
  { const pe = await chavePessoa(b && b.nome, rede), outra = await outraMesaDe(env, b && b.id, pe, '');
    if (outra) {
      if (b && b.trocar && String(b.trocar) === outra.codigo) await liberarEm(env, outra.codigo, b.id, pe);
      else return json({ erro: 'outra-mesa', mesa: outra.codigo, publica: outra.publica, mesmo: outra.mesmo }, 409, origin);
    } }
  if (limitesAgora(env) && !(await temPlano(env, b && b.id))) {   // 17/11: fora do Happy Hour
    const uso = await usoDoDia(env, b && b.id);
    const tr = tipoRapida(env), lr = limiteRapida(env);   // 01/12: no Intervalo da Facul, as partidas à parte (5 desde 15/12)
    if ((uso[tr] || 0) >= lr) return json({ erro: 'limite-rapida', limite: lr }, 403, origin);
    { const lp = await limitePessoa(env, { rede, tipo: tr, aparelho: b && b.id, nome: b && b.nome, proprio: uso[tr] || 0, limite: lr });   // 12/11: por pessoa
      if (lp.barrar) return json({ erro: 'limite-rapida', limite: lr, pessoa: true, parecido: lp.via === 'parecido' || undefined }, 403, origin); }
    if (!uso[tr] && await limiteHerdado(env, rede, tr, b && b.id, b && b.nome)) return json({ erro: 'limite-rapida', limite: lr }, 403, origin);   // 10/11: rede ou apelido
    if (await limiteDoIrmao(env, tr, b && b.id, b && b.nome)) return json({ erro: 'limite-rapida', limite: lr }, 403, origin);   // 10/11 (desligado): outro aparelho com o mesmo apelido
  } else if (b && b.id) await aparelhoDesde(env, b.id);
  let evita = []; try { evita = await naoJuntos(env, [b.id, duplaCom]); } catch (e) {}   // 24/12 (dono): quem bloqueou (ou foi bloqueado) não cai na mesma mesa; se a lista falhar, a mesa sai assim mesmo
  if (/^teste-publicacao-/.test(String(b.id || ''))) return json({ ok: true, teste: true }, 200, origin);   // 25/12: o teste da publicação passa por tudo e para aqui (não senta em mesa de ninguém)
  const res = await env.MESA.get(env.MESA.idFromName('fila')).fetch('https://mesa/fila', { method: 'POST',
    body: JSON.stringify({ evita: evita.length ? evita : undefined, id: b.id, nome: b.nome, av: b.av, bairro: b.bairro, nv: b.nv, agora: b && b.agora ? 1 : undefined, nova: b && b.nova ? 1 : undefined,
      duplaCom: duplaCom || undefined, duplaPess: duplaPess || undefined, dupla: /^\d{5}$/.test(String((b && b.dupla) || '')) ? String(b.dupla) : undefined }) });   // 25/11: jogar agora; 01/12: mesa nova; 08/12: dupla
  const j = await res.json().catch(() => ({}));
  if (duplaCom && /^\d{5}$/.test(String(j.codigo || ''))) {   // 08/12: a sala avisa o parceiro
    try { await env.MESA.get(env.MESA.idFromName(duplaSala)).fetch('https://mesa/dupla-avisar', { method: 'POST', body: JSON.stringify({ id: duplaCom, codigo: j.codigo, de: b.nome }) }); } catch (e) {}
  }
  if (res.status === 201) { try { await env.DB.prepare('INSERT INTO mesas_criadas (marca, criado_em) VALUES (?, ?)').bind(marca, Date.now()).run(); } catch (e) {} await anotarMesa(env, 'rapida'); }   // 29/12
  return json(j, res.status === 201 ? 200 : res.status, origin);
}
async function rotaMesa(req, env, origin, codigo, ws) {
  const stub = env.MESA.get(env.MESA.idFromName(codigo));
  // 10/11: quem errou muitos números de mesa na última hora fica sem buscar, sem entrar em mesa nova e sem assistir por
  // número (codigos.js). Quem já está na mesa (sentado, na fila ou com o robô no lugar) continua voltando normalmente.
  const tc = await travaCodigo(env, req.headers.get('cf-connecting-ip'));
  if (ws) {
    if ((req.headers.get('upgrade') || '').toLowerCase() !== 'websocket') return json({ erro: 'ws' }, 426, origin);
    if ((origin || exigeApp(env)) && !origemOk(origin)) return new Response('origem', { status: 403 });   // 3.41: sem o app (sem origem), não entra
    // 28/10: a mesa recebe só o resumo da rede (para o limite de quem apaga os dados do app), nunca o endereço
    const hd = new Headers(req.headers); hd.set('x-rede', (await marcaRede(req.headers.get('cf-connecting-ip'), env)) || ''); hd.delete('cf-connecting-ip');
    hd.set('x-cod', tc.marca ? tc.marca + ':' + codigo : '');   // 10/11: a mesa anota o número errado, se ela não existir mais
    hd.set('x-trava', tc.travado ? '1' : '');   // 10/11: a mesa só deixa voltar quem já está nela
    return stub.fetch(new Request(req, { headers: hd }));
  }
  if (tc.travado) {
    const id = new URL(req.url).searchParams.get('id') || '';
    if (/^[a-z0-9-]{8,40}$/i.test(id)) { const j = await (await stub.fetch('https://mesa/info?id=' + encodeURIComponent(id))).json(); if (j && j.existe && j.meu) return json(j, 200, origin); }
    return json({ erro: 'muitos-codigos' }, 429, origin);
  }
  const r = await stub.fetch('https://mesa/info');
  const j = await r.json();
  if (!j || !j.existe) await anotarCodigoErrado(env, tc.marca, codigo);
  return json(j, 200, origin);
}

// ---- Anuncie no jogo: formulário de quem quer patrocinar (cai na caixa do dono como "patrocinio") ----
async function receberPatrocinio(req, env, origin, ctx) {
  let b;
  try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const empresa = limpa(b.empresa, 60), nome = limpa(b.nome, 40), cidade = limpa(b.cidade, 40), ramo = limpa(b.ramo, 60);
  const zap = limpa(b.whatsapp, 24), dig = zap.replace(/\D/g, ''), email = limpa(b.email, 80), msg = limpa(b.mensagem, 600);
  const emailOk = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email);
  if (empresa.length < 2 || nome.length < 2) return json({ erro: 'dados' }, 400, origin);
  if ((dig.length < 10 || dig.length > 13) && !emailOk) return json({ erro: 'contato' }, 400, origin);
  if (b.aceite !== true) return json({ erro: 'aceite' }, 400, origin);
  const interesses = (Array.isArray(b.interesse) ? b.interesse : []).filter(x => INTERESSES[x]).slice(0, 4).map(x => INTERESSES[x]);
  const marca = await marcaDoDia(req, env);
  const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM mensagens WHERE marca = ? AND criado_em > ?').bind(marca, Date.now() - 3600000).first();
  if (r && r.n >= LIMITE_POR_HORA) return json({ erro: 'muitas' }, 429, origin);
  const texto = [`Empresa: ${empresa}`, ramo && `Ramo: ${ramo}`, cidade && `Cidade: ${cidade}`, interesses.length && `Interesse: ${interesses.join(', ')}`,
    dig.length >= 10 && `WhatsApp: ${zap}`, emailOk && `E-mail: ${email}`, msg && `Mensagem: ${msg}`].filter(Boolean).join('\n');
  await env.DB.prepare(
    'INSERT INTO mensagens (criado_em, tipo, texto, nome, contato, versao, aparelho, marca, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'
  ).bind(Date.now(), 'patrocinio', texto, nome, dig.length >= 10 ? zap : email, limpa(b.versao, 12), limpa(b.aparelho, 80), marca, 'novo').run();
  // 21/12 (dono: "preciso aumentar essa receita"): o celular do dono apita na hora: quem responde logo fecha mais
  try { const p = avisarDono(env, `anuncie:${marca}:${Math.floor(Date.now() / 600000)}`, 'Uma empresa quer anunciar', `${empresa}${ramo ? ` (${ramo})` : ''}. O contato está na Área do administrador, em Mensagens.`, '/?abrir=dono'); if (ctx) ctx.waitUntil(p.catch(() => {})); else await p; } catch (e) {}
  return json({ ok: true }, 201, origin);
}

async function receberMensagem(req, env, origin, ctx) {
  let b;
  try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const texto = limpa(b.texto, 1000);
  if (texto.length < 3) return json({ erro: 'texto-curto' }, 400, origin);
  const tipo = TIPOS.includes(b.tipo) ? b.tipo : 'outro';
  const marca = await marcaDoDia(req, env);
  const desde = Date.now() - 60 * 60 * 1000;
  const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM mensagens WHERE marca = ? AND criado_em > ?').bind(marca, desde).first();
  if (r && r.n >= LIMITE_POR_HORA) return json({ erro: 'muitas' }, 429, origin);
  const ins = await env.DB.prepare(
    'INSERT INTO mensagens (criado_em, tipo, texto, nome, contato, versao, aparelho, marca, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'
  ).bind(Date.now(), tipo, texto, limpa(b.nome, 20), limpa(b.contato, 60), limpa(b.versao, 12), limpa(b.aparelho, 80), marca, 'novo').run();
  // 12/11: o app novo manda o código do aparelho: a mensagem entra na conversa e a resposta do dono volta para o app
  try { if (b.id) await anotarSuporte(env, ins && ins.meta && ins.meta.last_row_id, String(b.id), texto); } catch (e) {}
  // 13/11: a IA já deixa uma sugestão de resposta para o dono conferir no painel (nunca vai sozinha)
  try { const mid = ins && ins.meta && ins.meta.last_row_id; if (b.id && mid && ctx) ctx.waitUntil(sugerirResposta(env, mid, String(b.id), texto, tipo, limpa(b.nome, 20))); } catch (e) {}
  return json({ ok: true }, 201, origin);
}

async function listarMensagens(req, env, origin, url) {
  if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
  const filtro = url.searchParams.get('status');
  const CAMPOS = 'SELECT id, criado_em, tipo, texto, nome, contato, versao, aparelho, status FROM mensagens';
  const q = filtro === 'patrocinio'
    ? env.DB.prepare(`${CAMPOS} WHERE tipo = 'patrocinio' AND status != 'apagado' ORDER BY criado_em DESC LIMIT 200`)
    : filtro && STATUS.includes(filtro)
    ? env.DB.prepare(`${CAMPOS} WHERE status = ? ORDER BY criado_em DESC LIMIT 200`).bind(filtro)
    : env.DB.prepare(`${CAMPOS} WHERE status != 'apagado' ORDER BY criado_em DESC LIMIT 200`);
  const { results } = await q.all();
  const lista = await juntarSuporte(env, results || []);   // 12/11: respostas já dadas e o contexto do aparelho
  const novas = await env.DB.prepare("SELECT COUNT(*) AS n FROM mensagens WHERE status = 'novo'").first();
  const patro = await env.DB.prepare("SELECT COUNT(*) AS n FROM mensagens WHERE status = 'novo' AND tipo = 'patrocinio'").first();
  return json({ mensagens: lista, novas: (novas && novas.n) || 0, patrocinios: (patro && patro.n) || 0 }, 200, origin);
}

// ---- Lembretes para jogar (Web Push) ----
const LEMBRETES = [
  { titulo: 'A mesa tá montada', texto: 'A turma do bairro tá te esperando para uma partida.' },
  { titulo: 'Tá de bubuia?', texto: 'Então vem pra uma partidinha de dominó. A turma tá esperando.' },
  { titulo: 'Tá brocado?', texto: 'Pega um X‑caboquinho e vem pra mesa. A turma tá esperando.' },
  { titulo: 'A turma mandou avisar', texto: 'Disseram que hoje ninguém ganha deles. Vai deixar?' },
  { titulo: 'Dominó antes da janta?', texto: 'Uma partidinha rápida, do jeito da calçada.' },
  { titulo: 'Cadê você?', texto: 'A turma já embaralhou as pedras. Só falta você na mesa.' },
  { titulo: 'Hoje tem galo?', texto: 'Faz tempo que você não aplica um galo. A mesa tá esperando.' },
  { titulo: 'Partida rápida', texto: 'Cinco minutinhos de dominó para relaxar. A mesa é sua.' },
  { titulo: 'A turma tá folgada', texto: 'Dizem que você correu da mesa. Mostra pra eles.' }
];
const DIA = 24 * 60 * 60 * 1000;
// 15/12 (auditoria de segurança): só os serviços de notificação dos celulares e navegadores (Google, Apple, Mozilla, Microsoft).
// Antes valia qualquer endereço https: alguém podia cadastrar milhares de endereços falsos e gastar os envios de cada rodada.
const PUSH_HOST = /^(fcm\.googleapis\.com|[a-z0-9-]+\.google\.com|web\.push\.apple\.com|[a-z0-9.-]+\.push\.apple\.com|updates\.push\.services\.mozilla\.com|[a-z0-9-]+\.notify\.windows\.com)$/;
const pushHostOk = e => { try { const u = new URL(e); return u.protocol === 'https:' && !u.port && PUSH_HOST.test(u.hostname); } catch (x) { return false; } };
const AVISOS_NOVOS_POR_HORA = 20;   // inscrições novas por internet (a mesma inscrição de novo não conta)
function validaInscricao(b) {
  const sub = b && b.sub, k = sub && sub.keys;
  if (!sub || typeof sub.endpoint !== 'string' || !/^https:\/\//.test(sub.endpoint) || sub.endpoint.length > 1000 || !pushHostOk(sub.endpoint)) return null;
  if (!k || typeof k.p256dh !== 'string' || typeof k.auth !== 'string' || k.p256dh.length > 200 || k.auth.length > 60) return null;
  return { endpoint: sub.endpoint, p256dh: k.p256dh, auth: k.auth };
}
async function avisosInscrever(req, env, origin) {
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const s = validaInscricao(b); if (!s) return json({ erro: 'inscricao' }, 400, origin);
  if (!(await env.DB.prepare('SELECT 1 AS x FROM avisos WHERE endpoint = ?').bind(s.endpoint).first())) {
    const marca = await marcaDoDia(req, env);
    const t = await env.DB.prepare("SELECT COUNT(*) AS n FROM tentativas WHERE marca = ? AND tipo = 'aviso' AND criado_em > ?").bind(marca, Date.now() - 3600000).first();
    if (t && t.n >= AVISOS_NOVOS_POR_HORA) return json({ erro: 'muitas' }, 429, origin);
    await env.DB.prepare("INSERT INTO tentativas (marca, tipo, criado_em) VALUES (?, 'aviso', ?)").bind(marca, Date.now()).run();
    if (Math.random() < .02) { try { await env.DB.prepare('DELETE FROM tentativas WHERE criado_em < ?').bind(Date.now() - 2 * 86400000).run(); } catch (e) {} }   // 15/12: a tabela não crescia sem parar
  }
  await env.DB.prepare(`INSERT INTO avisos (endpoint, p256dh, auth, aparelho, criado_em, ultimo_jogo) VALUES (?, ?, ?, ?, ?, ?)
    ON CONFLICT(endpoint) DO UPDATE SET p256dh = excluded.p256dh, auth = excluded.auth, aparelho = excluded.aparelho`)
    .bind(s.endpoint, s.p256dh, s.auth, limpa(b.aparelho, 80), Date.now(), Date.now()).run();
  // código do aparelho (o mesmo do plano): só para avisar quando o Plano Apoiador estiver acabando
  if (/^[a-z0-9-]{8,40}$/i.test(String(b.id || '')))
    await env.DB.prepare('INSERT INTO avisos_id (endpoint, aparelho) VALUES (?, ?) ON CONFLICT(endpoint) DO UPDATE SET aparelho = excluded.aparelho').bind(s.endpoint, String(b.id)).run();
  return json({ ok: true }, 201, origin);
}
async function avisosCancelar(req, env, origin) {
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  if (typeof (b && b.endpoint) !== 'string') return json({ erro: 'formato' }, 400, origin);
  await env.DB.prepare('DELETE FROM avisos WHERE endpoint = ?').bind(b.endpoint).run();
  await env.DB.prepare('DELETE FROM avisos_id WHERE endpoint = ?').bind(b.endpoint).run();
  return json({ ok: true }, 200, origin);
}
async function avisosJogou(req, env, origin) {
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  if (typeof (b && b.endpoint) !== 'string') return json({ erro: 'formato' }, 400, origin);
  await env.DB.prepare('UPDATE avisos SET ultimo_jogo = ? WHERE endpoint = ?').bind(Date.now(), b.endpoint).run();
  return json({ ok: true }, 200, origin);
}
// 3.41: caixa de notificações. Guarda a mensagem uma vez (a chave evita repetir o aviso do mesmo evento no mesmo dia)
// e devolve o número dela, que vai junto na notificação (o celular não mostra duas vezes a mesma na caixa).
async function guardarNaCaixa(env, chave, msg) {
  try {
    await env.DB.prepare('INSERT OR IGNORE INTO caixa (chave, titulo, texto, url, em) VALUES (?, ?, ?, ?, ?)')
      .bind(chave, String(msg.titulo || 'Dominó Manauara').slice(0, 80), String(msg.texto || '').slice(0, 500), String(msg.url || '/').slice(0, 120), Date.now()).run();
    const r = chave ? await env.DB.prepare('SELECT id FROM caixa WHERE chave = ?').bind(chave).first()
      : await env.DB.prepare('SELECT id FROM caixa ORDER BY id DESC LIMIT 1').first();
    return r ? r.id : null;
  } catch (e) { return null; }
}
// GET /caixa -> as mensagens dos últimos 30 dias (no máximo 30)
async function caixaLista(env, origin) {
  let lista = [];
  try { const { results } = await env.DB.prepare('SELECT id, titulo, texto, url, em FROM caixa WHERE em > ? ORDER BY id DESC LIMIT 30').bind(Date.now() - 30 * DIA).all(); lista = results || []; } catch (e) {}
  return json({ lista }, 200, origin);
}
// Manda para uma lista e limpa as inscrições que o navegador já desativou.
async function mandarPara(lista, msgDe, env) {
  let ok = 0, falhas = 0;
  for (const s of lista) {
    let st = 0;
    try { st = await enviarPush(s, msgDe(s), env); } catch (e) { st = 0; }
    // 3.41: escrita que falha (limite do dia do banco) não interrompe mais o envio para o resto da lista
    if (st === 404 || st === 410) {
      try { await env.DB.prepare('DELETE FROM avisos WHERE id = ?').bind(s.id).run(); await env.DB.prepare('DELETE FROM avisos_id WHERE endpoint = ?').bind(s.endpoint).run(); } catch (e) {}
    }
    if (st >= 200 && st < 300) {
      ok++;
      try { await env.DB.prepare('UPDATE avisos SET ultimo_envio = ?, envios = envios + 1 WHERE id = ?').bind(Date.now(), s.id).run(); } catch (e) {}
    } else falhas++;
  }
  return { ok, falhas };
}
// 18/11 (pedido do dono): lembretes por faixa, pelo tempo sem abrir o app (ou sem jogar, o que for mais recente).
// Esfriando (2 a 6 dias sem jogar): o lembrete de sempre, no máximo a cada 3 dias. Sumido (7 a 29 dias): um "sentimos sua
// falta" com o evento do dia, uma vez. Abandonou (30 a 90 dias): um último lembrete, uma vez. Depois disso, nada até a
// pessoa voltar; quando volta, as fases recomeçam. Nunca fala do Happy Hour (o aviso pode chegar num sócio).
const VOLTA = { esfriando: 2, sumido: 7, abandonou: 30, desiste: 90 };
// 03/12 (dono: "Publique", com a correção): os avisos de evento iam todo dia para todo mundo, e o "sentimos sua falta"
// esperava um dia sem aviso, que nunca chegava (saiu 1 vez, em 24/11); quem sumiu recebia ~35 avisos de evento. Agora os
// avisos para todos, sócios e não sócios saem só para quem abriu o app nos últimos 7 dias (pelo código do aparelho).
const ativoSQL = (col, agora) => `EXISTS (SELECT 1 FROM avisos_id i2 JOIN jogadores j2 ON j2.aparelho = i2.aparelho WHERE i2.endpoint = ${col} AND j2.ultimo >= ${Math.floor(agora - VOLTA.sumido * DIA)})`;
function msgSumido(env, agora) {
  const d = new Date(agora - 4 * 3600000), dow = d.getUTCDay(), dia = d.toISOString().slice(0, 10);
  let desafio = false; try { desafio = turmas.edicao(env).aberto; } catch (e) {}
  let sab = 'Fim de semana na calçada: a turma tá toda lá.';
  try { if (!copaAgora(agora).ativa) sab = `Hoje tem o ${temaDoSabado(dia).nome}, até as 17h.`; } catch (e) {}
  const semEvento = desafio ? 'Hoje às 21h tem a Hora do Desafio das Turmas.' : 'A turma do bairro tá te esperando.';
  const ev = ['Domingo é dia de dominó na calçada.', 'Hoje é Segunda é de Lei, das 20h às 23h.', 'Hoje tem Intervalo da Facul, das 20h às 23h.', 'Hoje é Quarta dos Amigos, das 20h às 23h.',
    semEvento, 'Hoje tem Sexta da Calçada, das 20h às 23h.', sab][dow];
  return { titulo: 'Sentimos sua falta na calçada!', texto: `${ev} A sua cadeira tá esperando.`, url: '/' };
}
const MSG_ABANDONOU = { titulo: 'A calçada tá com saudade', texto: 'Faz um mês que a turma não te vê por aqui. Tem mesa nova, torneio no sábado e muita partida rolando. Sua cadeira tá guardada.', url: '/' };
// 24/11 (dono: "Atualize os termos de privacidade"): o que ainda não tinha prazo passa a ter o prazo escrito na Privacidade.
// Placares dos eventos e Duplas da Quarta: 13 meses. Convites pelo link e conversa do suporte: 12 meses. Vigia de burla:
// 30 dias depois do fim (a que virou bloqueio fica enquanto ele durar; a com perdão do dono, até o fim do perdão).
async function faxinaPrivacidade(env) {
  const agora = Date.now(), DIA = 86400000, corte = new Date(agora - 400 * DIA - 4 * 3600000).toISOString().slice(0, 10);
  const q = async (sql, ...v) => { try { await env.DB.prepare(sql).bind(...v).run(); } catch (e) {} };
  for (const t of ['sexta_placar', 'segunda_placar', 'intervalo_placar', 'sabado_placar', 'sabado_campeao', 'quarta_duplas', 'quarta_jog', 'quinta_duplas', 'hh_placar']) await q(`DELETE FROM ${t} WHERE dia < ?`, corte);
  await q('DELETE FROM convites WHERE em < ?', agora - 365 * DIA); await q('DELETE FROM apelidos_hist WHERE em < ?', agora - 400 * DIA);   // 22/12: os apelidos que cada aparelho já usou, 13 meses
  await q('DELETE FROM natal_presente WHERE em < ?', agora - 365 * DIA); await q('DELETE FROM natal_convite WHERE em < ?', agora - 365 * DIA);   // 21/12
  await q('DELETE FROM suporte_sugestao WHERE em < ?', agora - 365 * DIA);
  await q('DELETE FROM suporte WHERE em < ?', agora - 365 * DIA);
  await q('DELETE FROM mensagens WHERE criado_em < ?', agora - 365 * DIA);
  await q('DELETE FROM apelidos_vigia WHERE ate < ? AND bloqueado IS NULL AND (perdao IS NULL OR perdao < ?)', agora - 30 * DIA, agora);
  await q('DELETE FROM vigia_tentativas WHERE em < ?', agora - 30 * DIA);
  await q('DELETE FROM campeoes WHERE em < ?', agora - 400 * DIA);   // 24/11: Hall da Fama, 13 meses
  await q('DELETE FROM turma_pedidos WHERE em < ?', agora - 30 * DIA);   // 25/11: pedidos para entrar numa Turma, 30 dias
  await q('DELETE FROM parados WHERE dia < ?', new Date(agora - 30 * DIA - 4 * 3600000).toISOString().slice(0, 10));   // 24/12: quem deixa o tempo acabar, 30 dias
  await q('DELETE FROM duelos WHERE em < ?', agora - 30 * DIA);   // 25/11: os desafios do Duelo entre sócios, 30 dias (o placar fica)
  await q('DELETE FROM progresso WHERE atualizado < ? AND aparelho NOT IN (SELECT aparelho FROM planos)', agora - 400 * DIA); await q('DELETE FROM progresso_codigos WHERE em < ? AND aparelho NOT IN (SELECT aparelho FROM progresso)', agora - 400 * DIA);   // 22/12: quem não é sócio, 13 meses sem jogar
  await q('DELETE FROM termos_aceite WHERE em < ?', agora - 1826 * DIA);   // 01/01/2027: o aceite dos Termos, 5 anos
  await q('DELETE FROM turma_fora WHERE em < ?', agora - 400 * DIA);   // 25/11: quem foi tirado de uma Turma, 13 meses
}
async function lembretesDoDia(env) {
  // faxina: registros do limite de mesas com mais de 2 dias
  try { await env.DB.prepare('DELETE FROM mesas_criadas WHERE criado_em < ?').bind(Date.now() - 2 * 86400000).run(); } catch (e) {}
  try { await env.DB.prepare('DELETE FROM avisos_ev WHERE em < ?').bind(Date.now() - 30 * 86400000).run(); } catch (e) {}   // 10/11
  await faxinaPrivacidade(env);   // 24/11: os prazos da página de Privacidade
  try { await rk.limparAbandonos(env); } catch (e) {}
  await limparCodigos(env);   // 10/11: números de mesa errados (mais de 2 horas)
  await limparVozesDenunciadas(env);   // 10/11: áudios denunciados (mais de 30 dias)
  if (!env.VAPID_PRIVATE_JWK || !env.VAPID_PUBLIC) return { ok: 0, falhas: 0, motivo: 'sem-chaves' };
  const agora = Date.now(), LIM = 15;
  try { await env.DB.prepare('DELETE FROM avisos_volta WHERE id NOT IN (SELECT id FROM avisos)').run(); } catch (e) {}
  // quando a pessoa sumiu: o mais recente entre a última partida (avisada pelo app) e a última vez que abriu o app
  const sumiu = 'MAX(COALESCE(a.ultimo_jogo, a.criado_em), COALESCE((SELECT MAX(j.ultimo) FROM avisos_id i JOIN jogadores j ON j.aparelho = i.aparelho WHERE i.endpoint = a.endpoint), 0))';   // 03/12: pelo avisos_id
  const fase = async (min, max, f, n) => {
    if (n <= 0) return [];
    try {
      return (await env.DB.prepare(`SELECT a.id, a.endpoint, a.p256dh, a.auth, ${sumiu} AS base FROM avisos a
        WHERE ${sumiu} < ? AND ${sumiu} >= ? AND COALESCE(a.ultimo_envio, 0) < ?
          AND NOT EXISTS (SELECT 1 FROM avisos_volta v WHERE v.id = a.id AND v.fase >= ? AND v.base >= ${sumiu} - 60000)
        ORDER BY ${sumiu} DESC LIMIT ?`).bind(agora - min * DIA, agora - max * DIA, agora - DIA, f, n).all()).results || [];
    } catch (e) { return []; }
  };
  const anota = async (l, f) => { for (const s of l) { try { await env.DB.prepare('INSERT OR REPLACE INTO avisos_volta (id, fase, base, em) VALUES (?, ?, ?, ?)').bind(s.id, f, s.base, agora).run(); } catch (e) {} } };
  const tot = { ok: 0, falhas: 0 }, soma = r => { tot.ok += r.ok; tot.falhas += r.falhas; };
  const l30 = await fase(VOLTA.abandonou, VOLTA.desiste, 30, LIM);
  if (l30.length) { soma(await mandarPara(l30, () => MSG_ABANDONOU, env)); await anota(l30, 30); }
  const l7 = await fase(VOLTA.sumido, VOLTA.abandonou, 7, LIM - l30.length);
  if (l7.length) { const m = msgSumido(env, agora); soma(await mandarPara(l7, () => m, env)); await anota(l7, 7); }
  // esfriando: o lembrete de sempre (sem jogar há 2 dias, no máximo a cada 3 dias), só enquanto não passou de 7 dias sumido
  const resto = LIM - l30.length - l7.length;
  if (resto > 0) {
    const { results } = await env.DB.prepare(`SELECT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a
      WHERE COALESCE(a.ultimo_jogo, a.criado_em) < ? AND COALESCE(a.ultimo_envio, 0) < ? AND ${sumiu} >= ?
      ORDER BY COALESCE(a.ultimo_envio, 0) LIMIT ?`).bind(agora - VOLTA.esfriando * DIA, agora - 3 * DIA, agora - VOLTA.sumido * DIA, resto).all();
    const dia = Math.floor(agora / DIA);
    soma(await mandarPara(results || [], s => Object.assign({ url: '/' }, LEMBRETES[(dia + s.id) % LEMBRETES.length]), env));
  }
  return tot;
}
// Avisos de evento: um aviso para todo mundo que ligou os lembretes (no máximo um por aparelho no dia), mesmo quem jogou
// ontem. 3.37.2: saem de manhã (9h, 10h e 11h em Manaus) e o que faltar sai no fim da tarde, junto com os lembretes.
//   datas especiais (24/10, aniversário de Manaus)
//   o primeiro dia do Desafio das Confrarias (1º/11)
//   toda segunda-feira, o Rei da Calçada: o Rei recebe "Você é o Rei" e os outros, "Tem Rei novo" (sem nome de ninguém)
// Plano grátis do Cloudflare: no máximo 50 envios para fora por rodada (somando os lembretes e o plano), por isso cada
// rodada manda poucos e a seguinte continua de onde parou.
const DATAS = {
  '2026-10-24': { titulo: 'Manaus faz 357 anos hoje!', texto: 'Parabéns, Manaus! Bora celebrar com uma partida de dominó.' }
};
export const EVENTO_POR_RODADA = { manha: 45, tarde: 15 };   // à tarde: + plano (até 8 + 6) + lembretes (15) + Asaas (1) = 45 de 50
const MANAUS_MS = 4 * 3600000;
const diaManaus = t => new Date(t - MANAUS_MS).toISOString().slice(0, 10);
const diaMesDe = t => { const d = new Date(t - MANAUS_MS); return String(d.getUTCDate()).padStart(2, '0') + '/' + String(d.getUTCMonth() + 1).padStart(2, '0'); };
export const AVISO_REI = { titulo: 'Você é o Rei da Calçada!', texto: 'Você foi o 1º da semana. A coroa fica no seu avatar na mesa online até domingo. Defenda a coroa na mesa.', url: '/?abrir=campeoes' };
// 16/12 (dono: "É rainha da calçada"): quem marcou Feminino no perfil recebe o aviso no feminino, e o aviso para os outros também
export const AVISO_RAINHA = { titulo: 'Você é a Rainha da Calçada!', texto: 'Você foi a 1ª da semana. A coroa fica no seu avatar na mesa online até domingo. Defenda a coroa na mesa.', url: '/?abrir=campeoes' };
async function ehFem(env, ap) { try { const r = await env.DB.prepare('SELECT sx FROM perfil_sexo WHERE aparelho = ?').bind(ap).first(); return !!r && r.sx === 'f'; } catch (e) { return false; } }
export async function eventoDoDia(env, agora) {
  const hoje = diaManaus(agora);
  if (DATAS[hoje]) return { tipo: 'data', msg: Object.assign({ url: '/' }, DATAS[hoje]) };
  const ed = turmas.edicao(env, agora);
  if (diaManaus(ed.inicio) === hoje) return { tipo: 'desafio', msg: { titulo: 'Começou o Desafio das Confrarias!', texto: `Até ${diaMesDe(ed.fim - 1)}, cada vitória online contra outra Turma vale ponto para a sua. Junte a turma.`, url: '/?abrir=turma' } };
  if (new Date(agora - MANAUS_MS).getUTCDay() === 1) {
    let rei = null; try { rei = await rk.reiDaSemana(env); } catch (e) {}
    const f = rei ? await ehFem(env, rei.aparelho) : false;
    if (rei) return { tipo: 'rei', rei, f, msg: { titulo: `${rei.nome} é ${f ? 'a Rainha' : 'o Rei'} da Calçada!`, texto: 'Levou a coroa da semana e joga com ela na mesa online até domingo. Ganhe partidas online e a próxima pode ser sua.', url: '/?abrir=campeoes' } };   // 24/11: com o nome do Rei
  }
  return null;
}
async function lembreteDaData(env, limite, agora) {
  if (!env.VAPID_PRIVATE_JWK || !env.VAPID_PUBLIC) return null;
  agora = agora || Date.now(); limite = limite || EVENTO_POR_RODADA.tarde;
  const ev = await eventoDoDia(env, agora);
  if (!ev) return null;
  const inicio = Date.parse(diaManaus(agora) + 'T00:00:00-04:00');
  let ok = 0, falhas = 0;
  if (ev.tipo === 'rei') {
    // o Rei primeiro (todos os aparelhos dele que ligaram os lembretes), com o aviso dele
    const { results } = await env.DB.prepare(`SELECT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint
      WHERE i.aparelho = ? AND COALESCE(a.ultimo_envio, 0) < ? LIMIT 3`).bind(ev.rei.aparelho, inicio).all();
    const r = await mandarPara(results || [], () => ev.f ? AVISO_RAINHA : AVISO_REI, env);
    ok += r.ok; falhas += r.falhas; limite -= (results || []).length;
  }
  const { results } = ev.tipo === 'rei'
    ? await env.DB.prepare(`SELECT id, endpoint, p256dh, auth FROM avisos WHERE COALESCE(ultimo_envio, 0) < ? AND endpoint NOT IN (SELECT endpoint FROM avisos_id WHERE aparelho = ?) AND ${ativoSQL('avisos.endpoint', agora)} ORDER BY RANDOM() LIMIT ?`)
      .bind(inicio, ev.rei.aparelho, Math.max(0, limite)).all()
    : await env.DB.prepare(`SELECT id, endpoint, p256dh, auth FROM avisos WHERE COALESCE(ultimo_envio, 0) < ? AND ${ativoSQL('avisos.endpoint', agora)} ORDER BY RANDOM() LIMIT ?`).bind(inicio, Math.max(0, limite)).all();
  const caixa = await guardarNaCaixa(env, 'ev:' + diaManaus(agora) + ':' + ev.tipo, ev.msg);   // 3.41: também na caixa do app
  const r = await mandarPara(results || [], () => Object.assign({ id: caixa }, ev.msg), env);
  return { tipo: ev.tipo, ok: ok + r.ok, falhas: falhas + r.falhas };
}
// Plano Apoiador acabando (até 3 dias antes): um aviso por vencimento, só para quem ligou os lembretes.
const diaMes = ms => { const d = new Date(ms - 4 * 3600000); return String(d.getUTCDate()).padStart(2, '0') + '/' + String(d.getUTCMonth() + 1).padStart(2, '0'); };
async function lembretesPlano(env) {
  if (!env.VAPID_PRIVATE_JWK || !env.VAPID_PUBLIC) return { ok: 0, falhas: 0, motivo: 'sem-chaves' };
  const agora = Date.now();
  const { results } = await env.DB.prepare(`SELECT a.id, a.endpoint, a.p256dh, a.auth, p.aparelho, p.ate FROM planos p
    JOIN avisos_id i ON i.aparelho = p.aparelho JOIN avisos a ON a.endpoint = i.endpoint
    WHERE p.ate > ? AND p.ate <= ? AND NOT EXISTS (SELECT 1 FROM lembretes_plano l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)
      AND NOT EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa')
      AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tipo = 'hoje' AND g.tirado IS NULL)   -- 17/11: o "sem limite hoje" do dono não tem aviso de fim
      AND NOT ${PRESENTE_SQL('p', agora)}   -- 21/12: o presente de fim de ano tem os avisos dele (e não passa na frente dos sócios)
    ORDER BY p.ate LIMIT 8`).bind(agora, agora + 3 * DIA).all();
  const lista = results || [];
  for (const s of lista) await env.DB.prepare('INSERT OR IGNORE INTO lembretes_plano (aparelho, ate, enviado_em) VALUES (?, ?, ?)').bind(s.aparelho, s.ate, agora).run();
  const r1 = await mandarPara(lista, s => ({ titulo: 'Seu tempo de sócio está acabando', texto: `Ele vale até ${diaMes(s.ate)}. Toque para continuar com as partidas sem limite e os extras.`, url: '/?apoio=renovar' }), env);
  // 23/12 (dono): quem renova no cartão e a cobrança não passou: um aviso por vencimento (de 3 dias antes a 3 dias depois)
  let rc = { ok: 0, falhas: 0 };
  try {
    const { results: ct } = await env.DB.prepare(`SELECT a.id, a.endpoint, a.p256dh, a.auth, p.aparelho, p.ate, u.alertas FROM planos p
      JOIN avisos_id i ON i.aparelho = p.aparelho JOIN avisos a ON a.endpoint = i.endpoint
      JOIN assinaturas s ON s.aparelho = p.aparelho AND s.status = 'ativa' JOIN assinaturas_auditoria u ON u.pedido = s.pedido
      WHERE p.ate BETWEEN ? AND ? AND u.alertas LIKE '%"vencida"%' AND NOT ${PRESENTE_SQL('p', agora)} AND NOT EXISTS (SELECT 1 FROM lembretes_plano l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)
      ORDER BY p.ate LIMIT 8`).bind(agora - 3 * DIA, agora + 3 * DIA).all();
    const lc = (ct || []).filter(s => cobrancaFalhou(s.alertas, s.ate));
    for (const s of lc) await env.DB.prepare('INSERT OR IGNORE INTO lembretes_plano (aparelho, ate, enviado_em) VALUES (?, ?, ?)').bind(s.aparelho, s.ate, agora).run();
    rc = await mandarPara(lc, s => ({ titulo: 'A cobrança do cartão não passou', texto: `Seu plano de sócio ${s.ate > agora ? 'vale até' : 'acabou em'} ${diaMes(s.ate)}. Toque para renovar com Pix ou outro cartão.`, url: '/?apoio=renovar' }), env);
  } catch (e) {}
  // 3.38: no dia em que acaba (nas últimas 24 horas), mais um aviso, também um por vencimento
  const { results: fim } = await env.DB.prepare(`SELECT a.id, a.endpoint, a.p256dh, a.auth, p.aparelho, p.ate FROM planos p
    JOIN avisos_id i ON i.aparelho = p.aparelho JOIN avisos a ON a.endpoint = i.endpoint
    WHERE p.ate > 0 AND p.ate <= ? AND p.ate > ? AND NOT EXISTS (SELECT 1 FROM lembretes_plano_fim l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)
      AND NOT EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa')
      AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tipo = 'hoje' AND g.tirado IS NULL)   -- 17/11: o "sem limite hoje" do dono não tem aviso de fim
      AND NOT ${PRESENTE_SQL('p', agora)}   -- 21/12: o presente de fim de ano tem os avisos dele (e não passa na frente dos sócios)
    ORDER BY p.ate LIMIT 6`).bind(agora, agora - DIA).all();
  const lf = fim || [];
  for (const s of lf) await env.DB.prepare('INSERT OR IGNORE INTO lembretes_plano_fim (aparelho, ate, enviado_em) VALUES (?, ?, ?)').bind(s.aparelho, s.ate, agora).run();
  const r2 = await mandarPara(lf, () => ({ titulo: 'Seu tempo de sócio acabou', texto: 'Renove para voltar às partidas sem limite, ao ranking completo e aos extras de sócio. A tradição agradece.', url: '/?apoio=renovar' }), env);
  return { ok: r1.ok + r2.ok + rc.ok, falhas: r1.falhas + r2.falhas + rc.falhas, fim: r2.ok, cartao: rc.ok };
}
// 10/11 (pedido do dono: tudo automático): avisos da Sexta da Calçada, da Copa dos Sócios e do tempo de casa. O copa.js
// diz o que sai em cada hora e para quem; aqui cada aviso sai uma vez por inscrição (avisos_ev), mesmo que outro aviso
// já tenha saído no dia. Os da Copa para todos também ficam na caixa de notificações do app.
const EV_POR_RODADA = 400;   // plano pago do Cloudflare: bem abaixo do limite de envios por rodada
async function avisosDeEvento(env, agora) {
  agora = agora || Date.now();
  const lista = await avisosAgendados(env, agora);
  try { lista.unshift(...await avisosNatal(env, agora)); } catch (e) {}   // 21/12: presente de fim de ano
  try { lista.unshift(...await avisosCaminho(env, agora)); } catch (e) {}   // 31/12: sócio novo há 2 dias sem jogar (antes dos outros: fica no lugar do aviso do evento)
  try { lista.push(...await turmas.avisosDesafio(env, agora)); } catch (e) {}   // 10/11: avisos do Desafio das Confrarias
  try { lista.push(...await avisosCarnaval(env, agora)); } catch (e) {}   // 30/12: Desafio Carnaval (o confronto da semana, na segunda de manhã)
  try { lista.push(...await turmas.avisosPedidos(env, agora)); } catch (e) {}   // 22/12: pedido de Turma há 24 horas sem resposta
  try { lista.push(...await avisosSabado(env, agora)); } catch (e) {}   // 17/11: Sábado dos Torneios (10h) e o campeão (domingo de manhã)
  try { lista.push(...await campeoes.avisosCampeoes(env, agora)); } catch (e) {}   // 25/11: o Campeão do Mês (dia 1º), para todo mundo
  try { lista.push(...avisosDicas(agora)); } catch (e) {}   // 25/11 (pedido do dono): a dica da semana, toda sexta de manhã, no sino e na notificação
  const temChave = !!(env.VAPID_PRIVATE_JWK && env.VAPID_PUBLIC);
  let ok = 0, falhas = 0, sobra = EV_POR_RODADA;
  const naoFoi = 'NOT EXISTS (SELECT 1 FROM avisos_ev e WHERE e.aviso = a.id AND e.chave = ?)';
  for (const ev of lista) {
    try {
      if (ev.marca) await env.DB.prepare('INSERT OR IGNORE INTO socio_marcas (codigo, marca, em) VALUES (?, ?, ?)').bind(ev.marca.codigo, ev.marca.marca, agora).run();
      const caixa = ev.caixa ? await guardarNaCaixa(env, ev.chave, ev.msg) : null;
      if (!temChave || sobra <= 0) continue;
      let sql, binds;
      const pn = typeof ev.para === 'string' && ev.para.startsWith('natal') ? publicoNatal(ev, naoFoi, agora, sobra) : null;   // 21/12
      if (pn) [sql, binds] = pn;
      else if (ev.para === 'todos') {
        const menos = ev.menos || [];
        sql = `SELECT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a WHERE ${naoFoi}${ev.geral ? '' : ' AND ' + ativoSQL('a.endpoint', agora)}`
          + (menos.length ? ` AND a.endpoint NOT IN (SELECT endpoint FROM avisos_id WHERE aparelho IN (${menos.map(() => '?').join(',')}))` : '') + ' ORDER BY a.id LIMIT ?';
        binds = [ev.chave, ...menos, sobra];
      } else if (ev.para === 'socios') {
        sql = `SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint JOIN planos p ON p.aparelho = i.aparelho
          WHERE p.ate > ? AND ${naoFoi} AND ${ativoSQL('a.endpoint', agora)} ORDER BY a.id LIMIT ?`;
        binds = [agora, ev.chave, sobra];
      } else if (ev.para === 'naoSocios') {   // 12/11: quem não tem plano valendo (Quarta dos Amigos)
        sql = `SELECT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a WHERE ${naoFoi} AND ${ativoSQL('a.endpoint', agora)}
          AND NOT EXISTS (SELECT 1 FROM avisos_id i JOIN planos p ON p.aparelho = i.aparelho WHERE i.endpoint = a.endpoint AND p.ate > ?) ORDER BY a.id LIMIT ?`;
        binds = [ev.chave, agora, sobra];
      } else if (ev.para === 'turmas') {   // 10/11: quem está numa Turma (Desafio das Confrarias)
        sql = `SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint JOIN turma_membros m ON m.aparelho = i.aparelho
          WHERE ${naoFoi} ORDER BY a.id LIMIT ?`;
        binds = [ev.chave, sobra];
      } else {
        const aps = (ev.para && ev.para.aparelhos) || []; if (!aps.length) continue;
        sql = `SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint
          WHERE i.aparelho IN (${aps.map(() => '?').join(',')}) AND ${naoFoi} LIMIT ?`;
        binds = [...aps, ev.chave, Math.min(sobra, aps.length * 3 + 2)];   // 10/11: uma Turma tem até 40 pessoas
      }
      const { results } = await env.DB.prepare(sql).bind(...binds).all();
      const para = results || [];
      if (!para.length) continue;
      const st = env.DB.prepare('INSERT OR IGNORE INTO avisos_ev (aviso, chave, em) VALUES (?, ?, ?)');
      const chaves = ev.noLugar ? [ev.chave, ...lista.filter(o => typeof o.para === 'string').map(o => o.chave)] : [ev.chave];   // 31/12: este vai no lugar do aviso geral desta rodada
      await env.DB.batch(para.flatMap(x => chaves.map(k => st.bind(x.id, k, agora))));   // anota antes: se a rodada cair, ninguém recebe duas vezes
      const r = await mandarPara(para, () => Object.assign(caixa ? { id: caixa } : {}, ev.msg), env);
      ok += r.ok; falhas += r.falhas; sobra -= para.length;
    } catch (e) { falhas++; }
  }
  return { eventos: lista.map(x => x.chave), ok, falhas };
}
// 21/12 (auditoria: "Sino: avise os eventos do dia"): o evento de hoje fica no sino do app, às 9h, e sai no dia seguinte (só o de
// hoje aparece). O sino é igual para todo mundo, então o texto é neutro: o Happy Hour não fala de limite (dono: "só não quero que
// apareça para os sócios") e o app não mostra o item (ev=) para menor de 18
const EVENTO_NO_SINO = {
  1: ['segunda', 'Hoje é Segunda é de Lei', 'Das 20h às 23h, cada vitória online entra no Placar da Segunda, ao vivo no Ranking.', 'ranking'],
  2: ['intervalo', 'Hoje tem Intervalo da Facul', 'Das 20h às 23h, a mesa rápida vai até 100 pontos e cada vitória entra no Placar do Intervalo.', 'ranking'],
  3: ['quarta', 'Hoje é Quarta dos Amigos', 'Das 20h às 23h, na mesa de um amigo sócio todo mundo joga sem limite. Combine com a turma.', 'ranking'],
  4: ['quinta', 'Hoje tem Quinta das Duplas', 'Das 20h às 23h, chame o seu parceiro de sempre e joguem juntos, em partidas até 100.', 'calcada'],
  5: ['sexta', 'Hoje tem Happy Hour e Sexta da Calçada', 'Happy Hour das 17h às 20h e, das 20h às 23h, a Sexta da Calçada. Chama a turma.', 'ranking']
};
async function eventoNoSino(env, agora) {
  agora = agora || Date.now();
  const d = new Date(agora - 4 * 3600000), dia = d.toISOString().slice(0, 10), h = d.getUTCHours(), sem = d.getUTCDay();
  try { await env.DB.prepare("DELETE FROM caixa WHERE chave LIKE 'evd:%' AND chave <> ?").bind('evd:' + dia).run(); } catch (e) {}
  let e = EVENTO_NO_SINO[sem], ate = 23;
  if (sem === 6) { const copa = copaAgora(agora).ativa; if (!copa) { const t = temaDoSabado(dia); e = ['sabado', `Hoje tem o ${t.nome}`, `Das 10h às 17h, vitória online vale 3 e ${t.regra}.`, 'ranking']; ate = 17; } }
  if (['2026-12-24', '2026-12-25', '2026-12-31', '2027-01-01'].includes(dia)) return null;   // 23 e 24/12 (dono): sem evento em 24, 25 e 31/12/2026 e em 01/01/2027
  if (!e || h < 9 || h >= ate) return null;
  return await guardarNaCaixa(env, 'evd:' + dia, { titulo: e[1], texto: e[2], url: `/?abrir=${e[3]}&ev=${e[0]}` });
}
async function rotinaEventos(env) {
  try { await apurarCopa(env); } catch (e) {}
  try { await eventoNoSino(env); } catch (e) {}
  try { return await avisosDeEvento(env); } catch (e) { return null; }
}
// 11/11: o celular do dono (o app manda com a chave do dono, 1 vez por dia) recebe o aviso dos confrontos do Desafio
async function donoAparelho(req, env, origin) {
  if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const ap = String((b && b.aparelho) || '');
  if (!/^[a-z0-9-]{8,40}$/i.test(ap)) return json({ erro: 'aparelho' }, 400, origin);
  await env.DB.prepare('INSERT INTO dono_aparelhos (aparelho, em) VALUES (?, ?) ON CONFLICT(aparelho) DO UPDATE SET em = excluded.em').bind(ap, Date.now()).run();
  try { await env.DB.prepare('DELETE FROM dono_aparelhos WHERE em < ?').bind(Date.now() - 60 * 86400000).run(); } catch (e) {}
  return json({ ok: true }, 200, origin);
}
async function donoAvisos(req, env, origin) {
  if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
  const r = await env.DB.prepare('SELECT COUNT(*) AS n, SUM(envios) AS envios FROM avisos').first();
  return json({ inscritos: (r && r.n) || 0, envios: (r && r.envios) || 0, pronto: !!(env.VAPID_PRIVATE_JWK && env.VAPID_PUBLIC) }, 200, origin);
}
// O dono manda uma mensagem para todo mundo, aos poucos (15 por vez, por causa do limite do plano grátis).
async function donoAvisosEnviar(req, env, origin) {
  if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
  if (!env.VAPID_PRIVATE_JWK || !env.VAPID_PUBLIC) return json({ erro: 'sem-chaves' }, 503, origin);
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const titulo = limpa(b.titulo, 60), texto = limpa(b.texto, 500), depois = Number(b.depois) || 0;
  if (!titulo || !texto) return json({ erro: 'texto' }, 400, origin);
  // 3.41: a mensagem vai também para a caixa de notificações do app (uma vez, no primeiro lote)
  const caixa = depois ? (Number(b.caixa) || null) : await guardarNaCaixa(env, null, { titulo, texto, url: '/' });
  const { results } = await env.DB.prepare('SELECT id, endpoint, p256dh, auth FROM avisos WHERE id > ? ORDER BY id LIMIT 15').bind(depois).all();
  const lista = results || [];
  const r = await mandarPara(lista, () => ({ id: caixa, titulo, texto, url: '/' }), env);
  return json(Object.assign(r, { caixa, proximo: lista.length === 15 ? lista[lista.length - 1].id : null }), 200, origin);
}

async function mudarStatus(req, env, origin, id) {
  if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
  const st = b.status === 'apagado' ? 'apagado' : STATUS.includes(b.status) ? b.status : null;
  if (!st) return json({ erro: 'status' }, 400, origin);
  if (st === 'apagado') await env.DB.prepare('DELETE FROM mensagens WHERE id = ?').bind(id).run();
  else await env.DB.prepare('UPDATE mensagens SET status = ? WHERE id = ?').bind(st, id).run();
  return json({ ok: true }, 200, origin);
}

const PRINCIPAL = {
  async fetch(req, env, ctx) {
    bonusConfig(env);   // 05/11: fim do bônus de 15 dias (BONUS_ATE só no teste)
    const url = new URL(req.url);
    const origin = req.headers.get('origin') || '';
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(origin) });
    if (!(ctx && ctx.perto)) { const p = await irPerto(req, url, env); if (p.res) return p.res; req = p.req; }   // 25/12: as telas de várias consultas são atendidas perto do banco
    try {
      if (url.pathname === '/saude/perto' && req.method === 'GET') return json(await saudePerto(env), 200, origin);
      if (url.pathname === '/saude') return json({ ok: true, servico: 'dominomanauara', mesa: !!env.MESA, pagamentos: !!env.ASAAS_API_KEY, ia: !!env.AI, versao: env.VERSAO || null }, 200, origin);
      if (url.pathname === '/mesa/nova' && req.method === 'POST') return await novaMesa(req, env, origin);
      if (url.pathname === '/mesa/rapida' && req.method === 'POST') return await mesaRapida(req, env, origin);
      // 08/12: Quinta das Duplas (quinta.js)
      // 21/12: a fila antiga da Quinta saiu (o app velho recebe "fechada")
      if (/^\/quinta\/(entrar|status|turma|sair)$/.test(url.pathname)) return json({ erro: 'fechada', fora: true, aberta: false }, url.pathname === '/quinta/status' ? 200 : 403, origin);
      if (url.pathname === '/quinta/placar' && req.method === 'GET') return json(await quintaPlacar(env, url.searchParams.get('id')), 200, origin);
      if (url.pathname === '/mesa/rapida/status' && req.method === 'GET') {
        return json(await daFila(env, '/fila/status'), 200, origin);
      }
      // 10/11: assistir uma partida do Desafio das Confrarias pela Calçada, sem o número da mesa (só assiste)
      const mv = url.pathname.match(/^\/mesa\/ver\/([0-9a-f]{16})\/ws$/);
      if (mv && req.method === 'GET') {
        if ((req.headers.get('upgrade') || '').toLowerCase() !== 'websocket') return json({ erro: 'ws' }, 426, origin);
        if ((origin || exigeApp(env)) && !origemOk(origin)) return new Response('origem', { status: 403 });
        const r = await daFila(env, '/fila/ver?t=' + mv[1]);
        if (!r || !r.codigo) return json({ erro: 'nao-existe' }, 404, origin);
        const hd = new Headers(req.headers); hd.delete('cf-connecting-ip'); hd.set('x-so-assistir', '1'); hd.set('x-cod', ''); hd.set('x-trava', ''); hd.set('x-rede', '');
        return env.MESA.get(env.MESA.idFromName(r.codigo)).fetch(new Request(req, { headers: hd }));
      }
      const mc = url.pathname.match(/^\/mesa\/(\d{5})(\/ws)?$/);
      if (mc && req.method === 'GET') return await rotaMesa(req, env, origin, mc[1], !!mc[2]);
      // 10/11: registro de passo do app (áudio do papo no iPhone): só vai para o log do Cloudflare (3 dias), nada fica no banco
      if (url.pathname === '/cliente/log' && req.method === 'POST') {
        let b = {}; try { const t = await req.text(); if (t.length < 2000) b = JSON.parse(t); } catch (e) {}
        console.log('cliente:', JSON.stringify({ onde: String(b.onde || '').slice(0, 40), erro: String(b.erro || '').slice(0, 200), v: String(b.v || '').slice(0, 20), ua: (req.headers.get('user-agent') || '').slice(0, 160) }));
        return json({ ok: true }, 200, origin);
      }
      if (url.pathname === '/mensagens' && req.method === 'POST') return await receberMensagem(req, env, origin, ctx);
      if (url.pathname === '/patrocinio' && req.method === 'POST') return await receberPatrocinio(req, env, origin, ctx);
      // Plano Apoiador e doações (Asaas)
      const H = { json, marcaDoDia, ehDono, SITE };
      if (url.pathname === '/saude/ia' && req.method === 'GET') return await fotos.saudeIA(env, origin, H);
      if (url.pathname === '/sexta/placar' && req.method === 'GET') return await sextaPlacar(env, url, H, origin);   // 13/11
      if (url.pathname === '/segunda/placar' && req.method === 'GET') return await segundaPlacar(env, url, H, origin);   // 17/11
      if (url.pathname === '/intervalo/placar' && req.method === 'GET') return await intervaloPlacar(env, url, H, origin);   // 01/12: Intervalo da Facul
      if (url.pathname === '/hh/placar' && req.method === 'GET') return await hhPlacar(env, url, H, origin);   // 16/12: Placar do Happy Hour
      if (url.pathname === '/sabado/placar' && req.method === 'GET') return await sabadoPlacar(env, url, H, origin);   // 17/11: Sábado dos Torneios
      if (url.pathname === '/quarta/placar' && req.method === 'GET') return await quartaPlacar(env, url, H, origin);   // 13/11: Duplas da Quarta
      if (url.pathname === '/suporte' && req.method === 'GET') return await suporteDoAparelho(req, env, origin, H, url);   // 12/11: conversa com o suporte
      if (url.pathname === '/suporte/lido' && req.method === 'POST') return await suporteLido(req, env, origin, H);
      if (url.pathname === '/saude/voz' && req.method === 'GET') return await saudeVoz(env, origin, H);   // 10/11: áudio do papo
      if ((url.pathname === '/turma' || url.pathname === '/desafio') && req.method === 'GET') return await turmas.ver(env, origin, H, url);
      if (url.pathname === '/desafio/ranking' && req.method === 'GET') return await turmas.rankingTodo(env, origin, H);   // 08/12: o ranking completo das Confrarias
      if (url.pathname === '/turma/nova' && req.method === 'POST') return await turmas.nova(req, env, origin, H);
      if (url.pathname === '/offline' && req.method === 'POST') return await offline.conferir(req, env, origin, H);   // 04/11: trava do jogo offline
      if (url.pathname === '/turma/entrar' && req.method === 'POST') return await turmas.entrar(req, env, origin, H);
      if (url.pathname === '/turma/sair' && req.method === 'POST') return await turmas.sair(req, env, origin, H);
      if (url.pathname === '/turma/pedir' && req.method === 'POST') return await turmas.pedir(req, env, origin, H);   // 25/11: pedir para entrar
      if (url.pathname === '/turma/pedido/cancelar' && req.method === 'POST') return await turmas.cancelarPedido(req, env, origin, H);
      if (url.pathname === '/turma/pedido/responder' && req.method === 'POST') return await turmas.responderPedido(req, env, origin, H);
      if (url.pathname === '/turma/tirar' && req.method === 'POST') return await turmas.tirar(req, env, origin, H);
      // 25/11: Duelo entre sócios
      if (url.pathname.startsWith('/rede')) {   // 23/12: a rede de jogadores
        const f = req.method === 'GET' ? { '/rede': rede.minha, '/rede/jogador': rede.jogador, '/rede/jogou': rede.jogou, '/rede/chamado': rede.chamado, '/rede/parceiros': rede.parceiros }
          : req.method === 'POST' ? { '/rede/cartao': rede.guardarCartao, '/rede/pedir': rede.pedir, '/rede/responder': rede.responder, '/rede/desfazer': rede.desfazer, '/rede/bloquear': rede.bloquear, '/rede/chamar': rede.chamar, '/rede/visto': rede.visto, '/rede/config': rede.config, '/rede/parceiro': rede.querParceiro } : {};
        if (f[url.pathname]) return await f[url.pathname](req, env, origin, H, url);
      }
      if (url.pathname === '/duelo' && req.method === 'GET') return await duelos.meus(req, env, origin, H, url);
      if (url.pathname === '/duelo' && req.method === 'POST') return await duelos.desafiar(req, env, origin, H);
      if (url.pathname === '/duelo/responder' && req.method === 'POST') return await duelos.responder(req, env, origin, H);
      if (url.pathname === '/duelo/config' && req.method === 'POST') return await duelos.config(req, env, origin, H);
      if (url.pathname === '/turma/nome' && req.method === 'POST') return await turmas.renomear(req, env, origin, H);
      if (url.pathname === '/turma/escudo' && req.method === 'POST') return await turmas.escudo(req, env, origin, H);   // 24/11: o escudo da Turma (quem criou, sócio)   // 04/11: novo nome da Turma que perdeu o nome
      if (url.pathname === '/pagar' && req.method === 'POST') return await pagar(req, env, origin, H);
      const pd = url.pathname.match(/^\/pedido\/([0-9a-f]{20})$/);
      if (pd && req.method === 'GET') return await pedido(env, origin, H, pd[1]);
      if (url.pathname === '/plano' && req.method === 'GET') return await plano(env, origin, H, url);
      // 08/12 (auditoria: o contador do início abria em 0 com partidas já jogadas hoje): só os números de hoje deste aparelho
      if (url.pathname === '/uso' && req.method === 'GET') {
        const ap = url.searchParams.get('aparelho');
        if (!/^[a-z0-9-]{8,40}$/i.test(String(ap || ''))) return json({ erro: 'aparelho' }, 400, origin);
        const u = await usoDoDia(env, ap);
        return json({ dia: u.dia, rapida: u.publicas || 0, amigos: u.partidas || 0, intervalo: u.intervalo || 0, mesas: u.mesas || 0 }, 200, origin);   // 15/12: mesas criadas hoje
      }
      if (url.pathname === '/natal' && req.method === 'POST') return await natal(req, env, origin, H, { conta: contaDe, novoCodigo });   // 21/12: presente de fim de ano
      if (url.pathname === '/amigo' && req.method === 'POST') return await amigo(req, env, origin, Object.assign({}, H, { ligarPlano }));   // 31/12: Traga um amigo
      if (url.pathname === '/dono/natal' && req.method === 'GET') return await donoNatal(req, env, origin, H);
      if (url.pathname === '/dono/natal/pausar' && req.method === 'POST') return await donoNatalPausar(req, env, origin, H);
      if (url.pathname === '/precos' && req.method === 'GET') return await precos(env, origin, H, url);   // 28/10: preços de agora (promoção)
      if (url.pathname === '/plano/trazer' && req.method === 'POST') return await trazerPlano(req, env, origin, H);
      if (url.pathname === '/plano/mesmo' && req.method === 'GET') return await mesmoApelido(req, env, origin, H, url);   // 31/12
      if (url.pathname === '/plano/irmao' && req.method === 'GET') return await irmaoVer(req, env, origin, H, url);   // 01/12
      if (url.pathname === '/plano/irmao' && req.method === 'POST') return await irmaoTrazer(req, env, origin, H);
      if (url.pathname === '/plano/cancelar' && req.method === 'POST') return await cancelarAssinatura(req, env, origin, H);   // 28/10: cancelar a renovação do mensal
      if (url.pathname === '/progresso' && req.method === 'POST') return await guardarProgresso(req, env, origin, H);   // 3.39
      if (url.pathname === '/progresso' && req.method === 'GET') return await verProgresso(env, origin, H, url);
      if (url.pathname === '/asaas/webhook' && req.method === 'POST') return await webhook(req, env, origin, H);
      if (url.pathname === '/dono/pagamentos' && req.method === 'GET') return await donoPagamentos(req, env, origin, H);
      if (url.pathname === '/dono/assinaturas' && req.method === 'GET') return await donoAssinaturas(req, env, origin, H);   // 01/12: controle das assinaturas
      if (url.pathname === '/dono/apoiadores' && req.method === 'GET') return await donoApoiadores(req, env, origin, H);   // 3.41
      if (url.pathname === '/dono/pagadores' && req.method === 'POST') {   // 22/12: o botão "Juntar os pagamentos agora" da lista de sócios
        if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
        const n = await completarPagadores(env, 80).catch(() => 0);
        return json({ ok: true, n }, 200, origin);
      }
      if (url.pathname === '/dono/presente/buscar' && req.method === 'GET') return await donoPresenteBuscar(req, env, origin, H, url);   // 17/11: presentes do dono
      if (url.pathname === '/dono/presente' && req.method === 'POST') return await donoPresentear(req, env, origin, H);
      if (url.pathname === '/dono/presente/tirar' && req.method === 'POST') return await donoPresenteTirar(req, env, origin, H);
      if (url.pathname === '/dono/cortesia' && req.method === 'POST') return await donoCortesia(req, env, origin, H);
      if (url.pathname === '/dono/jogadores' && req.method === 'GET') return await donoJogadores(req, env, origin, H);
      if (url.pathname === '/dono/bloquear' && req.method === 'POST') return await donoBloquear(req, env, origin, H);
      if (url.pathname === '/dono/desbloquear' && req.method === 'POST') return await donoDesbloquear(req, env, origin, H);
      if (url.pathname === '/dono/papo' && req.method === 'GET') return await donoPapo(req, env, origin, H);   // 3.42: papo denunciado
      if (url.pathname === '/dono/papo/apagar' && req.method === 'POST') return await donoPapoApagar(req, env, origin, H);
      if (url.pathname === '/dono/papo/voz' && req.method === 'GET') return await donoPapoVoz(req, env, origin, H);   // 10/11: áudio denunciado
      if (url.pathname === '/dono/apelido' && req.method === 'POST') return await donoApelido(req, env, origin, H);   // 3.41
      if (url.pathname === '/dono/apelidos' || url.pathname === '/dono/apelidos/tirar') return await donoApelidos(req, env, origin, H, url);   // 11/11: apelidos bloqueados
      if (url.pathname === '/dono/turmas' || url.pathname === '/dono/turmas/nome') return await turmas.donoTurmas(req, env, origin, H, url);   // 24/11: nomes de Turma
      if (url.pathname === '/dono/robos' && req.method === 'GET') return await donoRobos(req, env, origin, H);   // 3.41
      const dv = url.pathname.match(/^\/dono\/pagamentos\/([0-9a-f]{20})\/devolver$/);
      if (dv && req.method === 'POST') return await donoDevolver(req, env, origin, H, dv[1]);
      // Foto na mesa online (Plano Apoiador)
      if (url.pathname === '/foto' && req.method === 'POST') return await fotos.enviar(req, env, origin, H);
      if (url.pathname === '/foto/status' && req.method === 'GET') return await fotos.status(env, origin, H, url, ctx);
      if (url.pathname === '/foto/apagar' && req.method === 'POST') return await fotos.apagar(req, env, origin, H);
      if (url.pathname === '/foto/denunciar' && req.method === 'POST') return await fotos.denunciar(req, env, origin, H, ctx);
      const fi = url.pathname.match(/^\/foto\/([0-9a-f]{16})$/);
      if (fi && req.method === 'GET') return await fotos.imagem(env, fi[1]);
      if (url.pathname === '/dono/fotos' && req.method === 'GET') return await fotos.donoLista(req, env, origin, H);
      const fd = url.pathname.match(/^\/dono\/fotos\/([0-9a-f]{16})$/);
      if (fd && req.method === 'POST') return await fotos.donoDecidir(req, env, origin, H, fd[1]);
      // Patrocinadores
      const HP = { json, ehDono, limpa };
      if (url.pathname === '/patrocinio/atual' && req.method === 'GET') return await atuais(req, env, origin, HP);
      const pi = url.pathname.match(/^\/patro\/img\/(\d+)$/);
      if (pi && req.method === 'GET') return await imagem(env, Number(pi[1]));
      if (url.pathname === '/patro/contar' && req.method === 'POST') return await contar(req, env, origin, HP);
      if (url.pathname === '/dono/patrocinadores' && req.method === 'GET') return await donoLista(req, env, origin, HP, url);
      if (url.pathname === '/dono/patrocinadores' && req.method === 'POST') return await donoSalvar(req, env, origin, HP);
      if (url.pathname === '/dono/patro-img' && req.method === 'POST') return await donoImagem(req, env, origin, HP);
      const pa = url.pathname.match(/^\/dono\/patrocinadores\/(\d+)\/apagar$/);
      if (pa && req.method === 'POST') return await donoApagar(req, env, origin, HP, Number(pa[1]));
      // "Hoje no Dominó Manauara": números do dia
      if (url.pathname === '/presenca' && req.method === 'POST') return await presenca.avisar(req, env, origin, H);
      if (url.pathname === '/funil' && req.method === 'POST') return await anotarFunil(req, env, origin, H);   // 02/12
      // Ranking da calçada (3.29)
      if (url.pathname === '/ranking' && req.method === 'GET') return await rk.ranking(req, env, origin, H, url);
      if (url.pathname === '/ranking/mais' && req.method === 'GET') return await rk.mais(req, env, origin, H, url);   // 15/12
      if (url.pathname === '/campeoes' && req.method === 'GET') return await campeoes.rota(req, env, origin, H, url);   // 24/11: Hall da Fama
      if (url.pathname === '/perfil/sexo' && req.method === 'POST') {   // 01/12: só a letra, para os títulos no feminino
        let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
        const id = String((b && b.id) || ''), sx = String((b && b.sx) || '');
        if (!/^[a-z0-9-]{8,40}$/i.test(id) || !['m', 'f', 'n'].includes(sx)) return json({ erro: 'dados' }, 400, origin);
        await env.DB.prepare('INSERT INTO perfil_sexo (aparelho, sx, em) VALUES (?, ?, ?) ON CONFLICT (aparelho) DO UPDATE SET sx = excluded.sx, em = excluded.em').bind(id, sx, Date.now()).run();
        return json({ ok: true }, 200, origin);
      }
      if (url.pathname === '/termos/aceite' && req.method === 'POST') {   // 01/01/2027: a data e a versão dos Termos que a pessoa aceitou
        let b; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
        const id = String((b && b.id) || ''), v = String((b && b.v) || ''), agora = Date.now(), em = Number(b && b.em);
        if (!/^[a-z0-9-]{8,40}$/i.test(id) || !/^20\d\d-\d\d-\d\d$/.test(v)) return json({ erro: 'dados' }, 400, origin);
        // a hora do toque vem do aparelho (pode ter ficado sem internet); hora impossível vira a hora de agora
        await env.DB.prepare('INSERT OR IGNORE INTO termos_aceite (aparelho, versao, em) VALUES (?, ?, ?)').bind(id, v, em > agora - 60 * 86400000 && em <= agora ? em : agora).run();
        return json({ ok: true }, 200, origin);
      }
      if (url.pathname === '/ranking/campeao' && req.method === 'GET') return await rk.campeaoRota(req, env, origin, H, url);   // 13/11: Campeão do Mês
      if (url.pathname === '/ranking/fora' && req.method === 'POST') return await rk.sairDoRanking(req, env, origin, H);
      if (url.pathname === '/copa' && req.method === 'GET') return await copaInfo(req, env, origin, H, url);   // 10/11: Copa dos Sócios
      if (url.pathname === '/dono/presenca' && req.method === 'GET') return await presenca.donoPresenca(req, env, origin, H);
      if (url.pathname === '/dono/numeros' && req.method === 'GET') return await donoNumeros(req, env, origin, H);   // 03/11
      if (url.pathname === '/dono/crescimento' && req.method === 'GET') return await donoCrescimento(req, env, origin, H, url);   // 17/11: conversão e curvas
      if (url.pathname === '/dono/ritmo' && req.method === 'GET') return await donoRitmo(req, env, origin, H);   // 18/11: quem joga e quem sumiu
      if (url.pathname === '/dono/rede' && req.method === 'GET') return await rede.donoRede(req, env, origin, H);   // 23/12: as amizades e os chamados
      if (url.pathname === '/dono/parados' && req.method === 'GET') return await donoParados(req, env, origin, H);   // 24/12: quem deixa o robô jogar
      if (url.pathname === '/dono/burlas' && req.method === 'GET') return await donoBurlas(req, env, origin, H, vigiados);   // 10/11: possíveis burlas dos limites (12/11: e os apelidos em vigia)
      if (url.pathname === '/dono/quarta' && req.method === 'GET') return await donoQuarta(req, env, origin, H);   // 12/11: Quarta dos Amigos e convites
      if (url.pathname === '/dono/vigia/tirar' && req.method === 'POST') return await donoVigiaTirar(req, env, origin, H);   // 12/11: o dono tira da vigia (e desfaz o bloqueio automático)
      if (url.pathname === '/dono/vigia/voltar' && req.method === 'POST') return await donoVigiaVoltar(req, env, origin, H);   // 14/11: o dono põe de volta na vigia (desfaz o Tirar sem querer)
      // 08/12 (pedido do dono): NPS. A nota e o questionário só pelo app; o painel e o CSV só com a chave do dono
      if (url.pathname.startsWith('/nps/') && req.method === 'POST') {
        if (!origemOk(origin)) return json({ erro: 'origem' }, 403, origin);
        let b = null; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
        // 15/12 (auditoria de segurança): sem limite, um programa podia mandar milhares de notas falsas. Agora: até 10 notas por
        // internet por dia, e o "visto" e o questionário até 40 por hora por internet (o que passar disso é ignorado)
        const marca = await marcaDoDia(req, env);
        if (url.pathname === '/nps/nota') {
          const t = await env.DB.prepare("SELECT COUNT(*) AS n FROM tentativas WHERE marca = ? AND tipo = 'nps' AND criado_em > ?").bind(marca, Date.now() - 86400000).first();
          if (t && t.n >= NPS_POR_DIA) return json({ erro: 'muitas' }, 429, origin);
          await env.DB.prepare("INSERT INTO tentativas (marca, tipo, criado_em) VALUES (?, 'nps', ?)").bind(marca, Date.now()).run();
        } else if (!npsRitmoOk(marca)) return json({ ok: true }, 200, origin);
        const r = url.pathname === '/nps/visto' ? await npsVisto(env, b) : url.pathname === '/nps/nota' ? await npsNota(env, b) : url.pathname === '/nps/questionario' ? await npsQuestionario(env, b) : { erro: 'rota' };
        return json(r, r.erro ? 400 : 200, origin);
      }
      if (url.pathname === '/dono/sugestao' && req.method === 'POST') {   // 15/12: sugestão da IA sob pedido (Fale com a gente e NPS)
        if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
        let b = null; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
        const r = await sugestaoDono(env, b);
        return json(r, r.erro ? (r.erro === 'ia' || r.erro === 'sem-ia' ? 503 : 400) : 200, origin);
      }
      if ((url.pathname === '/dono/nps/tratar' || url.pathname === '/dono/nps/responder') && req.method === 'POST') {   // 09/12: as tratativas
        if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
        let b = null; try { b = await req.json(); } catch (e) { return json({ erro: 'formato' }, 400, origin); }
        const r = url.pathname === '/dono/nps/tratar' ? await npsTratar(env, b) : await npsResponder(env, b);
        return json(r, r.erro ? (r.erro === 'anonima' ? 409 : 400) : 200, origin);
      }
      if (url.pathname === '/dono/nps' && req.method === 'GET') { if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin); return json(await npsPainel(env), 200, origin); }
      if (url.pathname === '/dono/nps.csv' && req.method === 'GET') {
        if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
        return new Response(await npsCsv(env), { status: 200, headers: Object.assign({ 'content-type': 'text/csv; charset=utf-8', 'content-disposition': 'attachment; filename="nps-dominomanauara.csv"', 'cache-control': 'no-store' }, cors(origin)) });
      }
      if (url.pathname === '/dono/cofre' && req.method === 'GET') return await donoCofre(env, origin);   // 10/11: troca da senha do dono
      if (url.pathname === '/dono/cofre' && req.method === 'POST') return await donoCofreTrocar(req, env, origin);
      if (url.pathname === '/vivo/hoje' && req.method === 'GET') return await vivo.hoje(env, origin, H);
      if (url.pathname.startsWith('/vivo/resumo/') && req.method === 'GET') return await resumoWidget(env, url.pathname.slice(13), origin, { json, sha256 });   // 24/12: o widget do dono
      if (url.pathname === '/dono/mesas' && req.method === 'GET') {
        if (!(await ehDono(req, env))) return json({ erro: 'nao-autorizado' }, 401, origin);
        const r = await env.MESA.get(env.MESA.idFromName('fila')).fetch('https://mesa/fila/vivo?todas=1'); return json(Object.assign({}, await r.json(), { fora: await jogandoFora(env, true) }), 200, origin);
      }
      if (url.pathname === '/vivo/mesas' && req.method === 'GET') return json(Object.assign({}, await daFila(env, '/fila/vivo'), { fora: await jogandoFora(env) }), 200, origin);
      if (url.pathname === '/vivo/conta' && req.method === 'POST') return await vivo.conta(req, env, origin, H);
      if (url.pathname === '/caixa' && req.method === 'GET') return await caixaLista(env, origin);   // 3.41
      if (url.pathname === '/avisos/chave' && req.method === 'GET') return json({ chave: env.VAPID_PUBLIC || null }, env.VAPID_PUBLIC ? 200 : 503, origin);
      if (url.pathname === '/avisos/inscrever' && req.method === 'POST') return await avisosInscrever(req, env, origin);
      if (url.pathname === '/avisos/cancelar' && req.method === 'POST') return await avisosCancelar(req, env, origin);
      if (url.pathname === '/avisos/jogou' && req.method === 'POST') return await avisosJogou(req, env, origin);
      if (url.pathname === '/dono/avisos' && req.method === 'GET') return await donoAvisos(req, env, origin);
      if (url.pathname === '/dono/avisos/enviar' && req.method === 'POST') return await donoAvisosEnviar(req, env, origin);
      if (url.pathname === '/dono/mensagens' && req.method === 'GET') return await listarMensagens(req, env, origin, url);
      if (url.pathname === '/dono/relatorio' && req.method === 'GET') return await donoRelatorio(req, env, origin, { json, ehDono });   // 13/11
      if (url.pathname === '/dono/robo' && req.method === 'GET') return await donoRobo(req, env, origin, { json, ehDono });   // 13/11
      if (url.pathname === '/dono/robo/voltar' && req.method === 'POST') return await donoRoboVoltar(req, env, origin, { json, ehDono });
      if (url.pathname === '/dono/aparelho' && req.method === 'POST') return await donoAparelho(req, env, origin);   // 11/11
      const mr = url.pathname.match(/^\/dono\/mensagens\/(\d+)\/responder$/);   // 12/11: resposta do dono vai para o app
      if (mr && req.method === 'POST') return await donoResponder(req, env, origin, H, Number(mr[1]));
      const m = url.pathname.match(/^\/dono\/mensagens\/(\d+)$/);
      if (m && req.method === 'POST') return await mudarStatus(req, env, origin, Number(m[1]));
      return json({ erro: 'nao-encontrado' }, 404, origin);
    } catch (e) {
      // Registro do erro (só o caminho e a mensagem, sem dados de jogador) para enxergar a causa nos logs.
      try { console.error('falha', url.pathname, (e && e.name) || '', String((e && e.message) || e).slice(0, 300)); } catch (x) {}
      try { ctx.waitUntil(anotarFalha(env, url.pathname, (e && e.message) || e).catch(() => {})); } catch (x) {}   // 25/12: repetiu, avisa o dono
      return json({ erro: 'servidor' }, 500, origin);
    }
  },
  // Agendado (Cron do Cloudflare): lembretes no fim da tarde de Manaus (e a leitura diária que mantém a chave do Asaas ativa).
  // 3.37.2: de manhã (9h às 11h em Manaus) só os avisos de evento (data especial, Desafio, Rei da Calçada).
  async scheduled(evento, env, ctx) {
    const hora = new Date((evento && evento.scheduledTime) || Date.now()).getUTCHours();
    // 10/11: sexta às 20h (Manaus) só para a Sexta da Calçada e o começo da Copa
    // 13/11: pela hora (UTC) e não pelo texto do cron: sábado 0h (sexta 20h em Manaus) e sexta 16h-19h (12h-15h em Manaus)
    // só fazem a rotina dos eventos (as rodadas de todo dia são às 13-15h e 21-23h UTC, nunca nessas horas)
    const dow = new Date((evento && evento.scheduledTime) || Date.now()).getUTCDay();
    // 13/11: quinta 0h UTC (quarta 20h em Manaus) e quarta 16h-19h UTC (12h-15h em Manaus): avisos da Quarta dos Amigos
    // 17/11: segunda 16h-19h UTC (12h-15h em Manaus): aviso da Segunda é de Lei. 08/12: terça 0h UTC (segunda 20h em Manaus), quando ela começa
    // 01/12: terça 16h-19h UTC (12h-15h em Manaus) e quarta 0h UTC (terça 20h em Manaus): avisos do Intervalo da Facul
    if ((dow === 6 && hora === 0) || (dow === 5 && hora >= 16 && hora <= 19) || (dow === 4 && hora === 0) || (dow === 3 && hora >= 16 && hora <= 19) || (dow === 1 && hora >= 16 && hora <= 19) || (dow === 2 && hora >= 16 && hora <= 19) || (dow === 3 && hora === 0) || (dow === 2 && hora === 0) || (dow === 5 && hora === 0) || (dow === 4 && hora >= 16 && hora <= 19)) {   // 21/12: sexta 0h UTC (quinta 20h em Manaus) e quinta 16h-19h UTC: avisos da Quinta das Duplas
      ctx.waitUntil(rotinaEventos(env)); return; }
    ctx.waitUntil(rotinaEventos(env));   // 10/11: Copa (apuração e avisos), Sexta da Calçada e tempo de casa
    ctx.waitUntil(rede.limparRede(env).catch(() => {}));   // 23/12
    ctx.waitUntil(limparFalhas(env));   // 25/12
    ctx.waitUntil(limparNumeros(env));   // 03/11: acessos por hora guardados por 60 dias
    if (hora === 13) ctx.waitUntil(relatorioDiario(env).catch(() => {}));   // 13/11: 9h em Manaus: o relatório de ontem no celular do dono
    ctx.waitUntil(alertas(env).catch(() => {}));   // 13/11: pagamentos parados ou movimento baixo
    ctx.waitUntil(completarPagadores(env, 80).catch(() => {}));   // 22/12: completa, aos poucos, quem pagou os pedidos antigos
    ctx.waitUntil(auditarAssinaturas(env).catch(() => {}));   // 01/12 (dono): cada assinatura conferida no Asaas uma vez por dia (6 por rodada)
    if (hora >= 12 && hora < 18) { ctx.waitUntil((async () => { try { await lembreteDaData(env, EVENTO_POR_RODADA.manha); } catch (e) {} try { await reajustesPendentes(env); } catch (e) {} })()); return; }
    ctx.waitUntil((async () => { try { await reajustesPendentes(env); } catch (e) {} try { await lembretesPlano(env); } catch (e) {} try { await lembreteDaData(env, EVENTO_POR_RODADA.tarde); } catch (e) {} try { await fotos.moderarPendentes(env); } catch (e) {} try { await turmas.fecharDesafio(env); } catch (e) {} try { await manterChaveAsaas(env); } catch (e) {} try { await vivo.limparVivo(env); } catch (e) {} try { await limparVistos(env); } catch (e) {} try { await presenca.limparPresenca(env); } catch (e) {} await lembretesDoDia(env);  try { await rk.limparRanking(env); } catch (e) {} })());
  }
};
export { lembretesDoDia, lembretesPlano, lembreteDaData, avisosDeEvento, rotinaEventos, eventoNoSino };
export default PRINCIPAL;
export const Perto = fazPerto(PRINCIPAL);   // 25/12: o atendimento perto do banco (perto.js)
