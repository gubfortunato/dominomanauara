// Mesa online do Dominó Manauara: um Durable Object por mesa (código de 5 números).
// O servidor guarda as pedras e aplica as regras; cada celular só recebe a própria mão.
// Cadeiras vazias viram robôs da turma do bairro; quem cai da internet tem o lugar guardado
// e, se demorar na vez dele, um robô joga por ele até voltar.
// Mesa rápida: um objeto à parte (nome "fila") junta quem quer jogar com qualquer um. As mesas públicas
// começam sozinhas depois de uma espera curta (robôs nas cadeiras vazias) e quem chega depois entra no lugar de um robô.
import { newGame, startHand, legalMoves, applyMove, applyPass, nextHand, botChoose, reacaoRobo, tkey, nomeOfensivo, BOT_NAMES, pedirPonto, escolherCinco, anunciarQuatro, anunciarRobos } from './motor.js';
import { nivelDoador, cortesiaDe } from './pagamentos.js';
import { fotoPublica } from './fotos.js';
import { pontuar, nomeDaTurma, apelido as apelidoNaTurma, edicao, campeaDesafioAte, avisarConfronto } from './turmas.js';
import { vitoriaCarnaval } from './carnaval.js';
import { somarVivo } from './vivo.js';
import { somarRanking, reiDaSemana, anotarAbandono, campeaoDoMes } from './ranking.js';
import { anotarEncontros, naoJuntos } from './rede.js';   // 23/12: quem jogou com quem
import { chaveHall } from './chaves.js';
import { anotarDuelo } from './duelos.js';   // 25/11: o placar do Duelo entre sócios
import { bloqueado, bloqueioPorBurla, visto, apelidoBarrado, exigeApp, appAberto, anotarRitmo, RAPIDA_MS, pegaPeloApelido } from './bloqueio.js';
import { PAPO, limparPapo, tamanho, papoRuim } from './papo.js';
import { anotarCodigoErrado } from './codigos.js';
import { campeaoAte } from './copa.js';   // 10/11: o campeão da Copa dos Sócios (troféu na mesa e a mesa do campeão)
import { VOZ, transcrever } from './voz.js';
import { limitesValem, limitesAgora, diaBR, usoDoDia, somarUso, podeJogar, LIMITE, tipoRapida, limiteRapida, aparelhoDesde, limiteHerdado, limiteDoIrmao, anotarLimite, mesasDoDia, bonusConfig, natalNoAr, reveillonNoAr, teatroNoAr, meioLivre } from './planos.js';
import { limitePessoa, nomeComum, anotarSocioRede } from './pessoa.js';
import { nomeChave } from './planos.js';
import { quartaValendo, contarQuarta, anotarConvite, anotarQuarta } from './quarta.js';
import { pesosRobo } from './robo.js';   // 13/11: robô treinado toda noite
import { segundaValendo, anotarSegunda } from './segunda.js';
import { intervaloValendo, anotarIntervalo, INTERVALO_ALVO } from './intervalo.js';   // 01/12: Intervalo da Facul
import { hhValendo, anotarHH } from './hh.js';   // 16/12: Placar do Happy Hour
import { sabadoValendo, anotarSabado, campeaoDoSabado, torneioDeHoje } from './sabado.js';   // 17/11: Sábado dos Torneios   // 17/11: Segunda é de Lei
import { sextaValendo, anotarSexta } from './sexta.js';
import { anotarDuplas, QUINTA_ALVO, QUINTA, quintaValendo, chaveDupla, quintaAlarme, quintaEntrar, quintaStatus, quintaSair, quintaResultado, quintaFechou, quintaTurma } from './quinta.js';   // 08/12: Quinta das Duplas   // 13/11: Placar da Sexta   // 12/11: Quarta dos Amigos
// 3.38.2: na Calçada, apelido que o filtro passou a barrar (de quem entrou antes) aparece como "Jogador"
const nomeVisivel = c => !c.bot && nomeOfensivo(c.nome) ? 'Jogador' : c.nome;

// 03/12 (dono: "acho que está rápido demais"; no servidor, gente leva ~7 s por jogada e o robô levava sempre 3 s): o robô
// pensa como gente. Com uma jogada só, ~2,5 s; com escolha, 3,5 a 5 s; nas duas últimas pedras, um pouco mais. Média perto
// de 4 s. O jogo offline usa a mesma conta.
// 08/12 (dono: "o jogador precisa ter tempo para analisar o jogo e pensar"): um pouco mais devagar. Com uma jogada só, 3 a
// 3,8 s; com escolha, 4,8 a 7 s; nas duas últimas pedras, mais 0,8 s. Média perto de 5,5 s (era perto de 4 s).
function pensaRobo(G, p) {
  const n = legalMoves(G, p).length;
  let ms = n <= 1 ? 3000 + Math.random() * 800 : 4800 + Math.random() * 2200;
  if (((G.hands && G.hands[p]) || []).length <= 2) ms += 800;
  return ms;
}
const VEZ_PADRAO = 25;   // 21/12 (dono: "reduzir o tempo das jogadas de 30 para 25 segundos"): segundos por jogada (08/12: eram 30)
const VEZ_OPCOES = [15, 20, VEZ_PADRAO];   // 15/12: segundos por jogada que quem criou a mesa com os amigos pode escolher
const TEMPO = {
  jogada: 3000,      // robô: espera antes de jogar (igual ao jogo offline). 24/11 (sugestão de jogador, aprovada pelo dono): era 4,5 s
  torneio: VEZ_PADRAO * 1000,    // modo torneio: tempo de cada jogada; passou, o robô joga pela pessoa
  vez: VEZ_PADRAO * 1000,        // 3.41 (pedido do dono): toda jogada online tem o relógio à vista; passou, o robô joga pela pessoa. 21/12 (dono): 25 s (08/12: 30 s)
  passe: 3000,       // robô: espera antes de passar (24/11: era 3 s; 03/12: 2,5 s, com o robô pensando como gente; 08/12: 3 s de novo)
  semPedra: 2600,    // pessoa sem pedra que encaixe: passa sozinha
  distribuir: 4300,  // tempo da animação de embaralhar e distribuir no celular
  reembaralhar: 3600,   // 24/11: mão com 5 carroças: o aviso (1,7 s) e a segunda volta do embaralhar, à vista de todos
  ausente: 10000,    // 18/11 (sugestão de jogador): pessoa sem conexão: o robô joga por ela em 10 s (antes, os 20 s de todo mundo)
  leitura: 22000,   // 18/11 (sugestão de jogador): fim da mão: a próxima começa quando todos tocarem em Pronto, ou em 20 s (a janela abre uns 2 s depois da última pedra)
  leituraPartida: 47000,   // 18/11: no fim da partida, 30 s. 08/12 (auditoria; aprovado pelo dono): 45 s, para quem está vendo a festa não perder a revanche
  largou: 90000,     // 28/10: sem conexão por 1 min e meio no meio do jogo: um robô da turma entra no lugar (com aviso)
  conferir: 60000,   // vez de uma pessoa conectada: confere de novo se ela continua lá
  espera: 20000,     // mesa rápida: espera por mais gente antes de começar com robôs
  esperaDupla: 12000,   // 21/12: Quinta das Duplas: a dupla de amigos espera pouco por outra dupla; depois, a turma do bairro completa
  cheia: 2500,       // mesa rápida completa: começa logo (dá tempo de ver quem sentou)
  sentaRobo: 5000,   // (mesas abertas antes da troca) faltando 5 s, a turma começa a sentar
  entreRobos: 1300,  // (mesas abertas antes da troca) intervalo entre um robô e outro
  vazia: 180000      // 3.25: fim de mão sem nenhuma pessoa conectada: espera 3 min e encerra a mesa
};
const FILA = { mesas: 20, idade: 60 * 60 * 1000 };   // mesas rápidas lembradas pela fila e por quanto tempo
// 28/10: quadro das mesas na fila: vale 30 min sem notícia, some depois de 3 h, até 80 mesas; a mesa repete a cada 5 min jogando
const QUADRO = { validade: 30 * 60000, guarda: 3 * 3600000, max: 80, renova: 5 * 60000 };
const SILENCIO = 50000;
const TEMPO_SEGUIDOS = 2;   // 24/11 (sugestão de jogadores, aprovada pelo dono): vezes seguidas sem jogar para um robô da turma assumir a cadeira. 24/12 (dono): 2 (eram 3)
const CINCO_MS = 20000;   // 09/12 (regra das carroças): quem tirou 5 carroças tem 20 s para escolher; sem escolha, mistura de novo
// 16/12 (jogador: "joguei fazendo branco pro parceiro, depois o jogo mudou minha pedra pra 3 dizendo que demorei"): o relógio do
// celular chega atrasado (o tempo da internet na ida do aviso) e a jogada também leva um tempo para chegar; quem jogava no último
// segundo do relógio dele chegava depois do fim aqui, e a turma já tinha jogado. O servidor espera mais um pouco depois do zero do
// relógio que aparece (o relógio mostra 25 s)
const FOLGA_VEZ = 2500;
const TEMPO_TOLERADO = 3;   // 03/11: quantas vezes por partida quem está conectado pode passar do tempo da jogada sem a partida deixar de contar
const REACAO = { intervalo: 2000, porMinuto: 8, maior: 60 };   // 23/12: +2 frases do dono (eram até 58). 22/12: +1 (eram até 57). 08/12: +2 frases do dono (eram até 55).   // 02/12: +5 falas do Luiz (eram até 50). 01/12: +4 falas de Natal (eram até 46). 25/11: +2 frases do dono (eram até 44). 24/11: 12 reações novas (eram até 33)   // reações: só o número de uma frase pronta, nunca texto              // sem sinal do celular há 50 s: conta como desconectado
const VIDA = 24 * 60 * 60 * 1000;    // a mesa some 24 h depois da última ação
const ASSISTIR_MAX = 30;           // 3.28: quantas pessoas podem assistir a mesma mesa

// Mesa (tema) escolhida por quem criou: todo mundo joga nela. Só o nome curto (madeira, ponte, teatro...).
// Nível do jogador (1 a 50, vem do aparelho; não muda nada no jogo, só aparece no cartão). Robô ganha um nível
// parecido com o de gente: quase sempre baixo ou médio, às vezes alto.
const nivelOk = v => { const n = Math.floor(Number(v)); return n >= 1 && n <= 50 ? n : 1; };
const nivelRobo = () => 1 + Math.floor(Math.pow(Math.random(), 1.8) * 24);
// 23/12: a chave pública de quem está na cadeira (a mesma do Hall da Fama), para o Cartão do jogador. A conta é assíncrona: na 1ª vista
// ela ainda não está pronta e vai na seguinte
const KDE = new Map();
function kDe(id) {
  if (!id) return null;
  if (!KDE.has(id)) { if (KDE.size > 400) KDE.clear(); KDE.set(id, null); chaveHall(id).then(k => KDE.set(id, k)).catch(() => KDE.delete(id)); }
  return KDE.get(id) || null;
}
const temaOk = v => typeof v === 'string' && /^[a-z][a-z0-9]{2,15}$/.test(v) ? v : null;   // manaus357 tem número
// 28/10 (pedido do dono): o desenho da mesa é sorteado por igual entre todas — a cada mesa nova e a cada partida nova
// (sem repetir o da partida anterior). Quem criou continua trocando como sempre; trocou, fica a escolha dele.
// (De fora: a Manaus 357, que é prêmio da Copa. 14/11: a Igreja de São Sebastião entrou, agora é o ano todo.)
const TEMAS = ['madeira', 'garantido', 'caprichoso', 'encontro', 'feltro', 'pontanegra', 'acai', 'ponte', 'rionegro',   // 14/11: a Açaí de desenho (acairoxo) saiu
  'tucuma', 'arena', 'mercado', 'vitoria', 'calcadao', 'centro', 'relogio', 'teatro', 'palacio', 'chamine',   // 11/11: a Anavilhanas saiu (pedido do dono)
  'arara', 'boto', 'beiradao', 'barco', 'skylinenoite',   // 28/10: Manaus Skyline
  'roxoacai', 'floresta', 'pordosol',   // 03/11: Cor de Açaí, Floresta e Sol de setembro
  'solimoes',   // 01/12: Rio Solimões (cor lisa)
  'araraazul', 'tucano', 'peixeboi',   // 04/11: Arara-Azul, Tucano e Peixe-boi
  'pianoblack',   // 10/11: Black Piano (a Branca saiu no mesmo dia, pedido do dono); 17/11: a Amazonas saiu (vai ser refeita)
  'metropole',   // 11/11: Metrópole da Amazônia
  'palacete', 'onca',   // 13/11: Palacete Provincial e Onça-pintada (a Curumins saiu no mesmo dia, pedido do dono)
  'pirarucu', 'tucunare', 'tambaqui',   // 14/11: Pirarucu, Tucunaré e Tambaqui
  'igreja',   // 14/11: Igreja de São Sebastião, agora o ano todo
  'guarana',   // 17/11: Guaraná
  'flutuantes',   // 17/11: Flutuantes no rio
  'justica',   // 18/11: Palácio da Justiça
  'pupunha',   // 25/11: Pupunha
  'cachoeira', 'catedral', 'tacaca', 'sauim', 'cuias', 'alfandega', 'aruma',   // 09/12: 7 mesas novas dos sócios (ilustrações do dono)
  'palco',   // 16/12: Palco do Teatro (o Teatro Amazonas por dentro)
  'boteco', 'plastico', 'mesadebar', 'muiracatiara',   // 23/12: os tampos (ilustrações do dono)
  'pontedeferro',   // 25/12: Ponte de ferro (ilustração do dono)
  'papagaio',   // 25/12: Céu de papagaio (cenário do dono)
  'ruagastro',   // 30/12: Rua Gastronômica (pintura do dono)
  'jiujitsu',   // 25/12: homenagem ao jiu-jitsu amazonense (ilustração do dono)
  'calcadabairro', 'preguica',   // 23/12: Calçada do bairro e Bicho-preguiça (ilustrações do dono)
  'amazonas',   // 23/12: de volta (ilustração do dono, com os rios)
  'manaos',   // 23/12: Manáos (o bonde da belle époque, ilustração do dono)
  'sumauma', 'palafitas', 'anavilhanas'];   // 16/12: mais 3 mesas dos sócios (ilustrações do dono)
// 28/10 (regras do dono): a partir de 5/11, a mesa com os amigos de quem não é sócio só usa as mesas grátis (Madeira,
// Vermelha e Azul): no sorteio e na troca. Na mesa rápida o sorteio continua entre todas.
export const TEMAS_GRATIS = ['madeira', 'garantido', 'caprichoso'];
const TEMAS_FORA = ['manaus357', 'branca', 'anavilhanas'];   // mesas que saíram do jogo (app antigo ainda pode pedir)
// 05/11 (pedido do dono): de 5/11 a 19/11, mais 2 mesas grátis por dia (planos.js, mesasDoDia)
// 18/11 (Natal): de 1º a 25/12, a mesa de Natal é de graça e entra no sorteio; fora disso, não vale
const temasAgora = () => TEMAS.concat(natalNoAr() ? ['natal'] : [], reveillonNoAr() ? ['reveillon'] : []);   // 25/11: e a do Réveillon
const temasGratis = () => TEMAS_GRATIS.concat(mesasDoDia(), natalNoAr() ? ['natal'] : [], reveillonNoAr() ? ['reveillon'] : [], teatroNoAr() ? ['teatro'] : []);
// 15/12 (dono: "voltar o sorteio das mesas como era antes. Todas as mesas"): a mesa nova e cada partida nova sorteiam entre
// todas as mesas liberadas, sem repetir a de agora (como era até 09/12)
const sortearTema = (atual, so) => { const l = (so || temasAgora()).filter(t => t !== atual); return l[Math.floor(Math.random() * l.length)]; };
const limpa = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]/g, '').replace(/\s+/g, ' ').trim().slice(0, max);

// Ranking (3.29; 3.37): quem conta na partida que acabou — só quem jogou a partida inteira (sem robô no lugar). Para os
// pontos (3.37), "gente" diz se tinha pelo menos uma pessoa do outro lado que também jogou a partida inteira, e
// "oponente" é o código dela (o menor, se forem duas), para o limite de partidas por dia contra a mesma pessoa.
export function quemContaNoRanking(m, vencedor) {
  const inteiro = p => { const c = m.cad[p]; return !!(c && !c.bot && !c.saiu && c.id && m.naPartida && m.naPartida[p] === c.id && !(m.robo && m.robo.partida[p])); };
  const quem = [];
  m.cad.forEach((c, p) => {
    if (!inteiro(p)) return;
    // 15/12 (NPS): o parceiro começou a partida e saiu (ou a turma jogou por ele): se a dupla perdeu, a derrota não conta pra quem ficou
    const q = (p + 2) % 4;
    if (p % 2 !== vencedor && m.naPartida && m.naPartida[q] && !inteiro(q)) return;
    const ops = [0, 1, 2, 3].filter(q => q % 2 !== p % 2 && inteiro(q)).map(q => m.cad[q].id).sort();
    quem.push({ id: c.id, nome: c.nome, av: c.av, nv: c.nv, menor: !!c.menor, ganhou: p % 2 === vencedor, gente: ops.length > 0, oponente: ops[0] || null });
  });
  return quem;
}
// 10/11 (pedido do dono, ideia de um jogador: "que tal punir quem sai da mesa? muito chato ficar jogando com robô"):
// quem começou a partida e não estava mais na cadeira quando ela acabou (saiu, ou a conexão caiu e não voltou até o fim)
// abandonou. Conta como derrota contra pessoas no ranking e na Copa (-1). Só vale se havia outra pessoa na partida:
// largar uma mesa só com a turma do bairro não prejudica ninguém. Quem cai e volta antes do fim não perde nada.
export function quemAbandonou(m) {
  if (!m || !m.naPartida) return [];
  const info = m.naPartidaInfo || [], out = [];
  m.naPartida.forEach((id, p) => {
    if (!id) return;
    const c = m.cad[p];
    if (c && !c.bot && !c.saiu && c.id === id) return;   // continua (ou voltou) na cadeira
    const outros = m.naPartida.map((x, q) => q !== p && x && x !== id ? x : null).filter(Boolean).sort();
    if (!outros.length) return;
    const i = info[p] || {};
    const adv = m.naPartida.map((x, q) => q % 2 !== p % 2 && x && x !== id ? x : null).filter(Boolean).sort();
    out.push({ id, nome: i.nome || 'Jogador', av: i.av || null, nv: i.nv || 1, menor: !!i.menor, ganhou: false, gente: true, oponente: adv[0] || outros[0], abandono: true });
  });
  return out;
}
// 24/11 (uma mesa por vez): a mesma pessoa em outro aparelho = o mesmo apelido na mesma internet (rede do dia), em resumo;
// nome comum fica de fora (dois "Carlos" na mesma casa jogam cada um na sua mesa)
export async function chavePessoa(nome, rede) {
  const n = nomeChave(nome);
  if (!rede || !n || nomeComum(n)) return null;
  const h = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(n + '|' + rede)));
  return [...h.slice(0, 8)].map(b => b.toString(16).padStart(2, '0')).join('');
}
// a outra mesa em que a pessoa está sentada e conectada (pergunta à fila e confirma com a própria mesa); erro: deixa entrar
export async function outraMesaDe(env, id, pe, exceto) {
  if (!id && !pe) return null;
  try {
    const fila = env.MESA.get(env.MESA.idFromName('fila'));
    const r = await (await fila.fetch('https://mesa/fila/onde', { method: 'POST', body: JSON.stringify({ id: id || '', pe: pe || '', exceto: exceto || '' }) })).json();
    for (const x of (r && r.mesas) || []) {
      const o = await (await env.MESA.get(env.MESA.idFromName(x.codigo)).fetch('https://mesa/ocupado', { method: 'POST', body: JSON.stringify({ id: id || '', pe: pe || '' }) })).json();
      if (o && o.ocupado) return o;
    }
  } catch (e) {}
  return null;
}
export async function liberarEm(env, codigo, id, pe) {
  try { await env.MESA.get(env.MESA.idFromName(codigo)).fetch('https://mesa/liberar', { method: 'POST', body: JSON.stringify({ id: id || '', pe: pe || '' }) }); } catch (e) {}
}
// 02/12 (tirar pedra no ganha-chama): duas pedras diferentes do jogo de 28, sorteadas, de pontos diferentes (empate: tiram de novo)
function tirarPedras() {
  const todas = []; for (let a = 0; a <= 6; a++) for (let b = 0; b <= a; b++) todas.push([a, b]);
  const sorte = n => crypto.getRandomValues(new Uint32Array(1))[0] % n;
  for (;;) { const i = sorte(28); let j = sorte(27); if (j >= i) j++; const x = todas[i], y = todas[j]; if (x[0] + x[1] !== y[0] + y[1]) return [x, y]; }
}
export class Mesa {
  constructor(ctx, env) {
    this.ctx = ctx; this.env = env; this.m = null; this.reacoes = {}; bonusConfig(env);
    this.papo = []; this.papoRitmo = {}; this.denuncias = {}; this.denunciadas = new Set();   // 3.42: papo da mesa
    this.vozRitmo = {}; this.vozes = new Map(); this.ouvirRitmo = {};   // 10/11: áudio no papo (voz.js)
    // TEMPO_FATOR só existe no teste local (acelera os robôs); no Cloudflare vale 1
    const f = Number(env && env.TEMPO_FATOR) || 1;
    this.cacheVivo = Number(env && env.CACHE_VIVO_MS) || Math.max(3000, 15000 * Math.min(1, f));   // 27/10: lista das mesas guardada por 15 s (no teste, menos)
    this.T = Object.fromEntries(Object.entries(TEMPO).map(([k, v]) => [k, v * f]));
    this.T.vez = TEMPO.vez * (Number(env && env.VEZ_FATOR) || 1);   // 3.41: nos testes, os 20 s da vez só encurtam com VEZ_FATOR
    // "ping" responde sozinho, sem acordar a mesa (economiza)
    try { ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); } catch (e) {}
    ctx.blockConcurrencyWhile(async () => { this.m = (await ctx.storage.get('m')) || null; this.papo = (await ctx.storage.get('papo')) || []; });
  }

  // ---------- Entrada HTTP (chamada pelo Worker) ----------
  async fetch(req) {
    const url = new URL(req.url);
    if (url.pathname === '/criar' && req.method === 'POST') return this.criar(await req.json());
    if (url.pathname === '/reservar' && req.method === 'POST') return this.reservar(await req.json());
    if (url.pathname === '/dupla-parceiro' && req.method === 'POST') return this.duplaParceiro(await req.json());   // 08/12: dupla na mesa rápida
    if (url.pathname === '/dupla-avisar' && req.method === 'POST') return this.duplaAvisar(await req.json());
    if (url.pathname === '/fila' && req.method === 'POST') return this.naFila(await req.json());
    // 08/12: Quinta das Duplas (a fila é a Mesa de nome "quinta"; cada mesa da Quinta é uma Mesa com m.quinta)
    // 21/12: a Quinta nova, sem fila: a dupla senta junta na mesa de outra dupla (ou de quem espera gente)
    if (url.pathname === '/reservar-par' && req.method === 'POST') return this.reservarPar(await req.json());
    if (url.pathname === '/fila/juntar' && req.method === 'POST') return Response.json(await this.juntarDuplas(await req.json()));
    if (url.pathname === '/fila/status') return Response.json(await this.statusFila());
    if (url.pathname === '/fila/ver') return Response.json(await this.mesaPeloVer(url.searchParams.get('t')));   // 10/11
    if (url.pathname === '/fila/vivo') return Response.json(await this.mesasAoVivo(!!url.searchParams.get('todas')));
    if (url.pathname === '/fila/ativa' && req.method === 'POST') return Response.json(await this.mesaAtiva(await req.json()));
    if (url.pathname === '/expulsar' && req.method === 'POST') return Response.json(await this.expulsar(await req.json()));
    if (url.pathname === '/fila/onde' && req.method === 'POST') return Response.json(await this.ondeEsta(await req.json()));   // 24/11: uma mesa por vez
    if (url.pathname === '/ocupado' && req.method === 'POST') return Response.json(this.ocupado(await req.json()));
    if (url.pathname === '/liberar' && req.method === 'POST') return Response.json(await this.liberar(await req.json()));
    if (url.pathname === '/info' && url.searchParams.get('vivo')) return Response.json(this.infoVivo());
    if (url.pathname === '/info') {
      const m = this.viva(), id = url.searchParams.get('id');
      return Response.json(m ? Object.assign({ existe: true, fase: m.fase, publica: !!m.publica, dupla: !!m.paraDupla || undefined, humanos: m.cad.filter(c => c && !c.bot).length, livres: m.cad.filter((c, k) => !c || (c.bot && !c.saiu && !this.reservada(k))).length },
        id ? { meu: this.jaNaMesa(id) } : {}) : { existe: false });   // 10/11: meu = já está sentado ou na fila (rede travada ainda volta)
    }
    if ((req.headers.get('upgrade') || '').toLowerCase() === 'websocket') {
      const par = new WebSocketPair();
      const [cli, srv] = Object.values(par);
      this.aceitar(srv, req.headers.get('x-rede'), req.headers.get('x-cod'), req.headers.get('x-trava'), req.headers.get('x-so-assistir') === '1');
      return new Response(null, { status: 101, webSocket: cli });
    }
    return new Response('nao-encontrado', { status: 404 });
  }
  aceitar(ws, rede, cod, trava, so) {
    this.ctx.acceptWebSocket(ws);
    ws.serializeAttachment({ id: null, visto: Date.now(), rede: /^[0-9a-f]{24}$/.test(String(rede || '')) ? rede : null,   // 28/10: resumo da rede (planos)
      cod: /^[0-9a-f]{24}:\d{5}$/.test(String(cod || '')) ? cod : null,   // 10/11: para anotar número de mesa errado (codigos.js)
      trava: trava === '1', so: !!so });   // 10/11: so = entrou pelo "Ao vivo no Desafio": só assiste, nunca senta   // 10/11: rede que errou muitos números: só volta quem já está na mesa (sentado, na fila ou com o robô no lugar)
  }
  jaNaMesa(id) {
    const m = this.m; if (!m || !id) return false;
    return m.cad.some(c => c && (c.id === id || c.lugarDe === id)) || (m.fila || []).some(c => c.id === id) || this.chegandoDe(id) >= 0;   // 25/11: e quem espera a próxima mão
  }
  // 24/12 (dono): quem bloqueia não cai mais na mesma mesa rápida com a pessoa. l = os códigos de quem não pode estar junto
  temAlguemDe(l) {
    const m = this.m; if (!m || !Array.isArray(l) || !l.length) return false;
    const s = new Set(l), aqui = m.cad.filter(Boolean).map(c => c.bot ? c.lugarDe : c.saiu ? null : c.id).concat(Object.values(m.chegando || {}).map(c => c && c.id), m.guarda ? [m.guarda.id] : []);
    return aqui.some(x => x && s.has(x));
  }
  // 25/11: quem chegou no meio da mão e espera a próxima para sentar (a cadeira continua com o robô até lá)
  chegandoDe(id) { const c = this.m && this.m.chegando; if (!c || !id) return -1; const k = Object.keys(c).find(x => c[x] && c[x].id === id); return k == null ? -1 : Number(k); }
  reservada(k) { return !!(this.m && this.m.chegando && this.m.chegando[k]); }
  // 25/11 (pedido do dono): mesa rápida com confronto do Desafio das Confrarias rolando: ninguém senta no meio da partida
  fechadaConfronto() { const m = this.m; return !!(m && m.publica && m.fase === 'jogo' && m.G && edicao(this.env).aberto && this.confronto()); }
  jaJa() { return Math.min(this.T.espera, 5000); }   // 25/11: "jogar agora": a mesa rápida começa em até 5 s
  // 21/12: Quinta das Duplas na mesa rápida
  naQuinta() { return !!(this.m && this.m.publica && !this.m.quinta && quintaValendo(this.env)); }
  ehGente(k) { const c = this.m.cad[k]; return !!(c && !c.bot && !c.saiu && c.id); }
  // o lado w (cadeiras w e w+2) está vazio ou com a turma do bairro, sem cadeira prometida nem guardada para ninguém
  ladoLivre(w) {
    const m = this.m, gd = m.guarda && m.guarda.ate > Date.now() ? m.guarda.p : -1;
    return [w, w + 2].every(k => (!m.cad[k] || (m.cad[k].bot && !m.cad[k].lugarDe)) && !this.reservada(k) && k !== gd);
  }
  // quem senta entre uma partida e outra não precisa tocar em Revanche para ficar
  jaPronto(p) { const m = this.m; if (m.prontosSeq !== m.seq) { m.prontosSeq = m.seq; m.prontos = []; } if (!m.prontos.includes(p)) m.prontos.push(p); }
  primeiraMao() { const G = this.m && this.m.G; return !!G && ((G.handNo || 1) <= 1 || this.entrePartidas()); }
  entrePartidas() { const G = this.m && this.m.G; return !!(G && G.phase === 'handEnd' && G.result && G.result.matchWinner != null); }
  viva() { return this.m && this.m.ultimo > Date.now() - VIDA ? this.m : null; }

  async criar(b) {
    if (this.viva()) return Response.json({ erro: 'ocupado' }, { status: 409 });
    const quem = this.pessoa(b);
    if (!quem) return Response.json({ erro: 'dados' }, { status: 400 });
    if (b.uso && b.uso.dia) quem.uso = { dia: String(b.uso.dia), partidas: Number(b.uso.partidas) || 0, desafios: Number(b.uso.desafios) || 0 };   // planos (28/10; 04/11: desafios)
    if (Number(b.outros) > 0) quem.outros = Number(b.outros) | 0;   // 12/11: somou partidas de outro aparelho da pessoa
    quem.apoiador = !!b.apoiador;
    const agora = Date.now();
    this.m = { codigo: limpa(b.codigo, 5), criada: agora, ultimo: agora, fase: 'espera', seq: 0, dono: quem.id,
      cad: [quem, null, null, null], G: null, proximo: null, turnoDesde: agora, porRobo: null,
      publica: !!b.publica, daSocio: !b.publica && !!b.apoiador, paraDupla: (!b.publica && b.paraDupla) ? true : undefined, vs: !b.publica && b.desafio ? limpa(b.desafio, 40) : null, iniciaEm: b.publica ? agora + (b.agora ? this.jaJa() : this.T.espera) : null, tema: sortearTema(null, !b.publica && limitesValem(this.env) && !b.apoiador ? temasGratis() : null), temaSorteado: true };   // 28/10
    // 08/12 (dono, sugestão de jogador: "eu e meu irmão queremos jogar juntos contra outras duplas"): dupla na mesa rápida. Quem
    // criou senta na cadeira 0 e a da frente (2) fica guardada para o parceiro por 1 minuto; as outras duas são de quem chegar
    if (this.m.publica && /^[a-z0-9-]{8,40}$/i.test(String(b.duplaCom || '')) && String(b.duplaCom) !== quem.id) this.m.guarda = { p: 2, id: String(b.duplaCom), ate: agora + 60000 };
    if (this.m.guarda && quintaValendo(this.env)) this.m.iniciaEm = agora + this.T.esperaDupla;   // 21/12
    if (this.m.publica) this.m.chegadas = this.sortearChegadas(this.m.iniciaEm);
    if (this.m.publica) this.agendar();
    this.papo = []; this.denunciadas = new Set(); await this.ctx.storage.delete('papo');   // 3.42: mesa nova, papo novo
    this.vozes = new Map(); try { const ks = await this.ctx.storage.list({ prefix: 'au:' }); if (ks.size) await this.ctx.storage.delete([...ks.keys()].slice(0, 128)); } catch (e) {}   // 10/11: e sem áudio da mesa de antes
    await this.salvar();
    return Response.json({ ok: true }, { status: 201 });
  }

  // ---------- Mesa rápida ----------
  // A fila (um objeto só, de nome "fila") procura uma mesa pública esperando gente; se não houver, uma já começada
  // com robô para trocar por gente; se não houver, cria uma nova. Um pedido de cada vez, para ninguém sentar duas vezes.
  naFila(b) {
    const vez = (this.filaVez || Promise.resolve()).then(() => this.procurarMesa(b));
    this.filaVez = vez.catch(() => {});
    return vez.catch(() => Response.json({ erro: 'tente-de-novo' }, { status: 503 }));
  }
  async procurarMesa(b) {
    const quem = this.pessoa(b);
    if (!quem) return Response.json({ erro: 'dados' }, { status: 400 });
    const agora = Date.now();
    let l = ((await this.ctx.storage.get('abertas')) || []).filter(x => agora - x.criada < FILA.idade);
    const mesa = cod => this.env.MESA.get(this.env.MESA.idFromName(cod));
    const fim = async (codigo, nova) => { await this.ctx.storage.put('abertas', l.slice(0, FILA.mesas)); return Response.json({ codigo, nova }, { status: nova ? 201 : 200 }); };
    // 28/10: pelo quadro, pula a mesa que acabou ou que não serve agora (a não ser que a pessoa já esteja nela)
    const q = await this.quadro(), acabaram = this.acabaram || new Set();
    l = l.filter(x => !acabaram.has(x.codigo));
    const evita = new Set(Array.isArray(b.evita) ? b.evita : []);   // 24/12
    const naoServe = (x, so) => {
      const e = q.get(x.codigo), j = e && e.resumo;
      if (!j || agora - e.t >= QUADRO.validade || (Array.isArray(j.ids) && j.ids.includes(String(b.id || '')))) return false;
      // 09/12 (auditoria; aprovado pelo dono): partida já rolando, só se ainda estiver na 1ª mão (quem chega joga a partida inteira);
      // depois disso, a fila procura outra mesa ou abre uma nova
      if (evita.size && Array.isArray(j.ids) && j.ids.some(i => evita.has(i))) return true;
      return j.fase !== so || !j.publica || !(so === 'espera' ? j.vagaEspera : j.vagaJogo) || (so === 'jogo' && !j.mao1);
    };
    // 17/11 (pedido do dono: "o Desafio está meio devagar"): com o Desafio valendo, quem é de Turma vai primeiro para uma
    // mesa com gente de outra Turma, do lado de lá dela (o confronto vale ponto). Não achou: segue como sempre.
    let minha = null;
    if (edicao(this.env).aberto) { try { minha = await nomeDaTurma(this.env, quem.id); } catch (e) {} }
    const ladoContra = x => {
      if (!minha) return null;
      const e = q.get(x.codigo), j = e && e.resumo; if (!j || !Array.isArray(j.tl) || !Array.isArray(j.vl)) return null;
      const w = [0, 1].find(w => j.vl[w] && (j.tl[1 - w] || []).some(t => t !== minha));
      return w == null ? null : w;
    };
    // 01/12 (dono): "abrir uma mesa nova" (na Calçada, mesmo com vaga nas outras): não procura, abre
    // 03/12 (dono: "muitas mesas abertas e muitos lugares nas mesas"): primeiro a mesa com mais gente (antes, da mais nova
    // para a mais antiga, e cada um acabava sozinho com a turma do bairro). Empate: a que espera gente antes da que já joga, e a mais nova
    const gente = x => { const e = q.get(x.codigo), j = e && agora - e.t < QUADRO.validade ? e.resumo : null; return j ? (j.humanos || 0) : 0; };
    // 08/12: dupla na mesa rápida: o parceiro vai direto para a mesa de quem chamou (a cadeira da frente está guardada para ele)
    if (/^\d{5}$/.test(String(b.dupla || ''))) {
      for (const so of ['espera', 'jogo']) {
        const r = await mesa(b.dupla).fetch('https://mesa/reservar', { method: 'POST', body: JSON.stringify(Object.assign({}, b, { so })) });
        if (r.status === 200) return fim(b.dupla, false);
      }
    }
    // 21/12: na Quinta, a dupla de amigos senta do outro lado de quem já está esperando (ou na 1ª mão contra a turma do bairro)
    if (b.duplaCom && Array.isArray(b.duplaPess) && quintaValendo(this.env)) {
      const par = await this.acharPar({ pess: b.duplaPess, evita: b.evita });
      if (par.codigo) return fim(par.codigo, false);
    }
    const fases = b.nova ? [] : ['espera', 'jogo'], cands = [];
    for (const x of l) for (const so of fases) cands.push({ x, so });
    cands.sort((a, c) => gente(c.x) - gente(a.x) || fases.indexOf(a.so) - fases.indexOf(c.so));
    for (const turma of minha ? [true, false] : [false]) {
      for (const { x, so } of cands) {
        {
          if (!l.some(y => y.codigo === x.codigo)) continue;   // acabou ou não serve mais (410)
          if (naoServe(x, so)) continue;
          const lado = turma ? ladoContra(x) : null;
          if (turma && lado == null) continue;
          const r = await mesa(x.codigo).fetch('https://mesa/reservar', { method: 'POST', body: JSON.stringify(Object.assign({}, b, { so }, lado != null ? { lado } : {})) });
          if (r.status === 200) return fim(x.codigo, false);
          if (r.status === 410) l = l.filter(y => y.codigo !== x.codigo);   // acabou ou não serve mais
        }
      }
    }
    for (let k = 0; k < 8; k++) {
      const codigo = String(10000 + Math.floor(Math.random() * 90000));
      const r = await mesa(codigo).fetch('https://mesa/criar', { method: 'POST', body: JSON.stringify({ id: b.id, nome: b.nome, av: b.av, bairro: b.bairro, nv: b.nv, codigo, publica: true, agora: b.agora ? 1 : undefined, duplaCom: b.duplaCom || undefined }) });
      if (r.status === 201) { l.unshift({ codigo, criada: agora }); return fim(codigo, true); }
      if (r.status === 400) return Response.json({ erro: 'dados' }, { status: 400 });
    }
    return Response.json({ erro: 'tente-de-novo' }, { status: 503 });
  }
  // 21/12: Quinta das Duplas: acha uma mesa em que a dupla cabe junta, do outro lado de gente. b.soDupla: só se do outro lado
  // tiver uma dupla inteira (é o caso da dupla que já joga contra a turma do bairro e pode trocar de mesa entre uma partida e outra)
  juntarDuplas(b) {
    const vez = (this.filaVez || Promise.resolve()).then(() => this.acharPar(b));
    this.filaVez = vez.catch(() => {});
    return vez.catch(() => ({ codigo: null }));
  }
  async acharPar(b) {
    const q = await this.quadro(), agora = Date.now(), acabaram = this.acabaram || new Set();
    const l = [...q.values()].filter(x => { const j = x.resumo; return x.codigo !== b.codigo && !acabaram.has(x.codigo) && j && j.publica && j.dl && (b.soDupla ? j.dl === 2 : true) && agora - x.t < QUADRO.validade && (j.fase === 'espera' || j.mao1); });
    l.sort((a, c) => c.resumo.dl - a.resumo.dl || (c.resumo.humanos || 0) - (a.resumo.humanos || 0) || c.t - a.t);
    for (const x of l.slice(0, 8)) {
      try {
        const r = await this.env.MESA.get(this.env.MESA.idFromName(x.codigo)).fetch('https://mesa/reservar-par', { method: 'POST', body: JSON.stringify({ pess: b.pess, evita: b.evita, soDupla: b.soDupla ? 1 : undefined }) });
        if (r.status === 200) return { codigo: x.codigo };
      } catch (e) {}
    }
    return { codigo: null };
  }
  // Quantas pessoas estão numa mesa rápida com lugar sobrando (esperando gente ou jogando com robô).
  // Só números, sem nome de ninguém; guardado por alguns segundos para não acordar as mesas a cada pergunta.
  async statusFila() {
    // 28/10: sai do quadro (cada mesa conta à fila como está); antes, a fila perguntava a cada mesa
    const agora = Date.now(), q = await this.quadro();
    const l = ((await this.ctx.storage.get('abertas')) || []).filter(x => agora - x.criada < FILA.idade);
    let pessoas = 0, mesas = 0, esperando = 0;
    for (const x of l) {
      const e = q.get(x.codigo), j = e && agora - e.t < QUADRO.validade ? e.resumo : null;
      if (!j || !j.publica || !(j.livres > 0) || !(j.humanos > 0)) continue;
      pessoas += j.humanos; mesas++; if (j.fase === 'espera') esperando += j.humanos;
    }
    return { pessoas, mesas, esperando };
  }
  // 28/10: o quadro — o que cada mesa contou por último (fica na memória e no armazenamento da fila)
  async quadro() {
    if (!this.quadroMem) {
      const mapa = new Map();
      try { const l = await this.ctx.storage.list({ prefix: 'q:' }); for (const [k, v] of l) mapa.set(k.slice(2), v); } catch (e) {}
      this.quadroMem = new Map([...mapa.values()].sort((a, b) => a.t - b.t).map(v => [v.codigo, v]));
    }
    return this.quadroMem;
  }
  // 3.25: "Agora na calçada" — as mesas rápidas que estão jogando agora com pelo menos uma pessoa de verdade conectada
  // (mesa só de robôs não aparece). Só mesas públicas (as com os amigos são por convite e não aparecem).
  // 3.26.3: toda mesa em jogo se registra aqui, mesmo as com os amigos. A lista para os jogadores mostra só as mesas
  // rápidas; o administrador vê todas. 28/10: cada mesa manda junto como está (o quadro); a mesa que acabou avisa.
  async mesaAtiva(b) {
    const codigo = String((b && b.codigo) || ''); if (!/^\d{5}$/.test(codigo)) return { ok: false };
    const agora = Date.now(), q = await this.quadro();
    this.acabaram = this.acabaram && this.acabaram.size < 300 ? this.acabaram : new Set();
    if (b.fim) {
      q.delete(codigo); this.acabaram.add(codigo);
      try { await this.ctx.storage.delete('q:' + codigo); } catch (e) {}
      return { ok: true };
    }
    const v = { codigo, publica: !!b.publica, t: agora, info: b.info || null, resumo: b.resumo || null };
    q.delete(codigo); q.set(codigo, v); this.acabaram.delete(codigo);   // a mais recente fica por último
    const fora = [];
    for (const x of q.values()) if (agora - x.t > QUADRO.guarda) fora.push(x.codigo);
    let sobra = q.size - fora.length - QUADRO.max;
    for (const x of q.values()) { if (sobra <= 0) break; if (!fora.includes(x.codigo)) { fora.push(x.codigo); sobra--; } }
    for (const c of fora) q.delete(c);
    try { await this.ctx.storage.put('q:' + codigo, v); if (fora.length) await this.ctx.storage.delete(fora.map(c => 'q:' + c)); } catch (e) {}
    return { ok: true };
  }
  // 24/11 (uma mesa por vez): as mesas vivas em que a pessoa aparece (pelo código do aparelho ou pelo resumo apelido + rede)
  async ondeEsta(b) {
    const id = String((b && b.id) || ''), pe = String((b && b.pe) || ''), exceto = String((b && b.exceto) || ''), agora = Date.now(), q = await this.quadro(), out = [];
    for (const x of q.values()) {
      if (!x.resumo || x.codigo === exceto || agora - x.t > QUADRO.guarda) continue;
      if ((id && (x.resumo.ids || []).includes(id)) || (pe && (x.resumo.pes || []).includes(pe))) out.push({ codigo: x.codigo, publica: !!x.publica });
    }
    return { mesas: out.slice(-3) };
  }
  async mesaPeloVer(t) {
    if (!/^[0-9a-f]{16}$/.test(String(t || ''))) return { codigo: null };
    const agora = Date.now(), q = await this.quadro();
    for (const x of q.values()) if (x.info && x.info.desafio && x.info.desafio.ver === t && x.info.fase === 'jogo' && agora - x.t < QUADRO.validade) return { codigo: x.codigo };
    return { codigo: null };
  }
  async mesasAoVivo(todas) {
    const agora = Date.now(), q = await this.quadro();
    const l = [...q.values()].filter(x => x.info && agora - x.t < QUADRO.validade).reverse();   // a que deu notícia por último primeiro
    let mesas = [];
    for (const x of l) {
      const j = x.info;
      if (todas && j && j.existe && j.fase !== 'jogo' && j.on > 0) mesas.push(Object.assign({ codigo: x.codigo }, j, { espera: true }));
      else if (j && j.existe && j.fase === 'jogo' && j.on > 0) {
        if (todas) mesas.push(Object.assign({ codigo: x.codigo }, j));
        // 3.27: a lista pública (aba Calçada) não leva o bairro de ninguém
        else if (j.publica) mesas.push(Object.assign({ codigo: x.codigo }, j, { fila: undefined, cad: (j.cad || []).map(c => c ? Object.assign({}, c, { bairro: null, menor: undefined }) : c) }));
        // 3.27: mesa com os amigos sem número da mesa (só entra e assiste quem tem o número).
        // 3.37.1 (pedido do dono): aparece o apelido, o avatar desenhado e o nível de quem está jogando — menos de quem
        // tem menos de 18 anos, que continua só na conta ("1 pessoa"); robô continua sem nome
        else mesas.push({ publica: false, existe: true, fase: 'jogo', tema: j.tema || null, on: j.on, livres: 0,
          cad: (j.cad || []).map(c => !c ? null : c.bot || c.menor ? { bot: !!c.bot, tipo: c.tipo } : { nome: c.nome, bot: false, av: c.av || null, foto: c.foto || null, nv: c.nv || 1, tipo: c.tipo }),
          partida: j.partida, mao: j.mao, placar: j.placar, desafio: j.desafio || null,
          lance: j.lance ? { type: j.lance.type, pts: j.lance.pts, carroca: j.lance.carroca, voided: j.lance.voided } : null });
      }
      if (mesas.length >= 40) break;   // 17/11 (dono): eram 16
    }
    // primeiro as mesas rápidas com lugar vago (dá para entrar), depois as rápidas cheias, depois as com os amigos
    const ordem = v => v.espera ? 3 : v.publica ? (v.livres > 0 ? 0 : 1) : 2;   // as da sala (só o administrador vê) por último
    // 17/11 (pedido do dono): até 30 mesas na Calçada (eram 10, e com mais mesas jogando as dos amigos sumiam); o administrador vê até 40
    mesas = mesas.map((v, i) => [v, i]).sort((a, b) => ordem(a[0]) - ordem(b[0]) || a[1] - b[1]).map(x => x[0]).slice(0, todas ? 40 : 30);
    return { mesas };
  }
  // 28/10: a mesa conta à fila como está — só quando muda o que a lista mostra (quem está, conexão, placar), ou a cada
  // 5 min jogando. Antes, a fila perguntava a cada mesa a cada 15 s: eram 2 de cada 3 pedidos das mesas no Cloudflare.
  resumoFila(m) {
    return { fase: m.fase, publica: !!m.publica, humanos: m.cad.filter(c => c && !c.bot).length,
      livres: m.cad.filter((c, k) => !c || (c.bot && !c.saiu && !this.reservada(k))).length,
      mao1: m.fase === 'jogo' && !!m.G && ((m.G.handNo || 1) <= 1 || this.entrePartidas()),   // 09/12: ainda na 1ª mão (ou entre partidas)
      dl: this.vagaDeDupla() || undefined,   // 21/12: Quinta: cabe uma dupla junta (2 = contra outra dupla de gente; 1 = contra alguém)
      vagaEspera: m.cad.some(c => !c || c.bot), vagaJogo: m.cad.some((c, k) => c && c.bot && !this.reservada(k)) && !this.fechadaConfronto(),   // 25/11: sem a cadeira prometida e sem confronto rolando
      ids: m.cad.filter(c => c && (c.id || c.lugarDe)).map(c => c.id || c.lugarDe).concat(Object.values(m.chegando || {}).map(c => c.id)),   // 25/11: e quem espera a próxima mão   // só para a fila saber quem volta para a própria mesa
      pes: m.cad.filter(c => c && !c.bot && c.pe).map(c => c.pe).concat(Object.values(m.chegando || {}).filter(c => c.pe).map(c => c.pe)),   // 24/11: uma mesa por vez (resumo do apelido + rede do dia)
      // 17/11: as Turmas de quem está em cada lado e se cada lado tem cadeira (vazia ou de robô), para a fila juntar Turmas diferentes
      tl: [0, 1].map(w => [...new Set(m.cad.filter((c, p) => c && !c.bot && c.turma && p % 2 === w).map(c => c.turma))]),
      vl: [0, 1].map(w => m.cad.some((c, p) => p % 2 === w && (!c || (c.bot && (m.fase === 'espera' || !c.lugarDe))))) };
  }
  vagaDeDupla() {
    if (!this.naQuinta() || this.mesaDesafio() || this.fechadaConfronto()) return 0;
    let v = 0;
    for (const w of [0, 1]) if (this.ladoLivre(w)) { const n = [1 - w, 3 - w].filter(k => this.ehGente(k)).length; if (n) v = Math.max(v, n); }
    return v;
  }
  // a dupla senta junta, do outro lado de quem já está na mesa
  async reservarPar(b) {
    const m = this.viva(), nao = st => Response.json({ erro: 'nao' }, { status: st });
    if (!m || !this.naQuinta()) return nao(410);
    if (this.indo && Date.now() - this.indo < 8000) return nao(409);   // esta mesa também está indo para outra
    if (m.fase !== 'espera' && !(m.fase === 'jogo' && this.primeiraMao())) return nao(409);
    const pess = (Array.isArray(b && b.pess) ? b.pess : []).map(x => this.pessoa(x));
    if (pess.length !== 2 || pess.some(x => !x || x.menor) || pess[0].id === pess[1].id) return nao(400);
    if (m.cad.some(c => c && pess.some(x => x.id === c.id)) || this.temAlguemDe(b.evita)) return nao(409);
    const w = [1, 0].find(w => this.ladoLivre(w) && [1 - w, 3 - w].filter(k => this.ehGente(k)).length >= (b.soDupla ? 2 : 1));
    if (w == null || (m.fase === 'espera' && !this.vagaDeDupla())) return nao(409);
    const sairam = [];
    pess.forEach((quem, i) => {
      const p = w + 2 * i; if (m.cad[p]) sairam.push(m.cad[p].nome);
      m.cad[p] = null; quem.nome = this.nomeUnico(quem.nome, p); m.cad[p] = quem;
      if (m.fase === 'jogo') { m.G.names[p] = quem.nome; if (m.seguidos) m.seguidos[p] = 0; if (!this.entrePartidas()) this.entrouNoComeco(p, quem); else this.jaPronto(p); }
    });
    if (m.fase === 'espera') { if (m.cad.every(c => c && !c.bot)) m.iniciaEm = Math.min(m.iniciaEm || Infinity, Date.now() + this.T.cheia * 2); }   // o dobro: os dois ainda estão entrando
    else this.avisarTroca({ entraram: pess.map(x => x.nome), sairam });
    m.ultimo = Date.now(); this.agendar(); await this.salvar(); this.espalhar();
    return Response.json({ ok: true }, { status: 200 });
  }
  // fim de partida: a dupla que joga contra a turma do bairro vai para a mesa de outra dupla de gente, se tiver uma
  async irParaOutraDupla() {
    const m = this.m; if (!this.naQuinta() || this.mesaDesafio()) return false;
    const w = [0, 1].find(w => [w, w + 2].every(k => this.ehGente(k) && this.conectado(k)));
    if (w == null || !this.ladoLivre(1 - w) || !m.cad[1 - w] || !m.cad[3 - w]) return false;
    const pess = [m.cad[w], m.cad[w + 2]].map(c => this.pq(c)), ids = pess.map(x => x.id);
    this.indo = Date.now(); let cod = null;
    try { const evita = await naoJuntos(this.env, ids), r = await this.env.MESA.get(this.env.MESA.idFromName('fila')).fetch('https://mesa/fila/juntar', { method: 'POST', body: JSON.stringify({ codigo: m.codigo, pess, evita: evita.length ? evita : undefined, soDupla: 1 }) }); cod = (await r.json()).codigo; } catch (e) {}
    this.indo = 0;
    if (!/^\d{5}$/.test(String(cod || '')) || this.m !== m) return false;
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {}; if (!ids.includes(a.id)) continue;
      this.enviar(ws, { t: 'dupla', codigo: String(cod), par: true }); a.id = null; ws.serializeAttachment(a);
    }
    await this.apagar(true);
    return true;
  }
  async contarAFila(fim) {
    const m = this.m, codigo = m && m.codigo;
    if (!codigo || !/^\d{5}$/.test(codigo)) return;
    let corpo;
    if (fim) corpo = { codigo, fim: true };
    else {
      if (!this.viva()) return;
      const info = this.infoVivo(), resumo = this.resumoFila(m);
      const sig = JSON.stringify([resumo, info.fase, info.on, info.livres, info.cad, info.placar, info.tema, info.fila]);
      if (sig === this.sigFila && Date.now() - (this.tFila || 0) < QUADRO.renova) return;
      this.sigFila = sig; this.tFila = Date.now();
      corpo = { codigo, publica: !!m.publica, info, resumo };
    }
    // um aviso de cada vez e na ordem, sem a mesa esperar a fila (a fila pode estar esperando esta mesa, na mesa rápida)
    this.stubFila = this.stubFila || this.env.MESA.get(this.env.MESA.idFromName('fila'));
    const corpoTx = JSON.stringify(corpo);
    this.envioFila = (this.envioFila || Promise.resolve()).then(async () => {
      try { const r = await this.stubFila.fetch('https://mesa/fila/ativa', { method: 'POST', body: corpoTx }); if (!r.ok) this.sigFila = null; }
      catch (e) { this.sigFila = null; }   // não deu: tenta de novo na próxima mudança
    });
  }
  async registrarAtiva() { await this.contarAFila(); }
  // 28/10 (pedido do dono): a fila do ganha-chama, para o administrador ver (a lista pública não leva)
  filaVivo(m) { return (m.fila || []).map(c => ({ nome: nomeVisivel(c), av: c.av || null, nv: c.nv || 1, on: this.conectadoId(c.id), menor: !!c.menor })); }
  // 10/11 (pedido do dono): partida do Desafio das Confrarias (Turma contra Turma) pode ser assistida por todos pela
  // Calçada, sem o número da mesa: a mesa ganha um código de assistir (só serve para assistir; não dá para sentar)
  confrontoVivo(m) {
    // 17/11 (dono: "não consegui ver os jogos das confrarias na Calçada"): vale também na mesa rápida (é pública), onde saem quase todos os pontos
    if (!(this.mesaDesafio() || (m.publica && edicao(this.env).aberto)) || !m.G || !this.confronto()) return null;
    if (m.cad.some(c => c && !c.bot && c.menor)) return null;   // com menor na mesa, só pelo número (como antes)
    if (!m.verId) m.verId = [...crypto.getRandomValues(new Uint8Array(8))].map(b => b.toString(16).padStart(2, '0')).join('');
    // 24/11 (o dono: "por que tem equipe jogando 2x ao mesmo tempo?"): só puxa a Confraria quem está na mesa agora (quem saiu
    // e deixou o robô jogando não aparece) e vão os nomes de quem joga de cada lado (uma Confraria tem até 40 pessoas)
    const aqui = p => { const c = m.cad[p]; return !!(c && !c.bot && this.conectado(p)); };
    const lado = w => { for (let p = w; p < 4; p += 2) { const c = m.cad[p]; if (aqui(p) && c.turma) return c.turma; } return null; };
    const nomes = w => [w, w + 2].filter(aqui).map(p => nomeVisivel(m.cad[p]));
    const a = lado(0), b = lado(1);
    return a && b && a !== b ? { ver: m.verId, a, b, na: nomes(0), nb: nomes(1) } : null;
  }
  infoVivo() {
    const m = this.viva();
    if (!m) return { existe: false, fase: null };
    if (!m.G) return { existe: true, fase: m.fase, publica: !!m.publica, tema: m.tema || null,   // 3.35: sala, antes da 1ª partida
      on: m.cad.filter((c, p) => c && !c.bot && this.conectado(p)).length, livres: 0,
      cad: m.cad.map((c, p) => c ? { nome: nomeVisivel(c), bot: !!c.bot, av: c.bot ? null : c.av || null, foto: c.bot || c.menor ? null : c.foto || null, tipo: c.bot ? 'robo' : this.conectado(p) ? 'pessoa' : 'fora', nv: c.bot ? null : c.nv || 1, bairro: null } : null),
      partida: 0, mao: 0, criada: m.criada || null, placar: [0, 0], lance: null, fila: this.filaVivo(m) };
    const G = m.G, evs = G.events || [];
    const ev = ['galo', 'batida', 'play', 'pass'].map(t => evs.find(e => e.type === t)).find(Boolean) || null;
    return { existe: true, fase: m.fase, publica: !!m.publica, tema: m.tema || null,
      on: m.cad.filter((c, p) => c && !c.bot && this.conectado(p)).length,
      livres: m.cad.filter((c, k) => c && c.bot && !this.reservada(k)).length, fechada: this.fechadaConfronto() && !this.entrePartidas(),   // 25/11
      // 3.25.1: quem é quem na cadeira — pessoa conectada, pessoa sem conexão (o robô joga por ela na vez), quem saiu
      // (o robô ficou no lugar) e robô da turma
      cad: m.cad.map((c, p) => c ? { nome: nomeVisivel(c), bot: !!c.bot, av: c.bot ? null : c.av || null, foto: c.bot || c.menor ? null : c.foto || null,   // 10/11: foto do sócio
        tipo: c.bot ? (c.saiu ? 'saiu' : 'robo') : this.conectado(p) ? 'pessoa' : 'fora',
        nv: c.bot ? null : c.nv || 1, bairro: c.bot ? null : c.bairro || null, menor: !c.bot && !!c.menor } : null),
      partida: G.partida || 1, mao: G.handNo || 1, criada: m.criada || null, desafio: this.confrontoVivo(m),
      placar: G.score, lance: ev ? { type: ev.type, p: ev.p, pts: ev.pts || 0, carroca: !!ev.carroca, voided: !!ev.voided } : null, fila: this.filaVivo(m) };
  }

  // Senta alguém da fila numa mesa pública (200), ou diz que não deu agora (409) ou que a mesa não serve mais (410)
  // 08/12: dupla na mesa rápida. A sala (mesa com os amigos, esperando) diz quem é o parceiro de quem criou: só com as duas
  // pessoas sentadas, as duas maiores de 18. Depois avisa o parceiro, para o app dele ir para a mesa rápida nova.
  async duplaParceiro(b) {
    const m = this.viva(), id = String((b && b.id) || '');
    if (!m || m.publica || m.fase !== 'espera' || m.dono !== id) return Response.json({ erro: 'dupla' }, { status: 409 });
    const gente = m.cad.filter(c => c && !c.bot);
    const par = gente.find(c => c.id !== id), eu = gente.find(c => c.id === id);
    if (gente.length !== 2 || !par || !eu) return Response.json({ erro: 'dupla-dois' }, { status: 409 });
    if (par.menor || eu.menor) return Response.json({ erro: 'dupla-menor' }, { status: 409 });
    const pq = c => ({ id: c.id, nome: c.nome, av: c.av || null, nv: c.nv || 1, bairro: c.bairro || null });
    return Response.json({ id: par.id, pess: [pq(eu), pq(par)] }, { status: 200 });   // 08/12: pess, para a fila da Quinta
  }
  async duplaAvisar(b) {
    const id = String((b && b.id) || ''), codigo = String((b && b.codigo) || '');
    if (!/^\d{5}$/.test(codigo) && !(b && b.quinta)) return Response.json({ erro: 'dados' }, { status: 400 });
    let n = 0;
    for (const ws of this.ctx.getWebSockets()) { if ((ws.deserializeAttachment() || {}).id === id) { this.enviar(ws, b && b.quinta ? { t: 'dupla', quinta: true, de: limpa((b && b.de) || '', 16) } : { t: 'dupla', codigo, de: limpa((b && b.de) || '', 16) }); n++; } }   // 08/12: quinta
    return Response.json({ ok: n > 0 }, { status: 200 });
  }
  async reservar(b) {
    const m = this.viva();
    if (!m || !m.publica) return Response.json({ erro: 'nao' }, { status: 410 });
    const quem = this.pessoa(b);
    if (!quem) return Response.json({ erro: 'dados' }, { status: 400 });
    if (await bloqueado(this.env, quem.id)) return Response.json({ erro: 'bloqueado' }, { status: 403 });
    if (await apelidoBarrado(this.env, quem.id, quem.nome)) return Response.json({ erro: 'apelido' }, { status: 403 });   // 3.41
    if (this.temAlguemDe(b.evita) && !this.jaNaMesa(quem.id)) return Response.json({ erro: 'cheia' }, { status: 409 });   // 24/12: a fila procura outra
    let p = m.cad.findIndex(c => c && c.id === quem.id);
    // 08/12: dupla na mesa rápida: o parceiro senta na cadeira guardada para ele (na frente de quem chamou)
    const gd = m.guarda && m.guarda.id === quem.id && String(b.dupla || '') === m.codigo ? m.guarda : null;
    if (p < 0 && gd && m.fase === 'espera' && (!m.cad[gd.p] || m.cad[gd.p].bot)) {
      p = gd.p; quem.nome = this.nomeUnico(quem.nome, p); m.cad[p] = quem; delete m.guarda;
      if (m.cad.every(c => c && !c.bot)) m.iniciaEm = Math.min(m.iniciaEm || Infinity, Date.now() + this.T.cheia);
    } else if (p < 0 && gd) b = Object.assign({}, b, { lado: gd.p % 2 });   // já começou: senta do lado de quem chamou
    if (p >= 0 && m.cad[p] && m.cad[p].id !== quem.id) p = -1;
    if (p >= 0 && m.cad[p] === quem) { /* sentou na cadeira guardada */ }
    else if (p >= 0) {
      const c = m.cad[p];
      if (c.saiu) { c.saiu = false; c.bot = false; }
    } else if (m.fase === 'espera') {
      if (b.so !== 'espera') return Response.json({ erro: 'cheia' }, { status: 409 });
      // o segundo senta de adversário, o terceiro de parceiro do primeiro, o quarto completa
      p = this.cadeiraNaEspera(b.lado === 0 || b.lado === 1 ? b.lado : null);   // 17/11: a fila pode pedir o lado (Desafio)
      if (p == null) return Response.json({ erro: 'cheia' }, { status: 409 });
      quem.nome = this.nomeUnico(quem.nome, p);
      m.cad[p] = quem;
      if (m.cad.every(c => c && !c.bot)) m.iniciaEm = Math.min(m.iniciaEm || Infinity, Date.now() + this.T.cheia);
      if (b.agora) m.iniciaEm = Math.min(m.iniciaEm || Infinity, Date.now() + this.jaJa());   // 25/11: quem quer jogar agora não espera os 20 s
    } else {
      if ((p = this.voltarAoLugar(quem)) < 0) {   // 28/10: quem volta retoma a cadeira que o robô guardava
        if (b.so !== 'jogo') return Response.json({ erro: 'cheia' }, { status: 409 });
        if (this.chegandoDe(quem.id) >= 0) return Response.json({ ok: true }, { status: 200 });   // 25/11: já espera a próxima mão aqui
        if (this.fechadaConfronto() && !this.entrePartidas()) return Response.json({ erro: 'cheia' }, { status: 409 });   // 25/11: confronto rolando
        if (b.agora && m.G && m.G.phase === 'play' && (m.G.chain || []).length) return Response.json({ erro: 'cheia' }, { status: 409 });   // 25/11: jogar agora: nada de esperar a mão
        // na mesa rápida, quem saiu de vez libera a cadeira (o robô que estava no lugar dá a vez)
        p = -1;
        if (b.lado === 0 || b.lado === 1) p = m.cad.findIndex((c, i) => c && c.bot && !c.lugarDe && i % 2 === b.lado && !this.reservada(i));   // 17/11: o lado pedido pela fila (Desafio)
        const qn = this.naQuinta(), gdQ = !gd && qn && m.guarda && m.guarda.ate > Date.now() ? m.guarda.p : -1;   // 21/12
        if (qn && this.indo && Date.now() - this.indo < 8000) return Response.json({ erro: 'cheia' }, { status: 409 });
        if (p < 0 && qn) p = m.cad.findIndex((c, i) => c && c.bot && !c.lugarDe && !this.reservada(i) && i !== gdQ && this.ehGente((i + 2) % 4));   // de parceiro de quem está com um robô
        if (p < 0) p = m.cad.findIndex((c, i) => c && c.bot && !c.lugarDe && !this.reservada(i) && i !== gdQ);
        if (p < 0) p = m.cad.findIndex((c, i) => c && c.bot && !this.reservada(i) && i !== gdQ);
        if (p < 0) return Response.json({ erro: 'cheia' }, { status: 409 });
        quem.nome = this.nomeUnico(quem.nome, p);
        // 25/11: no meio da mão, a cadeira fica prometida e a pessoa senta quando a mão acabar (com pedras novas)
        if (qn && m.G && m.G.phase === 'play' && (m.G.handNo || 1) <= 1) {   // 21/12: na Quinta, quem chega na 1ª mão já joga, com as pedras do robô (sem esperar a próxima mão)
          const sai = m.cad[p].nome; m.cad[p] = quem; m.G.names[p] = quem.nome; if (m.seguidos) m.seguidos[p] = 0;
          this.entrouNoComeco(p, quem); this.avisarTroca({ entraram: [quem.nome], sairam: [sai] });
        } else if (m.G && m.G.phase === 'play' && (m.G.chain || []).length) { m.chegando = m.chegando || {}; m.chegando[p] = quem; }
        else { m.cad[p] = quem; m.G.names[p] = quem.nome; if (qn && this.entrePartidas()) this.jaPronto(p); }
      }
    }
    if (gd && m.guarda) delete m.guarda;   // 08/12: o parceiro chegou
    m.ultimo = Date.now();
    this.agendar();
    await this.salvar(); this.espalhar();
    return Response.json({ ok: true }, { status: 200 });
  }
  // Mesa rápida na hora de começar: quem reservou e não apareceu sai; sem ninguém, a mesa acaba
  async comecarPublica() {
    const m = this.m;
    // 21/12: Quinta: o parceiro chamado ainda está entrando: espera mais uns segundos, uma vez
    if (this.naQuinta() && !m.adiou && ((m.guarda && m.guarda.ate > Date.now()) || m.cad.some((c, p) => c && !c.bot && !this.conectado(p)))) {
      m.adiou = true; m.iniciaEm = Date.now() + this.T.espera * .3; this.agendar(); await this.salvar(); this.espalhar(); return;
    }
    m.cad = m.cad.map((c, p) => c && !c.bot && !this.conectado(p) ? null : c);
    const humanos = m.cad.filter(c => c && !c.bot);
    if (!humanos.length) { await this.apagar(); return; }
    if (!humanos.some(c => c.id === m.dono)) m.dono = humanos[0].id;
    return this.comecar();
  }
  // Valida quem chega: código do aparelho, apelido (filtrado) e avatar.
  pessoa(b) {
    const id = String((b && b.id) || '');
    if (!/^[a-z0-9-]{8,40}$/i.test(id)) return null;
    let nome = limpa(b.nome, 16);
    const ruim = nome.length >= 2 && nomeOfensivo(nome);   // 3.38.2: entra como "Jogador" e, no fim da partida, sai para trocar o apelido
    if (nome.length < 2 || ruim) nome = 'Jogador';
    const av = /^[a-z0-9_-]{1,16}$/i.test(String(b.av || '')) ? String(b.av) : null;
    let bairro = limpa(b.bairro, 28);
    if (bairro.length < 2 || nomeOfensivo(bairro)) bairro = null;
    const est = /^[0-3]{4}[0-2]{3,5}(\.\d{1,3})?$/.test(String(b.est || '')) ? String(b.est) : null;   // 18/11: estante (medalhas e raras), só o formato
    return { id, nome, av, bairro, nv: nivelOk(b.nv), est, bot: false, saiu: false, menor: !!b.menor, apelidoRuim: ruim, f: !b.menor && b.sx === 'f' };   // 01/12: f = Feminino no perfil (Rainha da Calçada)
  }

  // ---------- Mensagens dos celulares ----------
  async webSocketMessage(ws, data) {
    if (data === 'ping') { try { ws.send('pong'); } catch (e) {} return; }
    if (typeof data !== 'string' || data.length > 300000) return;   // 10/11: o maior é o áudio do papo (até ~260 mil letras)
    let msg; try { msg = JSON.parse(data); } catch (e) { return; }
    const att = ws.deserializeAttachment() || {};
    // 15/12 (auditoria de segurança): até 50 mensagens a cada 5 segundos por celular (um jogo normal manda poucas). O que passar
    // é ignorado; passando de 150, a conexão cai (o app volta sozinho). Antes, um celular adulterado podia travar a mesa
    const ag = Date.now();
    if (!Array.isArray(att.rl) || ag - att.rl[0] > 5000) att.rl = [ag, 0];
    att.rl[1]++;
    att.visto = ag; ws.serializeAttachment(att);
    if (att.rl[1] > 150) { try { ws.close(1008, 'muitas'); } catch (e) {} return; }
    if (att.rl[1] > 50) return;
    const m = this.viva();
    if (!m) {
      if (att.cod) { const [mk, cd] = att.cod.split(':'); await anotarCodigoErrado(this.env, mk, cd); }   // 10/11: número que não tem mesa conta no limite da rede
      this.enviar(ws, { t: 'erro', cod: 'nao-existe' }); try { ws.close(4004, 'nao-existe'); } catch (e) {} return;
    }
    if (att.so && msg.t !== 'assistir') return;   // 10/11: quem entrou pelo Desafio ao vivo só assiste
    const p = att.id ? m.cad.findIndex(c => c && c.id === att.id) : -1;
    switch (msg.t) {
      case 'entrar': return this.entrar(ws, att, msg);
      case 'assistir': return this.assistir(ws, att, msg);
      case 'sentar': if (p >= 0) return this.sentar(p, msg.cadeira); return;
      case 'comecar': if (p >= 0) return m.publica ? this.comecarPublica() : this.comecarAmigos(ws); return;
      case 'jogar': if (p >= 0) return this.jogar(ws, p, msg); return;
      case 'levantei': if (p >= 0) return this.levantei(p, msg); return;   // 11/12: a pedra levantada (para quando o tempo acabar)
      case 'proxima': if (p >= 0) return this.proxima(msg, p); return;   // 18/11: o toque é o Pronto dessa pessoa
      case 'sair': if (p >= 0) return this.sair(ws, p); return this.sairDaFila(ws, att.id);
      case 'sentar-ja': if (p < 0) return this.sentarJa(att.id); return;   // 25/11: quem espera a próxima mão e quer entrar agora
      case 'reacao': if (p >= 0) return this.reagir(p, msg.k); return;
      case 'mesa': if (p >= 0 && m.cad[p].id === m.dono) return this.trocarTema(msg.id); return;
      case 'torneio': if (p >= 0 && m.cad[p].id === m.dono) return this.ligarTorneio(msg.on); return;
      case 'formato': if (p >= 0 && m.cad[p].id === m.dono) return this.trocarFormato(ws, msg); return;   // 18/11
      case 'ponto': if (p >= 0) return this.pontoPedido(p); return;
      case 'carrocas': if (p >= 0 && m.cad[p].id === m.dono) return this.ligarCarrocas(msg.on); return;   // 09/12: regra das carroças (opcional)
      case 'carrocasAceito': if (p >= 0) return this.aceitarCarrocas(p, msg.sim); return;
      case 'anunciar4': if (p >= 0) return this.anunciar4(p); return;
      case 'cinco': if (p >= 0) return this.escolhaCinco(p, msg); return;
      case 'papo': return this.falar(ws, att, p, msg);   // 3.42
      case 'papoDenuncia': return this.denunciarPapo(ws, att, msg.n);
      case 'papoVoz': return this.falarVoz(ws, att, p, msg);   // 10/11: áudio no papo
      case 'papoOuvir': return this.ouvirVoz(ws, att, msg.n);
    }
  }
  async webSocketClose(ws) { await this.mudouConexao(ws); }
  async webSocketError(ws) { await this.mudouConexao(ws); }
  async mudouConexao(ws) {
    try { ws.close(1000, 'tchau'); } catch (e) {}
    const m = this.viva(); if (!m) return;
    if (m.fase === 'jogo') { this.agendar(); await this.salvar(); }
    // 11/12 (dono: "mesmos jogadores em 3 mesas"): na sala (esperando começar), quem saiu (ex.: a dupla que foi para a mesa
    // rápida) continuava "na sala" na Calçada por até 30 min, porque a sala só contava à fila quando mudava a mesa
    else { try { await this.contarAFila(); } catch (e) {} }
    this.espalhar(ws);
  }

  // Selo na mesa: ★ para quem tem o plano, ♥ / ♥♥ / ♥♥♥ para quem doou
  async apoiador(id) {
    // 10/11 (sócio barrado como se fosse grátis): o plano é conferido com uma segunda tentativa; se o banco falhar nas
    // duas, a resposta é "não sei" (planoIncerto) e ninguém é barrado nem perde o selo por isso
    let p = null, incerto = true;
    for (let t = 0; t < 2 && incerto; t++) { try { p = await this.env.DB.prepare('SELECT ate FROM planos WHERE aparelho = ?').bind(id).first(); incerto = false; } catch (e) {} }
    try {
      const d = await this.env.DB.prepare("SELECT COALESCE(SUM(valor), 0) AS t FROM pedidos WHERE aparelho = ? AND status = 'pago'").bind(id).first();
      let foto = null; try { foto = await fotoPublica(this.env, id); } catch (e) {}
      let turma = null; try { turma = await nomeDaTurma(this.env, id); } catch (e) {}
      let ct = null; try { ct = await cortesiaDe(this.env, id); } catch (e) {}
      let rei = false; try { const k = await reiDaSemana(this.env); rei = !!(k && k.aparelho === id); } catch (e) {}   // 3.37: coroa do Rei da Calçada
      let campeao = false; try { campeao = (await campeaoAte(this.env, id)) > Date.now(); } catch (e) {}   // 10/11: campeão da Copa dos Sócios
      let dourada = false; try { const k = await campeaoDoMes(this.env); dourada = !!(k && k.aparelho === id); } catch (e) {}   // 13/11: Campeão do Mês (pedra Dourada)
      let campea = false; try { campea = (await campeaDesafioAte(this.env, id)) > Date.now(); } catch (e) {}   // 10/11: da Turma campeã do Desafio
      let sabado = false; try { const k = await campeaoDoSabado(this.env); sabado = !!(k && k.aparelho === id); } catch (e) {}   // 17/11: Campeão do Sábado (selo 🏅)
      return { apoiador: !!(p && p.ate > Date.now()), planoIncerto: incerto, doador: Math.max(nivelDoador((d && d.t) || 0), (ct && ct.nivel) || 0), foto, turma, rei, campeao, campea, dourada, sabado };
    } catch (e) { return { apoiador: !!(p && p.ate > Date.now()), planoIncerto: incerto, doador: 0, foto: null, turma: null, rei: false, campeao: false, campea: false, dourada: false, sabado: false }; }
  }
  // 10/11: confere no banco, de novo, quem está na mesa sem o selo de sócio (no começo e no fim de cada partida, antes de
  // contar o limite ou tirar alguém da mesa). Quem tem plano valendo vira sócio na hora. Devolve false se o banco falhou.
  async conferirSocios() {
    const m = this.m; if (!m || !limitesValem(this.env)) return true;
    const gente = m.cad.concat(m.fila || []).filter(c => c && !c.bot && c.id && !c.apoiador);
    if (!gente.length) return true;
    const ids = [...new Set(gente.map(c => c.id))];
    for (let t = 0; t < 2; t++) {
      try {
        const { results } = await this.env.DB.prepare(`SELECT aparelho FROM planos WHERE ate > ? AND aparelho IN (${ids.map(() => '?').join(', ')})`).bind(Date.now(), ...ids).all();
        const ok = new Set((results || []).map(r => r.aparelho));
        for (const c of gente) if (ok.has(c.id)) { c.apoiador = true; c.uso = null; c.planoIncerto = false; }
        return true;
      } catch (e) {}
    }
    return false;
  }
  async entrar(ws, att, msg) {
    const m = this.m;
    const quem = this.pessoa(msg);
    if (!quem) return this.enviar(ws, { t: 'erro', cod: 'dados' });
    if (att.trava && !this.jaNaMesa(quem.id)) return this.recusar(ws, 'muitos-codigos');   // 10/11: rede travada não entra em mesa nova
    att.apelido = !!msg.apelido;   // 3.38.2: este app entende o aviso 'apelido' (escolher outro apelido)
    att.rev = !!msg.rev;   // 02/12: este app entende o aviso 'revanche' (saiu da mesa por não tocar em Revanche)
    if (await bloqueado(this.env, quem.id)) return this.recusar(ws, 'bloqueado', (await bloqueioPorBurla(this.env, quem.id)) ? { burla: true } : null);   // 26/11
    if (await pegaPeloApelido(this.env, quem.id, quem.nome)) return this.recusar(ws, 'bloqueado');   // 11/11: voltou com outro aparelho
    // 3.41: o administrador pediu outro apelido e a pessoa voltou com o mesmo (app antigo: 'nao-existe', volta ao início)
    if (await apelidoBarrado(this.env, quem.id, quem.nome)) return this.recusar(ws, att.apelido ? 'apelido' : 'nao-existe');
    // 3.41: quem chega agora (não estava sentado nem na fila) precisa estar com o app aberto
    // 24/11: quem tem a cadeira guardada por um robô (saiu por conexão ou por tempo) também já estava: volta sem cair no limite do dia
    const jaEstava = m.cad.some(c => c && (c.id === quem.id || (c.bot && c.lugarDe && c.lugarDe === quem.id))) || (m.fila || []).some(c => c.id === quem.id);
    if (!jaEstava && exigeApp(this.env) && !(await appAberto(this.env, quem.id))) { await anotarRitmo(this.env, quem.id, { semApp: 1 }); return this.recusar(ws, 'app'); }
    Object.assign(quem, await this.apoiador(quem.id));
    if (quem.apoiador && att.rede && limitesValem(this.env)) { try { await anotarSocioRede(this.env, att.rede, quem.id, quem.nome); } catch (e) {} }   // 26/11: o apelido de sócio fica livre nesta internet
    // planos (28/10; 03/11): sem plano, 1 partida por dia nas mesas com os amigos (mesmo convidado; até 3 na mesa de um sócio) e 3 na mesa rápida
    if (limitesAgora(this.env) && !quem.apoiador && !quem.planoIncerto) {   // 17/11: fora do Happy Hour
      const pubLim = !!m.publica || !!m.paraDupla;   // 08/12: na sala da dupla, o parceiro entra pelo limite da mesa rápida
      quem.uso = await usoDoDia(this.env, quem.id);
      const antes = m.cad.concat(m.fila || []).find(c => c && c.id === quem.id);
      if (antes && antes.uso && antes.uso.dia === quem.uso.dia)
        quem.uso = { dia: quem.uso.dia, partidas: Math.max(quem.uso.partidas || 0, antes.uso.partidas || 0), publicas: Math.max(quem.uso.publicas || 0, antes.uso.publicas || 0), desafios: Math.max(quem.uso.desafios || 0, antes.uso.desafios || 0), intervalo: Math.max(quem.uso.intervalo || 0, antes.uso.intervalo || 0) };
      const livre = this.socioArg() === 'livre';   // 12/11: Quarta dos Amigos, mesa de sócio: sem limite (nenhuma conta de limite)
      if (!jaEstava && !podeJogar(quem, this.env, pubLim, this.socioArg(), this.mesaDesafio())) return this.recusar(ws, pubLim ? 'limite-rapida' : this.mesaDesafio() ? 'limite-desafio' : 'limite');
      // aparelho novo na mesma rede de quem acabou de bater o limite (apagou os dados do app ou trocou de navegador)
      const tipo = pubLim ? tipoRapida(this.env) : 'partidas';   // 01/12: no Intervalo da Facul, o contador à parte
      // 12/11 (pessoa.js): o limite grátis é por pessoa. As partidas dos outros aparelhos dela hoje entram na conta da cadeira.
      if (!jaEstava && !this.mesaDesafio() && !livre) {
        const lim = pubLim ? limiteRapida(this.env) : this.mesaDeSocio() ? LIMITE.partidasSocio : LIMITE.partidas;
        const lp = await limitePessoa(this.env, { rede: att.rede, tipo, aparelho: quem.id, nome: quem.nome, proprio: quem.uso[tipo] || 0, limite: lim });
        if (lp.barrar) return this.recusar(ws, pubLim ? 'limite-rapida' : 'limite', { pessoa: true, parecido: lp.via === 'parecido' || undefined });
        if (lp.outros) { quem.uso = Object.assign({}, quem.uso, { [tipo]: (quem.uso[tipo] || 0) + lp.outros }); quem.outros = lp.outros; }
      }
      if (!jaEstava && !this.mesaDesafio() && !livre && !(quem.uso[tipo] || 0) && await limiteHerdado(this.env, att.rede, tipo, quem.id, quem.nome)) return this.recusar(ws, pubLim ? 'limite-rapida' : 'limite');   // 10/11: rede ou apelido
      if (!jaEstava && !this.mesaDesafio() && !livre && await limiteDoIrmao(this.env, tipo, quem.id, quem.nome)) return this.recusar(ws, pubLim ? 'limite-rapida' : 'limite');   // 10/11 (desligado): outro aparelho com o mesmo apelido
    } else if (!jaEstava) await aparelhoDesde(this.env, quem.id);
    // 24/12 (dono): quem bloqueou (ou foi bloqueado por) alguém desta mesa rápida não senta. A resposta é neutra: ninguém descobre o bloqueio
    if (m.publica && !att.so && !jaEstava && !this.jaNaMesa(quem.id) && m.cad.some(c => c && (!c.bot || c.lugarDe)) && this.temAlguemDe(await naoJuntos(this.env, [quem.id]))) return this.recusar(ws, 'cheia', { outra: 1 });
    quem.rede = att.rede || null;
    // 24/11 (dono, print do papo: "tava jogando em duas mesas"): uma mesa por vez. Quem já tem a cadeira aqui volta sempre;
    // quem chega (ou volta para a cadeira guardada pelo robô) e está sentado e conectado em outra mesa, não senta
    quem.pe = await chavePessoa(quem.nome, att.rede);
    if (!att.so && !m.cad.some(c => c && !c.bot && c.id === quem.id)) {
      // a mesma pessoa já sentada aqui por outro aparelho conta como outra mesa (não pega duas cadeiras)
      const aqui = quem.pe ? m.cad.findIndex((c, k) => c && !c.bot && !c.saiu && c.pe === quem.pe && c.id !== quem.id && this.conectado(k)) : -1;
      const outra = aqui >= 0 ? { ocupado: true, codigo: m.codigo, publica: !!m.publica, mesmo: false } : await this.outraMesa(quem);
      if (outra) {
        if (msg.trocar && String(msg.trocar) === outra.codigo) { if (outra.codigo === m.codigo) await this.liberar({ pe: quem.pe }); else await this.liberarEm(outra.codigo, quem); }
        else return this.recusar(ws, msg.umaMesa ? 'outra-mesa' : 'app', { mesa: outra.codigo, publica: outra.publica, mesmo: outra.mesmo });   // app antigo: um aviso que ele conhece
      }
    }
    try { await apelidoNaTurma(this.env, quem.id, quem.nome); } catch (e) {}
    if (this.m !== m) return this.recusar(ws, 'nao-existe');   // 25/12: a mesa acabou enquanto a gente conferia
    let p = m.cad.findIndex(c => c && c.id === quem.id), espera = false;   // 25/11: espera = chegou no meio da mão
    if (m.quinta && p < 0) return this.recusar(ws, 'cheia');   // 08/12: na mesa da Quinta só sentam as duplas que a fila chamou
    const f = (m.fila || []).findIndex(c => c.id === quem.id);
    if (p < 0 && f >= 0) {
      // já estava na fila (voltou): continua esperando a vez
      Object.assign(m.fila[f], { apoiador: quem.planoIncerto ? m.fila[f].apoiador : quem.apoiador, doador: quem.doador, foto: quem.foto, turma: quem.turma, nv: quem.nv, est: quem.est, rei: quem.rei, campeao: quem.campeao, campea: quem.campea, dourada: quem.dourada, sabado: quem.sabado, uso: quem.uso || m.fila[f].uso, rede: quem.rede || m.fila[f].rede });
      att.id = quem.id; ws.serializeAttachment(att);
      m.ultimo = Date.now(); await this.salvar(); this.espalhar(); this.mandarPapo(ws, att);
      return;
    }
    if (p >= 0) {
      // voltou (ou abriu em outro aparelho): retoma a cadeira; se tinha saído, volta a jogar
      const c = m.cad[p];
      if (m.fase === 'espera') { c.nome = quem.nome; c.av = quem.av; c.bairro = quem.bairro; }
      c.apoiador = quem.planoIncerto ? c.apoiador : quem.apoiador; c.doador = quem.doador; c.foto = quem.foto; c.turma = quem.turma; c.nv = quem.nv; c.est = quem.est; c.menor = quem.menor; c.rei = quem.rei; c.campeao = quem.campeao; c.campea = quem.campea; c.dourada = quem.dourada; c.sabado = quem.sabado; c.apelidoRuim = quem.apelidoRuim;   // 10/11: falha do banco não tira o selo
      if (quem.uso) c.uso = quem.uso;
      if (quem.rede) c.rede = quem.rede;
      if (quem.pe) c.pe = quem.pe;   // 24/11
      c.f = !!quem.f;   // 01/12
      if (c.saiu) { c.saiu = false; c.bot = false; }
    } else if (m.fase === 'espera') {
      p = this.cadeiraNaEspera();
      if (p == null) return (m.publica || !msg.fila) ? this.recusar(ws, 'cheia') : this.entrarNaFila(ws, att, quem);
      quem.nome = this.nomeUnico(quem.nome, p);
      m.cad[p] = quem;
    } else if ((p = this.voltarAoLugar(quem)) >= 0) {
      // 28/10: voltou: retoma a cadeira que o robô da turma guardava
    } else {
      // jogo já começou: entra no lugar de um robô da turma, se houver (na mesa rápida, também no de quem saiu de vez)
      // 28/10: primeiro o de um robô que não guarda lugar de ninguém
      // 25/11: quem já esperava a próxima mão (voltou ou reconectou) fica com a mesma cadeira; as prometidas não contam
      p = this.chegandoDe(quem.id);
      if (p >= 0) delete m.chegando[p];
      if (p < 0) p = m.cad.findIndex((c, k) => c && c.bot && !c.saiu && !c.lugarDe && !this.reservada(k));
      if (p < 0) p = m.cad.findIndex((c, k) => c && c.bot && !c.saiu && !this.reservada(k));
      if (p < 0 && m.publica) p = m.cad.findIndex((c, k) => c && c.bot && !this.reservada(k));
      if (p < 0) return (m.publica || !msg.fila) ? this.recusar(ws, 'cheia') : this.entrarNaFila(ws, att, quem);
      quem.nome = this.nomeUnico(quem.nome, p);
      // 25/11 (ideia de um jogador, aprovada pelo dono): no meio da mão, quem chega assiste até a mão acabar e senta na
      // próxima, com pedras novas (não herda a mão do robô pela metade, e a dupla não muda no meio da rodada). Só app novo.
      // (com a mão ainda sem nenhuma pedra na mesa, senta na hora: as pedras do robô ainda estão inteiras)
      // 25/11 (pedido do dono): na mesa rápida com confronto do Desafio rolando, ninguém senta no meio da partida: espera
      // a partida acabar (assistindo) e senta na próxima. O app antigo (sem "espera") ouve que a mesa está cheia.
      const fecha = this.fechadaConfronto() && !this.entrePartidas();
      if (fecha && !msg.espera) return this.recusar(ws, 'cheia');
      if (fecha || (msg.espera && m.G && m.G.phase === 'play' && (m.G.chain || []).length)) { m.chegando = m.chegando || {}; m.chegando[p] = quem; espera = true; }
      else {
      m.cad[p] = quem; m.G.names[p] = quem.nome;
      if (!m.publica) this.contarPartida(quem);   // planos: entrou no meio da partida, ela conta
      this.entrouNoComeco(p, quem);   // 09/12
      }
    }
    att.id = quem.id; ws.serializeAttachment(att);
    try { await visto(this.env, quem, m.codigo); } catch (e) {}
    // 12/11: chegou pelo link da mesa (1ª vez no app): anota o convite (só para medir; sem prêmio)
    if (msg.convite === 1 && !m.publica && m.dono && m.dono !== quem.id) {
      const anf = m.cad.concat(m.fila || []).find(c => c && !c.bot && c.id === m.dono);
      try { await anotarConvite(this.env, quem.id, m.dono, !!(anf && anf.apoiador) || !!m.daSocio, this.socioArg() === 'livre', m.codigo); } catch (e) {}
    }
    if (!espera && (!m.dono || !m.cad.some(c => c && c.id === m.dono && !c.bot))) m.dono = quem.id;   // 25/11: quem espera a próxima mão, só quando sentar
    // a mesa de quem criou vale para todos (até ele trocar)
    if (!espera && m.dono === quem.id && temaOk(msg.mesa) && this.temaPermitido(msg.mesa) && (!m.tema || (msg.mesaFixa && m.temaSorteado && m.fase === 'espera'))) {
      m.tema = msg.mesa;   // 28/10: mesa escolhida de propósito por quem criou (a Copa 357): fica; senão vale o sorteio
      if (msg.mesaFixa) { m.temaDono = true; m.temaSorteado = false; }
    }
    m.ultimo = Date.now();
    if (m.fase === 'jogo') this.agendar();
    if (m.quinta) this.quintaPronta();   // 08/12: as 4 pessoas na mesa da Quinta: a disputa começa
    await this.salvar();
    this.espalhar();
    this.mandarPapo(ws, att);   // 3.42: o que a turma já conversou
    // 3.35: avisa a lista também na sala (antes de começar): o administrador vê quem está esperando
    await this.registrarAtiva();
  }
  // ---------- Assistir (3.28) ----------
  // Quem tem o número da mesa (mesa rápida: pela Calçada) pode assistir: recebe a mesa como quem está na fila — o
  // tabuleiro, o placar e os nomes, nunca a mão de ninguém (só no fim da mão, como todo mundo). Não ocupa cadeira, não
  // conta como gente na mesa (a mesa sem ninguém jogando acaba do mesmo jeito) e não manda nada para o jogo.
  assistir(ws, att, msg) {
    const m = this.m;
    if (att.id) return;   // quem já está na mesa ou na fila já recebe tudo
    if (att.trava) return this.recusar(ws, 'muitos-codigos');   // 10/11: rede travada não assiste por número
    const n = this.ctx.getWebSockets().filter(w => (w.deserializeAttachment() || {}).assiste).length;
    if (n >= ASSISTIR_MAX) return this.recusar(ws, 'plateia-cheia');
    att.assiste = true; att.menor = !!(msg && msg.menor); ws.serializeAttachment(att);   // 3.42: menor que assiste não recebe o texto livre
    this.enviar(ws, this.vista(null, !!att.so));
    this.mandarPapo(ws, att);
    this.espalhar(ws);   // quem está jogando vê que tem gente assistindo
  }
  quantosAssistem() {
    let n = 0;
    for (const ws of this.ctx.getWebSockets()) { if (ws.readyState != null && ws.readyState !== 1) continue; if ((ws.deserializeAttachment() || {}).assiste) n++; }
    return n;
  }
  // ---------- Ganha-chama (mesa com os amigos) ----------
  // Mesa cheia: quem chega (com app que já mostra a fila: msg.fila) entra na fila e espera. No fim de cada partida, a dupla que perdeu vai para o fim da fila
  // e entram os primeiros da fila; a dupla que ganhou fica ("quem come jaraqui não sai mais daqui").
  async entrarNaFila(ws, att, quem) {
    const m = this.m; m.fila = m.fila || [];
    if (m.fila.length >= 8) return this.recusar(ws, 'cheia');
    quem.nome = this.nomeUnico(quem.nome, -1);
    m.fila.push(quem);
    att.id = quem.id; ws.serializeAttachment(att);
    m.ultimo = Date.now(); await this.salvar(); this.espalhar(); this.mandarPapo(ws, att);
  }
  async sairDaFila(ws, id) {
    const m = this.m, ch = this.chegandoDe(id);
    if (ch >= 0) {   // 25/11: esperava a próxima mão e desistiu
      delete m.chegando[ch];
      const att = ws.deserializeAttachment() || {}; att.id = null; ws.serializeAttachment(att);
      try { ws.close(1000, 'saiu'); } catch (e) {}
      m.ultimo = Date.now(); await this.salvar(); this.espalhar(); return;
    }
    const f = id ? (m.fila || []).findIndex(c => c.id === id) : -1;
    if (f < 0) return;
    m.fila.splice(f, 1);
    const att = ws.deserializeAttachment() || {}; att.id = null; ws.serializeAttachment(att);
    try { ws.close(1000, 'saiu'); } catch (e) {}
    m.ultimo = Date.now(); await this.salvar(); this.espalhar();
  }
  // Pessoa conectada (pelo código do aparelho), para a fila não chamar quem não está mais no celular
  conectadoId(id) {
    const agora = Date.now();
    return this.ctx.getWebSockets().some(ws => {
      if (ws.readyState != null && ws.readyState !== 1) return false;
      const a = ws.deserializeAttachment() || {};
      if (a.id !== id) return false;
      let visto = a.visto || 0;
      try { const t = this.ctx.getWebSocketAutoResponseTimestamp(ws); if (t) visto = Math.max(visto, +t); } catch (e) {}
      return agora - visto < SILENCIO;
    });
  }
  // Troca no fim da partida: devolve true se alguém entrou
  // 02/12 (sugestão de um jogador, aprovada pelo dono: "quando a dupla perde e só tem um fora, quem entra é escolhido
  // arbitrariamente"; "meu grupo tira pedra maior"): com só um esperando na fila, saía sempre a mesma cadeira da dupla que
  // perdeu. Agora sai primeiro o robô da turma do bairro, se tiver; se forem duas pessoas, as duas tiram pedra, como na
  // calçada: quem tirar a maior (mais pontos) fica, a menor vai para a fila. As pedras vão no aviso da troca, para todos verem.
  ganhaChama(w) {
    const m = this.m, fila = m.fila || [], voltam = [], sairam = [], entraram = [];
    let saem = [0, 1, 2, 3].filter(k => k % 2 !== w), pedras = null;
    if (fila.filter(c => this.conectadoId(c.id)).length === 1) {
      const gente = saem.filter(k => { const c = m.cad[k]; return c && !c.bot && c.id; });
      if (gente.length < 2) saem = [saem.find(k => !gente.includes(k))];
      else {
        const t = tirarPedras(), sai = t[0][0] + t[0][1] > t[1][0] + t[1][1] ? 1 : 0;
        pedras = saem.map((k, i) => ({ nome: m.cad[k].nome, t: t[i], fica: i !== sai }));
        saem = [saem[sai]];
      }
    }
    for (const p of saem) {
      const i = fila.findIndex(c => this.conectadoId(c.id));
      if (i < 0) break;
      const c = m.cad[p];
      if (c && !c.bot && c.id) { voltam.push(Object.assign(c, { saiu: false, bot: false })); sairam.push(c.nome); }
      const novo = fila.splice(i, 1)[0];
      m.cad[p] = null; novo.nome = this.nomeUnico(novo.nome, p);
      m.cad[p] = novo; entraram.push(novo.nome);
    }
    if (!entraram.length) return false;
    fila.push(...voltam); m.fila = fila;
    // quem criou foi para a fila: quem ficou na mesa passa a mandar nela
    if (!m.cad.some(c => c && c.id === m.dono)) { const h = m.cad.find(c => c && !c.bot && c.id); if (h) m.dono = h.id; }
    const torneio = m.G.torneio;
    m.G = newGame(m.cad.map(c => c.nome)); m.G.torneio = torneio; this.formatoNoJogo(m.G); startHand(m.G); this.robosCarrocas(); m.robo = null; m.tempos = null; this.inicioDePartida();
    m.troca = Object.assign({ seq: m.seq + 1, entraram, sairam, ficam: [0, 1, 2, 3].filter(k => k % 2 === w).map(k => m.cad[k].nome) }, pedras ? { pedras } : {});
    return true;
  }
  // ---------- Planos (28/10) ----------
  // 03/11: mesa com os amigos criada por um sócio (ou que tem um sócio como dono agora): quem não tem plano joga até 3 por dia nela
  // 03/11: quantas partidas a pessoa (sem plano) já jogou hoje neste tipo de mesa e o limite dela aqui (o app mostra no fim da partida)
  meuUso(id) {
    const m = this.m; if (!id || !limitesAgora(this.env)) return null;
    const c = m.cad.concat(m.fila || []).find(x => x && !x.bot && x.id === id);
    if (!c || c.apoiador || !c.uso || c.uso.dia !== diaBR()) return null;
    if (c.conta === 'desafios') return { n: c.uso.desafios || 0, de: LIMITE.desafios, desafio: true };   // 04/11
    if (!m.publica && this.socioArg() === 'livre') return { quarta: true };   // 12/11: Quarta dos Amigos na mesa do sócio
    return m.publica ? { n: c.uso[tipoRapida(this.env)] || 0, de: limiteRapida(this.env) } : { n: c.uso.partidas || 0, de: this.mesaDeSocio() ? LIMITE.partidasSocio : LIMITE.partidas };
  }
  // 04/11 (dono): mesa de desafio entre Turmas (criada pelo botão Desafiar, com o Desafio das Confrarias aberto)
  mesaDesafio() { const m = this.m; return !!m && !m.publica && !!m.vs && edicao(this.env).aberto; }
  // Confronto de verdade: do lado de lá tem gente de outra Turma (é quando a vitória vale ponto)
  confronto() {
    const m = this.m, lado = w => new Set(m.cad.filter((c, p) => c && !c.bot && c.turma && p % 2 === w).map(c => c.turma));
    const a = lado(0), b = lado(1);
    return [...a].some(x => [...b].some(y => y !== x));
  }
  mesaDeSocio() { const m = this.m; return !!m && !m.publica && (!!m.daSocio || m.cad.some(c => c && !c.bot && c.id === m.dono && c.apoiador)); }
  // 12/11: o que vai para podeJogar: 'livre' na Quarta dos Amigos (mesa com os amigos de um sócio, fora a de desafio)
  socioArg() { return this.mesaDeSocio() ? (quartaValendo(this.env) && !this.mesaDesafio() ? 'livre' : true) : false; }
  // Conta 1 partida (mesa com os amigos) para quem não é Apoiador: na cadeira (na hora) e no banco (sem esperar)
  contarPartida(c) {
    if (this.m && this.m.quinta) return;   // 08/12: na Quinta das Duplas, quem não é sócio joga livre
    if (!c || c.bot || !c.id || c.apoiador || !limitesAgora(this.env)) return;   // 17/11: no Happy Hour não conta
    const dia = diaBR();
    // 04/11 (dono): na mesa de desafio, a partida contra outra Turma sai dos desafios do dia (até 2), não da partida grátis.
    // Se não for confronto de verdade (só uma Turma na mesa), conta como partida normal; quem já não tinha a partida
    // grátis e entrou pelo desafio gasta um desafio assim mesmo (ninguém joga sem limite chamando a mesa de desafio).
    if (this.mesaDesafio()) {
      const u = c.uso && c.uso.dia === dia ? c.uso : { dia, partidas: 0, publicas: 0, desafios: 0 };
      const temDesafio = (u.desafios || 0) < LIMITE.desafios, temPartida = (u.partidas || 0) < (this.mesaDeSocio() ? LIMITE.partidasSocio : LIMITE.partidas);
      if (temDesafio && (this.confronto() || !temPartida)) {
        c.uso = Object.assign({}, u, { desafios: (u.desafios || 0) + 1 }); c.conta = 'desafios';
        try { this.ctx.waitUntil(somarUso(this.env, c.id, 'desafios', dia)); } catch (e) {}
        return;
      }
    }
    // 12/11: Quarta dos Amigos, na mesa do sócio: a partida não gasta a partida grátis do dia (só entra na conta do painel)
    if (this.socioArg() === 'livre') { c.conta = 'quarta'; try { this.ctx.waitUntil(contarQuarta(this.env, c.id)); } catch (e) {} return; }
    c.conta = 'partidas';
    c.uso = c.uso && c.uso.dia === dia ? Object.assign({}, c.uso, { partidas: (c.uso.partidas || 0) + 1 }) : { dia, partidas: 1, publicas: 0 };
    const pr = somarUso(this.env, c.id, 'partidas', dia).then(() => c.uso.partidas >= (this.mesaDeSocio() ? LIMITE.partidasSocio : LIMITE.partidas) ? anotarLimite(this.env, c.rede, 'partidas', c.id, c.nome) : null);
    try { this.ctx.waitUntil(pr); } catch (e) {}
  }
  contarPartidas() { for (const c of this.m.cad) this.contarPartida(c); }
  // Mesa rápida: no fim de cada partida completa, conta 1 para quem não é sócio e estava sentado (o robô que guardava o
  // lugar de alguém não conta para ninguém). Na hora, para ninguém escapar fechando o app na tela do resultado.
  async contarPublicas() {
    const m = this.m, G = m.G, r = G && G.result;
    if (!m.publica || !G || G.phase !== 'handEnd' || !r || r.matchWinner == null || r.limite || !limitesAgora(this.env)) return;
    r.limite = true; m.cotaFim = [null, null, null, null];   // 21/12: o que o fim da partida diz a cada um (gastou ou não a partida grátis)
    if (!(await this.conferirSocios())) return;   // 10/11: banco fora do ar: não conta (ninguém sai por engano)
    const dia = diaBR();
    for (const [p, c] of m.cad.entries()) {
      if (!c || c.bot || c.saiu || !c.id || c.apoiador) continue;
      // 09/12: entrou depois da 1ª mão (1 vez por dia). 15/12: também a partida que não contou pra ela (a turma jogou por ela
      // mais de 3 vezes): a primeira do dia não gasta a partida grátis; da segunda em diante, gasta (ninguém joga sem limite assim)
      const naoContou = (m.naPartida && m.naPartida[p] !== c.id) || (m.robo && m.robo.partida[p]);
      if (naoContou && await meioLivre(this.env, c.id, dia)) { m.cotaFim[p] = 'livre'; continue; }
      m.cotaFim[p] = 'gastou';
      const campo = G.intervalo ? 'intervalo' : 'publicas', lim = G.intervalo ? LIMITE.intervalo : LIMITE.publicas;   // 01/12: a partida do intervalo conta à parte
      c.uso = c.uso && c.uso.dia === dia ? Object.assign({}, c.uso, { [campo]: (c.uso[campo] || 0) + 1 }) : { dia, partidas: 0, publicas: 0, [campo]: 1 };
      try { await somarUso(this.env, c.id, campo, dia); if (c.uso[campo] >= lim) await anotarLimite(this.env, c.rede, campo, c.id, c.nome); } catch (e) {}
    }
  }
  // Tira da mesa (e da fila, no fim da partida) quem já jogou a partida de hoje (mesa rápida: a de hoje): recebe o
  // aviso e o convite para o plano
  tirarSemPartida(comFila) {
    const m = this.m, pub = !!m.publica; if (!limitesAgora(this.env)) return false;
    const fora = [], pessoa = new Set();   // 12/11: quem somou partidas de outro aparelho recebe o aviso do limite por pessoa
    const socio = this.socioArg(), des = this.mesaDesafio();
    m.cad.forEach((c, p) => { if (c && !c.bot && !podeJogar(c, this.env, pub, socio, des)) { fora.push(c.id); if (c.outros) pessoa.add(c.id); m.cad[p] = null; } });
    if (comFila && m.fila) m.fila = m.fila.filter(c => { if (podeJogar(c, this.env, pub, socio, des)) return true; fora.push(c.id); if (c.outros) pessoa.add(c.id); return false; });
    if (!fora.length) return false;
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (a.id && fora.includes(a.id)) { const pes = pessoa.has(a.id); a.id = null; ws.serializeAttachment(a); this.recusar(ws, pub ? 'limite-rapida' : des ? 'limite-desafio' : 'limite', pes ? { pessoa: true } : null); }
    }
    if (!m.cad.some(c => c && c.id === m.dono)) { const h = m.cad.find(c => c && !c.bot && c.id); if (h) m.dono = h.id; }
    return true;
  }
  // Cadeira de robô (que não guarda lugar de ninguém) vai para o primeiro da fila conectado
  puxarDaFila() {
    const m = this.m, fila = m.fila || [];
    for (let p = 0; p < 4; p++) {
      const c = m.cad[p]; if (!c || !c.bot || c.lugarDe) continue;
      const i = fila.findIndex(x => this.conectadoId(x.id) && podeJogar(x, this.env, false, this.socioArg(), this.mesaDesafio())); if (i < 0) break;
      const novo = fila.splice(i, 1)[0];
      m.cad[p] = null; novo.nome = this.nomeUnico(novo.nome, p); m.cad[p] = novo;
      if (m.G) m.G.names[p] = novo.nome;
    }
    m.fila = fila;
  }
  // Modo torneio: quem criou a mesa liga na sala (não vale na mesa rápida)
  async ligarTorneio(on) {
    const m = this.m; if (m.quinta) return;
    if (m.fase !== 'espera' || m.publica || !!m.torneio === !!on) return;
    m.torneio = !!on; m.ultimo = Date.now();
    await this.salvar(); this.espalhar();
  }
  // 18/11 (sugestões #35 e #36): quem criou a mesa com os amigos, sendo sócio, escolhe na sala até quantos pontos (100, 150
  // ou 200) e quantas partidas (1, melhor de 3 ou melhor de 5). Mesa rápida e desafio entre Turmas: sempre 200, melhor de 3.
  async trocarFormato(ws, msg) {
    const m = this.m; if (m.quinta) return;
    if (m.fase !== 'espera' || m.publica || this.mesaDesafio()) return;
    if (this.temasDoDono()) { this.enviar(ws, { t: 'erro', cod: 'formato-socio' }); return; }   // dono sem plano (com os limites valendo)
    const alvo = [100, 150, 200].includes(+msg.alvo) ? +msg.alvo : (m.alvo || 200), vence = [1, 2, 3].includes(+msg.vence) ? +msg.vence : (m.vence || 2);
    const vez = VEZ_OPCOES.includes(+msg.vez) ? +msg.vez : (m.vezS || VEZ_PADRAO);   // 15/12 (NPS): o tempo da jogada
    if (alvo === (m.alvo || 200) && vence === (m.vence || 2) && vez === (m.vezS || VEZ_PADRAO)) return;
    if (alvo === 200) delete m.alvo; else m.alvo = alvo;
    if (vence === 2) delete m.vence; else m.vence = vence;
    if (vez === VEZ_PADRAO) delete m.vezS; else m.vezS = vez;
    m.ultimo = Date.now();
    await this.salvar(); this.espalhar();
  }
  // 01/12 (pedido do dono): Intervalo da Facul. Na terça, das 20h às 23h (08/12: era até as 22h), a mesa rápida vai até 100 pontos (a partida do
  // intervalo, que conta como as de 200). Vale para cada partida que começa; fora do horário, volta para 200.
  formatoIntervalo(G) { if (!G) return G; if (quintaValendo(this.env)) { G.alvo = QUINTA_ALVO; G.intervalo = 'quinta'; } else if (intervaloValendo(this.env)) { G.alvo = INTERVALO_ALVO; G.intervalo = true; } else if (G.intervalo) { delete G.alvo; delete G.intervalo; } return G; }
  formatoNoJogo(G) { const m = this.m; if (m.publica && !this.mesaDesafio()) return this.formatoIntervalo(G); if (m.publica || this.mesaDesafio()) return G; if (m.alvo) G.alvo = m.alvo; if (m.vence) G.vence = m.vence; if (this.carrocasValendo()) G.regraCarrocas = true; return G; }
  // 09/12 (dono: "as regras das carroças não estão no regulamento oficial, mas é uma prática dos jogadores locais. Podemos
  // fazer como opcional se as duas duplas aceitarem"): só na mesa com os amigos. Quem criou liga na sala; cada pessoa
  // sentada toca em Aceito. Valendo só se todas aceitaram; senão, a partida vai com a regra oficial.
  carrocasValendo() {
    const m = this.m, k = m.carrocas;
    if (!k || !k.on || m.publica || m.quinta || this.mesaDesafio()) return false;
    const hs = m.cad.filter(c => c && !c.bot && c.id);
    return hs.length > 0 && hs.every(c => k.aceito && k.aceito[c.id] === true);
  }
  async ligarCarrocas(on) {
    const m = this.m;
    if (m.fase !== 'espera' || m.publica || m.quinta || this.mesaDesafio() || !!(m.carrocas && m.carrocas.on) === !!on) return;
    m.carrocas = on ? { on: true, aceito: { [m.dono]: true } } : null; m.ultimo = Date.now();
    await this.salvar(); this.espalhar();
  }
  async aceitarCarrocas(p, sim) {
    const m = this.m, c = m.cad[p];
    if (m.fase !== 'espera' || !m.carrocas || !m.carrocas.on || !c || c.bot || !c.id) return;
    m.carrocas.aceito[c.id] = !!sim; m.ultimo = Date.now();
    await this.salvar(); this.espalhar();
  }
  robosCarrocas() { const m = this.m, G = m && m.G; if (G && G.regraCarrocas) anunciarRobos(G, p => !!(m.cad[p] && m.cad[p].bot)); }
  async anunciar4(p) {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || !anunciarQuatro(G, p)) return;
    m.seq++; m.ultimo = Date.now();   // não muda a vez nem o relógio de quem está jogando
    this.agendar(); await this.salvar(); this.espalhar();
  }
  async escolhaCinco(p, msg) {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || G.phase !== 'cinco' || !G.cinco || G.cinco.p !== p) return;
    escolherCinco(G, p, !!msg.ficar); this.robosCarrocas();
    return this.depoisDaAcao(null, (G.events || []).some(e => e.type === 'redeal') ? this.tempoDistribuir() : 0);
  }
  // Pedir ponto: não muda a vez (nem o relógio de quem está jogando)
  async pontoPedido(p) {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || !G.pedirPonto || G.phase !== 'play') return;
    pedirPonto(G, p);
    m.seq++; m.ultimo = Date.now();
    this.agendar(); await this.salvar(); this.espalhar();
  }
  // as mesas que quem manda na mesa pode usar (null = todas)
  temasDoDono() {
    const m = this.m; if (!m || m.publica || !limitesValem(this.env)) return null;
    const d = m.cad.concat(m.fila || []).find(c => c && !c.bot && c.id === m.dono);
    return d && d.apoiador ? null : temasGratis();
  }
  temaPermitido(t) {
    // 10/11: a mesa do campeão só quem ganhou a última Copa dos Sócios escolhe (e todo mundo da mesa joga nela)
    if (t === 'campeao') { const m = this.m, d = m && m.cad.concat(m.fila || []).find(c => c && !c.bot && c.id === m.dono); return !!(d && d.campeao); }
    if (t === 'confraria') { const m = this.m, d = m && m.cad.concat(m.fila || []).find(c => c && !c.bot && c.id === m.dono); return !!(d && d.campea); }   // 10/11: Mesa da Campeã (Desafio das Confrarias)
    if (t === 'natal' && !natalNoAr()) return false;   // 18/11: a de Natal só de 1º a 25/12
    if (t === 'reveillon' && !reveillonNoAr()) return false;   // 25/11: a do Réveillon só de 26/12 a 1º/1
    const so = this.temasDoDono(); return !TEMAS_FORA.includes(t) && (!so || so.includes(t));
  }   // 03/11: a Manaus 357 saiu do jogo; 10/11: a Branca também
  async trocarTema(id) {
    const m = this.m, t = temaOk(id);
    if (!t || t === m.tema) return;
    if (!this.temaPermitido(t)) { const ws = this.ctx.getWebSockets().find(w => (w.deserializeAttachment() || {}).id === m.dono); if (ws) this.enviar(ws, { t: 'erro', cod: 'mesa-socio' }); return; }
    m.tema = t; m.temaDono = true; m.temaSorteado = false; m.ultimo = Date.now();   // 28/10: a escolha de quem criou fica
    await this.salvar(); this.espalhar();
  }
  // Na espera: o segundo senta de adversário, o terceiro de parceiro do primeiro, o quarto completa.
  // Se um robô da turma já sentou nessa cadeira (mesa rápida), a pessoa fica com ela.
  cadeiraNaEspera(lado) {
    const m = this.m, gd = m.guarda && m.guarda.ate > Date.now() ? m.guarda.p : -1;   // 08/12: a cadeira guardada para o parceiro da dupla
    const livre = i => (!m.cad[i] || m.cad[i].bot) && i !== gd;
    if (lado != null) { const i = [1, 2, 3, 0].find(i => i % 2 === lado && livre(i)); if (i != null) return i; }   // 17/11
    // 17/12 (dono: "quando eu e o meu parceiro entramos na mesa pra jogar em dupla, ele não começa posicionado na minha frente"):
    // na sala da dupla (mesa rápida em dupla e Quinta das Duplas), quem chega senta na frente de quem criou
    if (m.paraDupla && lado == null) { const d = m.cad.findIndex(c => c && !c.bot && c.id === m.dono), f = d >= 0 ? (d + 2) % 4 : 2; if (livre(f)) return f; }
    // 21/12: na Quinta das Duplas, quem chega sozinho senta de parceiro de quem está sem parceiro
    if (lado == null && this.naQuinta()) { const d = [2, 3, 0, 1].find(i => livre(i) && this.ehGente((i + 2) % 4)); if (d != null) return d; }
    return [1, 2, 3, 0].find(livre);
  }
  // Mesa rápida: a turma do bairro vai chegando em momentos sorteados da espera (ex.: faltando 15, 12 e 7 s),
  // um de cada vez, entre ~18 s e 3 s antes de começar, com pelo menos 1,5 s entre um e outro
  sortearChegadas(iniciaEm) {
    const E = this.T.espera, de = iniciaEm - E * 0.88, ate = iniciaEm - E * 0.15, folga = E * 0.075;
    for (let tent = 0; tent < 50; tent++) {
      const t = [0, 1, 2].map(() => de + Math.random() * (ate - de)).sort((a, b) => a - b);
      if (t[1] - t[0] >= folga && t[2] - t[1] >= folga) return t;
    }
    return [de, (de + ate) / 2, ate];
  }
  // Hora do próximo robô sentar na espera da mesa rápida
  horaDoRobo() {
    const m = this.m;
    if (Array.isArray(m.chegadas)) return m.chegadas.length ? m.chegadas[0] : Infinity;
    return Math.max(m.iniciaEm - this.T.sentaRobo, m.proxRobo || 0);
  }
  // Um robô senta numa cadeira vazia (sorteada), com um nome que ninguém da mesa está usando
  sentarUmRobo() {
    const m = this.m, vazias = [1, 2, 3, 0].filter(k => !m.cad[k]);
    if (!vazias.length) return;
    const usados = m.cad.filter(Boolean).map(c => c.nome.toLowerCase());
    const nomes = BOT_NAMES.filter(n => !usados.includes(n.toLowerCase()));
    const k = vazias[Math.floor(Math.random() * vazias.length)];
    m.cad[k] = { id: null, nome: nomes[Math.floor(Math.random() * nomes.length)], av: null, nv: nivelRobo(), bot: true, saiu: false };
  }
  // Robôs da turma nas cadeiras vazias, com nomes que ninguém da mesa está usando
  sentarRobos() {
    const m = this.m;
    const usados = m.cad.filter(Boolean).map(c => c.nome.toLowerCase());
    const livres = BOT_NAMES.filter(n => !usados.includes(n.toLowerCase()));
    for (let i = livres.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [livres[i], livres[j]] = [livres[j], livres[i]]; }
    m.cad = m.cad.map(c => c || { id: null, nome: livres.pop(), av: null, nv: nivelRobo(), bot: true, saiu: false });
  }
  // 24/11 (uma mesa por vez)
  daPessoa(c, id, pe) { return !!(c && !c.bot && !c.saiu && ((id && c.id === id) || (pe && c.pe === pe))); }
  ocupado(b) {
    const m = this.viva(), id = String((b && b.id) || ''), pe = String((b && b.pe) || '');
    if (!m || (!id && !pe)) return { ocupado: false };
    const p = m.cad.findIndex((c, k) => this.daPessoa(c, id, pe) && this.conectado(k));
    return p < 0 ? { ocupado: false } : { ocupado: true, codigo: m.codigo, publica: !!m.publica, mesmo: m.cad[p].id === id };
  }
  // "Sair de lá e jogar aqui": a pessoa sai desta mesa (como se tocasse em Sair: no meio da partida, um robô assume e conta
  // como saída no meio) e o app que ainda estava nela recebe o aviso de que ela foi para outra mesa
  async liberar(b) {
    const m = this.viva(), id = String((b && b.id) || ''), pe = String((b && b.pe) || '');
    if (!m || (!id && !pe)) return { ok: false };
    const ids = new Set(); let mudou = false;
    m.cad.forEach((c, p) => {
      if (!this.daPessoa(c, id, pe)) return;
      ids.add(c.id); mudou = true;
      if (m.fase === 'espera') {
        m.cad[p] = null;
        const i = !m.publica ? (m.fila || []).findIndex(x => this.conectadoId(x.id)) : -1;
        if (i >= 0) { const novo = m.fila.splice(i, 1)[0]; novo.nome = this.nomeUnico(novo.nome, p); m.cad[p] = novo; }
      } else this.substituir(p, 'saiu');
    });
    for (const k of Object.keys(m.chegando || {})) { const c = m.chegando[k]; if (c && this.daPessoa(c, id, pe)) { ids.add(c.id); delete m.chegando[k]; mudou = true; } }   // 25/11: esperava a próxima mão aqui
    if (m.fase === 'jogo' && !m.cad.some(c => c && !c.bot) && m.chegando) this.sentarChegando(false, true);   // 25/11: senão a mesa acabaria com alguém esperando
    if (!mudou) return { ok: true };
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (a.id && ids.has(a.id)) { this.enviar(ws, { t: 'erro', cod: 'foi-outra-mesa' }); a.id = null; ws.serializeAttachment(a); try { ws.close(4006, 'outra-mesa'); } catch (e) {} }
    }
    const humanos = m.cad.filter(c => c && !c.bot);
    if (!humanos.length) { await this.apagar(); return { ok: true }; }
    if (!humanos.some(c => c.id === m.dono)) m.dono = humanos[0].id;
    m.ultimo = Date.now();
    if (m.fase === 'jogo') this.agendar();
    await this.salvar(); this.espalhar();
    return { ok: true };
  }
  // a outra mesa em que a pessoa está sentada e conectada (pergunta à fila e confirma com a própria mesa); erro: deixa entrar
  async liberarEm(codigo, quem) { await liberarEm(this.env, codigo, quem.id, quem.pe); }
  async outraMesa(quem) { return outraMesaDe(this.env, quem.id, quem.pe, this.m ? this.m.codigo : ''); }   // 25/12: a mesa pode ter acabado
  recusar(ws, cod, extra) { this.enviar(ws, Object.assign({ t: 'erro', cod }, extra || {})); try { ws.close(4000, cod); } catch (e) {} }   // 12/11: extra (pessoa: o limite é por pessoa)
  nomeUnico(nome, p) {
    const usados = this.m.cad.filter((c, k) => c && k !== p).concat(this.m.fila || []).map(c => c.nome.toLowerCase());
    if (!usados.includes(nome.toLowerCase())) return nome;
    for (let n = 2; n < 9; n++) { const t = `${nome.slice(0, 13)} ${n}`; if (!usados.includes(t.toLowerCase())) return t; }
    return nome;
  }

  async sentar(p, k) {
    if (this.m && this.m.quinta) return;   // 08/12: na Quinta, cada dupla fica do seu lado (ninguém troca de cadeira)
    const m = this.m;
    if (m.fase !== 'espera' || !Number.isInteger(k) || k < 0 || k > 3 || m.cad[k]) return;
    m.cad[k] = m.cad[p]; m.cad[p] = null; m.ultimo = Date.now();
    await this.salvar(); this.espalhar();
  }

  // 3.38.1 (pedido do dono): mesa com os amigos só começa com pelo menos 2 pessoas; os robôs completam o resto.
  // (Quem chega depois continua entrando no lugar de um robô, e quem sai continua sendo trocado por um robô.)
  minAmigos() { const n = Number(this.env && this.env.AMIGOS_MIN); return n >= 1 && n <= 4 ? n : 2; }
  async comecarAmigos(ws) {
    const m = this.m;
    if (m.quinta) return;   // 08/12: a disputa da Quinta começa sozinha, com as 4 pessoas
    if (m.fase !== 'espera') return;
    await this.conferirSocios();   // 10/11
    if (m.fase !== 'espera') return;
    if (m.paraDupla) return this.enviar(ws, { t: 'erro', cod: 'so-dupla' });   // 08/12: a sala da dupla (paraDupla) só leva para a mesa rápida
    if (!m.publica && this.tirarSemPartida(false)) { await this.salvar(); this.espalhar(); }
    const gente = m.cad.filter(c => c && !c.bot).length, min = this.minAmigos();
    if (gente < min) return this.enviar(ws, { t: 'erro', cod: 'poucos', min });
    return this.comecar();
  }
  // ---------- 08/12: Quinta das Duplas (quinta.js) ----------
  // a fila abre a mesa com as duas primeiras duplas: cada dupla de um lado (0 e 2; 1 e 3). Ninguém senta pelo número.
  async quintaAbrir(b) {
    if (this.viva()) return Response.json({ erro: 'ocupado' }, { status: 409 });
    const d = (Array.isArray(b && b.duplas) ? b.duplas : []).map(l => (Array.isArray(l) ? l : []).map(x => this.pessoa(x)).filter(Boolean));
    if (d.length !== 2 || d[0].length !== 2 || d[1].length !== 2) return Response.json({ erro: 'dados' }, { status: 400 });
    const agora = Date.now();
    this.m = { codigo: limpa(b.codigo, 5), criada: agora, ultimo: agora, fase: 'espera', seq: 0, dono: d[0][0].id,
      cad: [d[0][0], d[1][0], d[0][1], d[1][1]], G: null, proximo: null, turnoDesde: agora, porRobo: null,
      publica: false, daSocio: false, vs: null, iniciaEm: null, alvo: QUINTA.alvo, vence: QUINTA.vence,
      quinta: { ate: agora + QUINTA.chegar, comecaEm: null, reisK: null, reisT: null, seq: 0 } };
    this.papo = []; this.denunciadas = new Set(); await this.ctx.storage.delete('papo');
    this.vozes = new Map();
    this.agendar(); await this.salvar();
    return Response.json({ ok: true }, { status: 201 });
  }
  // a fila manda a próxima dupla para a mesa onde os vencedores esperam
  async quintaDesafiantes(b) {
    const m = this.viva();
    if (!m || !m.quinta || m.fase !== 'espera' || m.quinta.reisT == null) return Response.json({ erro: 'fim' }, { status: 410 });
    const d = (Array.isArray(b && b.pess) ? b.pess : []).map(x => this.pessoa(x)).filter(Boolean);
    if (d.length !== 2) return Response.json({ erro: 'dados' }, { status: 400 });
    const t = 1 - m.quinta.reisT;
    if (m.cad[t] || m.cad[t + 2]) return Response.json({ erro: 'fim' }, { status: 410 });
    m.cad[t] = d[0]; m.cad[t + 2] = d[1];
    m.quinta.ate = Date.now() + QUINTA.chegar; m.quinta.comecaEm = null; m.ultimo = Date.now();
    this.agendar(); await this.salvar(); this.espalhar();
    return Response.json({ ok: true }, { status: 200 });
  }
  // as 4 pessoas sentadas e conectadas: a disputa começa em instantes (alguém saiu da conexão: espera de novo)
  quintaPronta(agenda = true) {
    const m = this.m; if (!m || !m.quinta || m.fase !== 'espera') return;
    const todos = [0, 1, 2, 3].every(k => m.cad[k] && !m.cad[k].bot && this.conectado(k));
    if (!todos) m.quinta.comecaEm = null;
    else if (!m.quinta.comecaEm) m.quinta.comecaEm = Date.now() + QUINTA.comecar;
    if (agenda) this.agendar();
  }
  // o tempo de chegar acabou (ou alguém saiu na espera): a dupla completa fica como dona da mesa; a incompleta sai
  async quintaChegada() {
    const m = this.m, q = m.quinta, ok = t => [t, t + 2].every(k => m.cad[k] && !m.cad[k].bot && this.conectado(k));
    const t0 = ok(0), t1 = ok(1);
    if (t0 && t1) { q.ate = null; this.quintaPronta(); await this.salvar(); this.espalhar(); return; }
    const fica = q.reisT != null && ok(q.reisT) ? q.reisT : t0 ? 0 : t1 ? 1 : null;
    const sai = [0, 1, 2, 3].filter(k => fica == null || k % 2 !== fica);
    const ids = sai.map(k => m.cad[k] && m.cad[k].id).filter(Boolean);
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {}; if (!a.id || !ids.includes(a.id)) continue;
      this.enviar(ws, { t: 'quinta', fim: 'naoveio' }); a.id = null; ws.serializeAttachment(a); try { ws.close(4003, 'quinta'); } catch (e) {}
    }
    for (const k of sai) m.cad[k] = null;
    if (fica == null) { await this.quintaAvisarFila('/quinta/fechou', { codigo: m.codigo }); await this.apagar(); return; }
    const venc = [fica, fica + 2].map(k => m.cad[k]), kv = chaveDupla(venc.map(c => c.id));
    if (q.reisK !== kv) { q.reisK = kv; q.seq = 0; }
    q.reisT = fica; q.ate = null; q.comecaEm = null;
    m.ultimo = Date.now(); this.agendar(); await this.salvar(); this.espalhar();
    await this.quintaAvisarFila('/quinta/resultado', { codigo: m.codigo, venc: venc.map(c => this.pq(c)), perd: [], semDisputa: true, sairam: ids });
  }
  pq(c) { return { id: c.id, nome: c.nome, av: c.av || null, nv: c.nv || 1, bairro: c.bairro || null }; }
  async quintaAvisarFila(rota, corpo) {
    try { await this.env.MESA.get(this.env.MESA.idFromName('quinta')).fetch('https://mesa' + rota, { method: 'POST', body: JSON.stringify(corpo) }); } catch (e) {}
  }
  // 60 s sem conexão no meio da disputa: W.O. (devolve a cadeira, ou -1)
  quintaAusente() {
    const m = this.m, agora = Date.now();
    for (let p = 0; p < 4; p++) {
      const c = m.cad[p]; if (!c || c.bot || !c.id) continue;
      if (this.conectado(p)) { if (c.foraDesde) delete c.foraDesde; continue; }
      if (!c.foraDesde) { c.foraDesde = agora; continue; }
      if (agora - c.foraDesde >= QUINTA.largou - 50) return p;
    }
    return -1;
  }
  // o tempo acabou TEMPO_SEGUIDOS vezes seguidas (conectado): W.O.
  quintaSeguidos(p) {
    const m = this.m, c = m.cad[p]; if (!c || c.bot || !c.id || !this.conectado(p)) return false;
    const s = m.seguidos || (m.seguidos = [0, 0, 0, 0]); s[p] = (s[p] || 0) + 1;
    return s[p] >= TEMPO_SEGUIDOS;
  }
  // fim da disputa (ou W.O. de woP): quem ganhou fica na mesa esperando a próxima dupla; quem perdeu sai (a fila põe a dupla
  // no fim dela); o placar da Quinta é da fila
  async quintaFim(w, woP) {
    const m = this.m; if (!m || !m.quinta) return;
    const gente = k => { const c = m.cad[k]; return c && !c.bot && c.id ? c : null; };
    const venc = [w, w + 2].map(gente).filter(Boolean), perd = [1 - w, 3 - w].map(gente).filter(Boolean);
    const woId = woP != null && m.cad[woP] ? m.cad[woP].id : null;
    const kv = chaveDupla(venc.map(c => c.id));
    m.quinta.seq = m.quinta.reisK === kv ? (m.quinta.seq || 0) + 1 : 1; m.quinta.reisK = kv; m.quinta.reisT = w;
    const aberta = quintaValendo(this.env);
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {}; if (!a.id) continue;
      if (perd.some(c => c.id === a.id)) {
        this.enviar(ws, { t: 'quinta', fim: woId ? (a.id === woId ? 'wo' : 'wo-parceiro') : 'perdeu', fila: !woId && aberta });
        a.id = null; ws.serializeAttachment(a); try { ws.close(4003, 'quinta'); } catch (e) {}
      } else if (venc.some(c => c.id === a.id)) this.enviar(ws, { t: 'quinta', fim: aberta ? 'venceu' : 'acabou', seq: m.quinta.seq, wo: !!woId });
    }
    for (const k of [1 - w, 3 - w]) m.cad[k] = null;
    for (const k of [w, w + 2]) if (m.cad[k]) delete m.cad[k].foraDesde;
    m.G = null; m.fase = 'espera'; m.robo = null; m.tempos = null; m.seguidos = null; m.porRobo = null;
    delete m.prontos; delete m.prontosSeq; delete m.proximaPedida; delete m.chegando; delete m.naPartida;
    m.quinta.comecaEm = null; m.quinta.ate = null; m.quinta.fecharEm = aberta ? null : Date.now() + 8000;   // depois das 23h: a mesa fecha
    m.seq++; m.ultimo = Date.now();
    this.agendar(); await this.salvar(); this.espalhar();
    await this.quintaAvisarFila('/quinta/resultado', { codigo: m.codigo, venc: venc.map(c => this.pq(c)), perd: perd.map(c => this.pq(c)), wo: woId, seq: m.quinta.seq, fechar: !aberta });
    if (this.m) { this.agendar(); await this.salvar(); }
  }

  async comecar() {
    const m = this.m;
    if (m.fase !== 'espera') return;
    await this.conferirSocios();   // 10/11: sócio nunca conta partida grátis
    if (m.fase !== 'espera') return;
    this.sentarRobos();
    m.G = newGame(m.cad.map(c => c.nome)); m.G.torneio = !!m.torneio && !m.publica; this.formatoNoJogo(m.G); startHand(m.G); this.robosCarrocas(); m.robo = null; m.tempos = null; this.inicioDePartida();
    if (!m.publica) this.contarPartidas();   // planos (28/10)
    m.fase = 'jogo'; m.seq++; m.porRobo = null; m.iniciaEm = null;
    m.ultimo = Date.now(); m.turnoDesde = m.ultimo + this.tempoDistribuir();   // 28/10: os 20 s contam depois de distribuir
    this.agendar(this.tempoDistribuir());
    await this.salvar(); this.espalhar();
    await this.registrarAtiva();
    // 11/11 (pedido do dono): confronto do Desafio começando: aviso no celular das duas Turmas (e do dono) para assistir
    try { const cf = this.confrontoVivo(m); if (cf) this.ctx.waitUntil(avisarConfronto(this.env, cf, m.cad.filter(c => c && !c.bot && c.id).map(c => c.id)).catch(() => {})); } catch (e) {}
  }

  // 11/12 (auditoria e jogadora: "levantei a 4|5, o tempo acabou e o sistema jogou outra"): o celular avisa a pedra que a pessoa
  // levantou; se o tempo acabar, a turma joga essa (o celular jogava sozinho 1,4 s antes do fim, e com internet lenta a jogada
  // chegava depois do tempo)
  async levantei(p, msg) {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || G.phase !== 'play' || G.turn !== p || msg.seq !== m.seq) return;
    if (!Array.isArray(msg.pedra)) { if (m.levantada && m.levantada.p === p) { delete m.levantada; await this.salvar(); } return; }
    const k = tkey(msg.pedra);
    if (!G.hands[p].some(x => tkey(x) === k)) return;
    if (m.levantada && m.levantada.p === p && m.levantada.k === k && m.levantada.seq === m.seq) return;   // 15/12: a mesma de antes: não grava de novo
    m.levantada = { p, k, seq: m.seq };
    await this.salvar();
  }
  // a jogada de quem deixou o tempo acabar: a pedra que levantou (no lado que a turma escolheria para ela) ou a da turma
  jogadaDaVez(G, p) {
    const L = this.m.levantada;
    if (L && L.p === p && L.seq === this.m.seq) {
      const i = G.hands[p].findIndex(x => tkey(x) === L.k), dela = legalMoves(G, p).filter(x => x.i === i);
      if (dela.length === 1) return dela[0];
      if (dela.length > 1) {
        try { const so = Object.assign({}, G, { hands: G.hands.map((h, q) => q === p ? [h[i]] : h) }), b = botChoose(so, p); if (b) { const mv = dela.find(x => x.side === b.side); if (mv) return mv; } } catch (e) {}
        return dela[0];
      }
    }
    return botChoose(G, p);
  }
  async jogar(ws, p, msg) {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || G.phase !== 'play' || G.turn !== p) return this.enviar(ws, { t: 'erro', cod: 'vez' });
    if (msg.seq !== m.seq) return this.enviar(ws, { t: 'erro', cod: 'mudou' });
    const t = Array.isArray(msg.pedra) ? msg.pedra : [];
    const i = G.hands[p].findIndex(x => tkey(x) === tkey(t));
    const mv = legalMoves(G, p).find(x => x.i === i && x.side === msg.lado);
    if (!mv) return this.enviar(ws, { t: 'erro', cod: 'jogada' });
    // 3.41: ritmo da jogada (tempo desde que a vez chegou); vai para o banco no fim da mão
    const c = m.cad[p], dt = Date.now() - (m.turnoDesde || 0);
    if (c && !c.bot && c.id && m.turnoDesde && dt >= 0 && dt < 120000) {
      const r = (m.ritmo || (m.ritmo = {}))[c.id] || (m.ritmo[c.id] = { n: 0, rapidas: 0, soma: 0 });
      r.n++; if (dt < RAPIDA_MS) r.rapidas++; r.soma += Math.min(dt, 30000);
    }
    if (m.seguidos) m.seguidos[p] = 0;   // 24/11: jogou: zera as vezes seguidas sem jogar
    applyMove(G, p, mv);
    await this.depoisDaAcao(null);
    this.reacaoDosRobos();
  }

  // 18/11 (sugestão de jogador): fim da mão. Cada pessoa conectada toca em Pronto; a próxima começa quando todas tocarem
  // ou quando o tempo acabar (20 s na mão, 30 s no fim da partida). Ninguém corta mais a leitura dos outros.
  limiteLeitura() {
    const r = this.m.G && this.m.G.result;
    if (this.m.quinta) return r && r.gameWinner != null ? QUINTA.fimDisputa : r && r.matchWinner != null ? QUINTA.entrePartidas : this.T.leitura;   // 08/12: Quinta
    return r && r.matchWinner != null ? this.T.leituraPartida : this.T.leitura;
  }
  largouMs() { return this.m && this.m.quinta ? QUINTA.largou : this.T.largou; }   // 08/12: na Quinta, 60 s sem conexão é W.O.
  precisamPronto() { const m = this.m; return [0, 1, 2, 3].filter(p => m.cad[p] && !m.cad[p].bot && m.cad[p].id && this.conectado(p)); }
  prontosAgora() { const m = this.m; return m.prontosSeq === m.seq ? this.precisamPronto().filter(p => (m.prontos || []).includes(p)) : []; }
  todosProntos() { const q = this.precisamPronto(); return q.length > 0 && this.prontosAgora().length === q.length; }
  async proxima(msg, p) {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || G.phase !== 'handEnd' || msg.seq !== m.seq) return;
    if (p != null && p >= 0) {
      if (m.prontosSeq !== m.seq) { m.prontosSeq = m.seq; m.prontos = []; }
      if (!m.prontos.includes(p)) m.prontos.push(p);
    }
    if (!this.todosProntos() && Date.now() < m.turnoDesde + this.limiteLeitura() - 50) { this.agendar(); await this.salvar(); this.espalhar(); return; }
    return this.avancar();
  }
  // 02/12 (dono: "botão revanche"): no fim da partida, quem tocou em Revanche (ou Próxima partida) fica; quem não tocou até o
  // tempo acabar sai da mesa e um robô da turma do bairro senta no lugar (na mesa com os amigos, a fila entra depois). O lugar
  // que o robô guardava para quem caiu no meio da partida também fica livre. Devolve 'nada', 'tirou' ou 'vazia'.
  tirarSemRevanche(ok) {
    const m = this.m;
    let tirou = false;
    for (let p = 0; p < 4; p++) {
      const c = m.cad[p]; if (!c) continue;
      if (c.bot) { if (c.lugarDe) { delete c.lugarDe; tirou = true; } continue; }
      if (!c.id || ok.includes(p)) continue;
      for (const ws of this.ctx.getWebSockets()) {
        const a = ws.deserializeAttachment() || {};
        if (a.id !== c.id) continue;
        this.enviar(ws, { t: 'erro', cod: a.rev ? 'revanche' : 'nao-existe' });
        a.id = null; ws.serializeAttachment(a); try { ws.close(4000, 'revanche'); } catch (e) {}
      }
      const usados = m.cad.filter(Boolean).map(x => x.nome.toLowerCase());
      const livres = BOT_NAMES.filter(n => !usados.includes(n.toLowerCase()));
      const robo = livres[Math.floor(Math.random() * livres.length)] || 'Juca';
      m.cad[p] = { id: null, nome: robo, av: null, nv: nivelRobo(), bot: true, saiu: false };
      if (m.G) m.G.names[p] = robo;
      tirou = true;
    }
    if (!tirou) return 'nada';
    const humanos = m.cad.filter(x => x && !x.bot);
    if (!humanos.length) return 'vazia';
    if (!humanos.some(x => x.id === m.dono)) m.dono = humanos[0].id;
    return 'tirou';
  }
  // quem já tocou e quem falta, pelo nome (só no fim da partida)
  revancheVista() {
    const m = this.m, G = m.G, r = G && G.result;
    if (!G || G.phase !== 'handEnd' || !r || r.matchWinner == null) return null;
    const ok = m.prontosSeq === m.seq ? (m.prontos || []) : [], sim = [], nao = [];
    m.cad.forEach((c, p) => { if (c && !c.bot && c.id) (ok.includes(p) ? sim : nao).push(c.nome); });
    return { sim, nao };
  }
  async avancar() {
    const m = this.m, G = m.G;
    if (m.fase !== 'jogo' || !G || G.phase !== 'handEnd') return;
    if (this.indo && Date.now() - this.indo < 8000) return;   // 21/12: procurando outra dupla
    const revOk = m.prontosSeq === m.seq ? (m.prontos || []).slice() : [];   // 02/12: quem tocou em Revanche (antes de apagar)
    delete m.proximaPedida; delete m.prontos; delete m.prontosSeq;
    this.ctx.waitUntil(this.tirarBloqueados().catch(() => {}));   // 11/11: quem foi bloqueado com a partida rolando sai agora
    const r = G.result;
    // 3.38.2: sem esperar nada aqui (dois 'proxima' ao mesmo tempo não podem passar juntos); só apaga se não sobrou ninguém
    if (m.quinta && r && r.gameWinner != null) return this.quintaFim(r.gameWinner, null);   // 08/12: fim da disputa da Quinta
    if (r && r.matchWinner != null && this.tirarApelidosRuins() === 'vazia') { await this.apagar(); return; }
    if (r && r.matchWinner != null && !m.quinta && this.tirarSemRevanche(revOk) === 'vazia' && (m.publica || !(m.fila || []).some(c => this.conectadoId(c.id)))) { await this.apagar(); return; }   // 02/12: Revanche
    if (r && r.matchWinner != null && !m.temaDono) { m.tema = sortearTema(m.tema, this.temasDoDono()); m.temaSorteado = true; }   // 28/10: partida nova, mesa sorteada
    // planos (28/10): na mesa rápida, quem fechou a partida de hoje sai (03/11: era 5); a cadeira fica com a turma do bairro
    if (r && r.matchWinner != null && m.publica && this.tirarSemPartida(false)) {
      if (!m.cad.some(c => c && !c.bot)) { await this.apagar(); return; }
      this.sentarRobos(); m.cad.forEach((c, p) => { G.names[p] = c.nome; });
    }
    if (r && r.matchWinner != null && await this.irParaOutraDupla()) return;   // 21/12: Quinta: outra dupla de gente está jogando com a turma
    if (this.m !== m || G.phase !== 'handEnd') return;
    if (r && r.matchWinner != null && !m.publica && !m.quinta) {
      const w = r.matchWinner;
      m.fica = m.fica && m.fica.team === w ? { team: w, n: m.fica.n + 1 } : { team: w, n: 1 };
      // planos (28/10): quem já jogou a partida de hoje sai (da mesa e da fila); a cadeira fica com a turma do bairro
      if (this.tirarSemPartida(true)) {
        if (!m.cad.some(c => c && !c.bot) && !(m.fila || []).length) { await this.apagar(); return; }   // não sobrou ninguém para jogar
        this.sentarRobos(); m.cad.forEach((c, p) => { G.names[p] = c.nome; });
      }
      if ((m.fila || []).length && this.ganhaChama(w)) { this.puxarDaFila(); this.sentarChegando(true); this.contarPartidas(); this.novaMaoRobo(true); return this.depoisDaAcao(null, this.tempoDistribuir()); }
    }
    this.sentarChegando(r && r.matchWinner != null);   // 25/11: quem chegou no meio da mão senta agora, com pedras novas
    nextHand(G); this.robosCarrocas();   // 09/12
    if (r && r.matchWinner != null && m.publica && !this.mesaDesafio()) this.formatoIntervalo(G);   // 01/12: partida nova na mesa rápida: até 100 no Intervalo da Facul
    if (r && r.matchWinner != null && !m.publica && !m.quinta) { this.puxarDaFila(); this.contarPartidas(); }
    this.novaMaoRobo(r && r.matchWinner != null);
    await this.depoisDaAcao(null, this.tempoDistribuir());
    if (r && r.matchWinner != null) await this.registrarAtiva();
  }

  // 28/10 (pedido do dono): a cadeira de quem saiu no meio do jogo (ou ficou sem conexão) — antes ficava com o nome da
  // pessoa e o robô jogava escondido. Agora entra o primeiro da fila (mesa com os amigos) ou um robô da turma do bairro com
  // o nome dele, e todos na mesa recebem o aviso. O robô guarda o lugar: se a pessoa voltar, retoma a cadeira.
  nomeDeRobo() {
    const usados = this.m.cad.filter(Boolean).concat(this.m.fila || []).map(x => x.nome.toLowerCase());
    const livres = BOT_NAMES.filter(n => !usados.includes(n.toLowerCase()));
    return livres[Math.floor(Math.random() * livres.length)] || 'Juca';
  }
  // 24/11: o tempo da distribuição no celular; na mão com 5 carroças, mais o aviso e o embaralhar de novo
  tempoDistribuir() { const G = this.m && this.m.G; return this.T.distribuir + (G && (G.events || []).some(e => e.type === 'redeal') ? this.T.reembaralhar : 0); }
  avisarTroca(t) {
    const m = this.m;
    m.trocaN = (m.trocaN || 0) + 1;
    m.troca = Object.assign({ seq: m.seq, ficam: [], n: m.trocaN }, t);
  }
  substituir(p, motivo) {
    const m = this.m, c = m.cad[p];
    if (!c || c.bot || !c.id) return false;
    const i = !m.publica ? (m.fila || []).findIndex(x => this.conectadoId(x.id)) : -1;
    if (i >= 0) {
      const novo = m.fila.splice(i, 1)[0];
      m.cad[p] = null; novo.nome = this.nomeUnico(novo.nome, p);
      m.cad[p] = novo; if (m.G) m.G.names[p] = novo.nome;
      this.avisarTroca({ entraram: [novo.nome], sairam: [c.nome], motivo });
      return true;
    }
    const robo = this.nomeDeRobo();
    (m.comoSaiu || (m.comoSaiu = {}))[c.id] = motivo;   // 01/01: só para o total do dia (contarSaidas); apaga no começo da próxima partida
    m.cad[p] = { id: null, nome: robo, av: null, nv: nivelRobo(), bot: true, saiu: false, lugarDe: c.id };
    if (m.G) m.G.names[p] = robo;
    this.avisarTroca({ entraram: [robo], sairam: [c.nome], robo: true, motivo });
    return true;
  }
  // 24/11 (sugestão de jogadores, aprovada pelo dono): quem está conectado e deixa o tempo acabar TEMPO_SEGUIDOS vezes
  // seguidas sai da cadeira: um robô da turma joga no lugar (a mesa não fica esperando 20 s a cada vez dele). O app avisa e
  // oferece voltar; ao voltar, a pessoa retoma a cadeira. Só quando tem mais alguém de verdade conectado na mesa. App antigo
  // (sem o aviso 'tempo'): a conexão fecha, ele entra de novo sozinho e retoma a cadeira (como antes)
  tempoSeguido(p) {
    const m = this.m, c = m.cad[p];
    if (!c || c.bot || !c.id || !this.conectado(p)) return;
    const s = m.seguidos || (m.seguidos = [0, 0, 0, 0]);
    s[p] = (s[p] || 0) + 1;
    if (s[p] < TEMPO_SEGUIDOS) return;
    if (!m.cad.some((x, k) => k !== p && x && !x.bot && x.id && this.conectado(k))) return;
    const id = c.id;
    if (!this.substituir(p, 'tempo')) return;
    s[p] = 0; this.contarTempo('troca');   // 03/12
    (m.tTroca || (m.tTroca = [0, 0, 0, 0]))[p]++;   // 24/12
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (a.id === id) { this.enviar(ws, { t: 'tempo', n: TEMPO_SEGUIDOS }); try { ws.close(4005, 'tempo'); } catch (e) {} }
    }
  }
  // quem voltou para a mesa onde um robô guardava o lugar dele: retoma a cadeira (devolve a cadeira, ou -1)
  voltarAoLugar(quem) {
    const m = this.m;
    if (m.fase !== 'jogo' || !m.G) return -1;
    const p = m.cad.findIndex(c => c && c.bot && c.lugarDe && c.lugarDe === quem.id);
    if (p < 0) return -1;
    const robo = m.cad[p].nome;
    quem.nome = this.nomeUnico(quem.nome, p);
    m.cad[p] = quem; m.G.names[p] = quem.nome;
    if (m.seguidos) m.seguidos[p] = 0;   // 24/11
    this.avisarTroca({ entraram: [quem.nome], sairam: [robo], volta: true });
    return p;
  }
  // sem conexão no meio do jogo por mais de 1 min e meio: o robô da turma entra no lugar. Só se tiver mais alguém
  // conectado na mesa (mesa só com quem caiu fica como está e acaba sozinha, como antes)
  verificarAusentes() {
    const m = this.m; if (!m || m.fase !== 'jogo' || !m.G || m.G.phase !== 'play' || m.quinta) return false;   // 08/12: na Quinta, sem robô (W.O.)
    const agora = Date.now(); let trocou = false;
    for (let p = 0; p < 4; p++) {
      const c = m.cad[p]; if (!c || c.bot || !c.id) continue;
      if (this.conectado(p)) { if (c.foraDesde) delete c.foraDesde; continue; }
      if (!c.foraDesde) { c.foraDesde = agora; continue; }
      if (agora - c.foraDesde < this.T.largou - 50) continue;
      if (!m.cad.some((x, k) => k !== p && x && !x.bot && x.id && this.conectado(k))) continue;
      const id = c.id;
      if (this.substituir(p, 'conexao')) {
        trocou = true;
        // se o celular dela ainda estiver pendurado na mesa, fecha: ao voltar, o app entra de novo e retoma a cadeira
        for (const ws of this.ctx.getWebSockets()) { const a = ws.deserializeAttachment() || {}; if (a.id === id) { try { ws.close(4002, 'voltar'); } catch (e) {} } }
      }
    }
    return trocou;
  }

  async sair(ws, p) {
    const m = this.m;
    if (m.quinta) {   // 08/12: Quinta das Duplas
      const att = ws.deserializeAttachment() || {}; att.id = null; ws.serializeAttachment(att); try { ws.close(1000, 'saiu'); } catch (e) {}
      if (m.fase === 'jogo') {
        const r = m.G && m.G.result;
        if (r && r.gameWinner != null) { m.ultimo = Date.now(); await this.salvar(); this.espalhar(); return; }   // a disputa já acabou: só sai da tela
        return this.quintaFim(1 - p % 2, p);   // W.O.
      }
      m.cad[p] = null; m.quinta.comecaEm = null; m.quinta.ate = Date.now();   // resolve na hora (quintaChegada)
      m.ultimo = Date.now(); this.agendar(); await this.salvar(); this.espalhar();
      return;
    }
    if (m.fase === 'espera') {
      m.cad[p] = null;
      // mesa com os amigos: o primeiro da fila senta na cadeira que ficou vazia
      const i = !m.publica ? (m.fila || []).findIndex(c => this.conectadoId(c.id)) : -1;
      if (i >= 0) { const novo = m.fila.splice(i, 1)[0]; novo.nome = this.nomeUnico(novo.nome, p); m.cad[p] = novo; }
    } else {
      // no meio do jogo: se tem gente na fila, o primeiro entra no lugar; senão, um robô da turma do bairro (28/10: com o
      // nome dele, não mais o de quem saiu) assume a cadeira até a pessoa voltar
      this.substituir(p, 'saiu');
    }
    const att = ws.deserializeAttachment() || {}; att.id = null; ws.serializeAttachment(att);
    try { ws.close(1000, 'saiu'); } catch (e) {}
    if (m.fase === 'jogo' && !m.cad.some(c => c && !c.bot) && m.chegando) this.sentarChegando(false, true);   // 25/11: senão a mesa acabaria com alguém esperando
    const humanos = m.cad.filter(c => c && !c.bot);
    if (!humanos.length) { await this.apagar(); return; }
    if (!humanos.some(c => c.id === m.dono)) m.dono = humanos[0].id;
    m.ultimo = Date.now();
    if (m.fase === 'jogo') this.agendar();
    await this.salvar(); this.espalhar();
  }

  // 3.38.2 (pedido do dono, sem bloquear): apelido que o filtro passou a barrar depois que a pessoa entrou na mesa
  // ("Sokomo Kazada"): no fim da partida ela sai (um robô da turma assume a cadeira) e o app a leva para o início para
  // escolher outro apelido; depois pode voltar a jogar. App antigo (sem o aviso 'apelido') recebe 'nao-existe' e vai
  // para o início do mesmo jeito; ao atualizar, o app pede o apelido novo.
  tirarApelidosRuins() {
    const m = this.m; let tirou = false;
    for (let p = 0; p < 4; p++) {
      const c = m.cad[p];
      if (!c || c.bot || !c.id || !(c.apelidoRuim || nomeOfensivo(c.nome))) continue;
      for (const ws of this.ctx.getWebSockets()) {
        const a = ws.deserializeAttachment() || {};
        if (a.id !== c.id) continue;
        this.enviar(ws, { t: 'erro', cod: a.apelido ? 'apelido' : 'nao-existe' });
        a.id = null; ws.serializeAttachment(a); try { ws.close(4000, 'apelido'); } catch (e) {}
      }
      const usados = m.cad.filter(Boolean).map(x => x.nome.toLowerCase());
      const livres = BOT_NAMES.filter(n => !usados.includes(n.toLowerCase()));
      const robo = livres[Math.floor(Math.random() * livres.length)] || 'Juca';
      m.cad[p] = { id: null, nome: robo, av: null, nv: nivelRobo(), bot: true, saiu: false };
      if (m.G) m.G.names[p] = robo;
      tirou = true;
    }
    if (!tirou) return 'nada';
    const humanos = m.cad.filter(x => x && !x.bot);
    if (!humanos.length) return 'vazia';
    if (!humanos.some(x => x.id === m.dono)) m.dono = humanos[0].id;
    return 'tirou';   // quem chamou continua e grava a mesa
  }

  // 3.25: o administrador bloqueou alguém: sai da mesa na hora e um robô da turma assume a cadeira (com nome de robô)
  // 3.41: com motivo 'apelido' (pediu outro apelido), o aviso é para trocar o apelido, não de bloqueio
  // 11/11 (pedido do dono): quem foi bloqueado com a partida rolando (pelo painel, por outro caminho ou pela regra do apelido)
  // sai na virada da mão: um robô da turma assume a cadeira, como no Bloquear do administrador
  async tirarBloqueados() {
    const m = this.viva(); if (!m) return;
    for (const c of m.cad.filter(x => x && !x.bot && x.id)) {
      if (await bloqueado(this.env, c.id) && this.viva()) { try { await this.expulsar({ id: c.id }); } catch (e) {} }
    }
  }
  async expulsar(b) {
    const m = this.viva(); if (!m) return { id: null };
    const p = Number.isInteger(b.cadeira) ? b.cadeira : m.cad.findIndex(c => c && c.id && c.id === b.id);
    const c = p >= 0 && p < 4 ? m.cad[p] : null;
    if (!c || !c.id || (c.bot && !c.saiu)) return { id: null };
    const id = c.id, nome = c.nome;
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (a.id !== id) continue;
      const cod = b.motivo === 'apelido' ? (a.apelido ? 'apelido' : 'nao-existe') : 'bloqueado';
      this.enviar(ws, { t: 'erro', cod }); a.id = null; ws.serializeAttachment(a); try { ws.close(cod === 'bloqueado' ? 4003 : 4000, cod); } catch (e) {}
    }
    if (m.fase === 'espera') m.cad[p] = null;
    else if (!c.bot && this.substituir(p, 'saiu')) {
      // 28/10: robô da turma com nome próprio e etiqueta "robô", e todos na mesa recebem o aviso
    } else {
      const usados = m.cad.filter(Boolean).map(x => x.nome.toLowerCase());
      const livres = BOT_NAMES.filter(n => !usados.includes(n.toLowerCase()));
      const robo = livres[Math.floor(Math.random() * livres.length)] || 'Juca';
      m.cad[p] = { id: null, nome: robo, av: null, nv: nivelRobo(), bot: true, saiu: false };
      if (m.G) m.G.names[p] = robo;
    }
    m.fila = (m.fila || []).filter(x => x.id !== id);
    const humanos = m.cad.filter(x => x && !x.bot);
    if (!humanos.length) { await this.apagar(); return { id, nome }; }
    if (!humanos.some(x => x.id === m.dono)) m.dono = humanos[0].id;
    m.ultimo = Date.now();
    if (m.fase === 'jogo') this.agendar();
    await this.salvar(); this.espalhar();
    return { id, nome };
  }

  // Reação rápida: frase pronta (o celular sabe o texto pelo número). Sem gravar nada; com limite por pessoa.
  reagir(p, k) {
    if (this.m.fase !== 'jogo' || !Number.isInteger(k) || k < 0 || k > REACAO.maior) return;
    const agora = Date.now();
    const h = (this.reacoes[p] || []).filter(t => agora - t < 60000);
    if ((h.length && agora - h[h.length - 1] < REACAO.intervalo) || h.length >= REACAO.porMinuto) return;
    h.push(agora); this.reacoes[p] = h;
    this.contarReacao(k);   // 02/12: só a conta da frase
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (a.id || a.assiste) this.enviar(ws, { t: 'reacao', p, k });
    }
    if (!this.m.publica) this.guardarPapo(this.m.cad[p], p, { k }, true);   // 3.42: a frase do "Reagir" também fica no papo
  }

  // 02/12 (dono: "avalie as frases de reação mais usadas e menos usadas"): quantas vezes cada frase pronta foi mandada por pessoas
  // (os robôs não passam por aqui). Fica na mesa e vai para o banco no fim da partida, a cada 20 frases ou quando a mesa fecha.
  // Sem quem mandou e sem a mesa
  contarReacao(k) { const m = this.m; if (!m || !Number.isInteger(k) || k < 0 || k > REACAO.maior) return; m.rx = m.rx || {}; m.rx[k] = (m.rx[k] || 0) + 1; }
  async gravarReacoes() {
    const m = this.m, rx = m && m.rx; if (!rx) return; delete m.rx;
    const ks = Object.keys(rx).map(Number).filter(k => Number.isInteger(k) && k >= 0 && k <= REACAO.maior && rx[k] > 0);
    if (!ks.length) return;
    const agora = Date.now(), dia = diaBR(agora);
    try {
      const st = this.env.DB.prepare('INSERT INTO reacao_uso (dia, k, n) VALUES (?, ?, ?) ON CONFLICT (dia, k) DO UPDATE SET n = n + excluded.n');
      await this.env.DB.batch(ks.map(k => st.bind(dia, k, Math.min(rx[k], 500))));
      if (Math.random() < .02) await this.env.DB.prepare('DELETE FROM reacao_uso WHERE dia < ?').bind(diaBR(agora - 90 * 86400000)).run();
    } catch (e) {}
  }

  // ---------- Papo da mesa (3.42) ----------
  // Só na mesa com os amigos. Frase pronta: sempre. Texto livre: só sem menor de 18 na mesa (sentado ou na fila).
  // Quem assiste só lê. As últimas 30 ficam na mesa enquanto ela existe; nunca vai o código do aparelho de ninguém.
  menorNaMesa() {
    const m = this.m;
    return m.cad.some(c => c && !c.bot && !c.saiu && c.menor) || (m.fila || []).some(c => c && c.menor);
  }
  papoAberto() { return !!this.m && !this.m.publica && !this.m.paraDupla && !this.menorNaMesa(); }   // 30/12: na sala da dupla não tem texto livre
  podeEscrever(id) {
    if (!id) return false;
    const c = this.m.cad.concat(this.m.fila || []).find(x => x && x.id === id);
    return !!c && !c.menor;   // 28/10 (regras do dono): sem plano também escreve, na partida do dia com os amigos
  }
  idsMenores() {
    const m = this.m, s = new Set();
    for (const c of m.cad.concat(m.fila || [])) if (c && !c.bot && c.menor && c.id) s.add(c.id);
    return s;
  }
  paraQuem(it, a, menores) {
    const o = { t: 'papo', n: it.n, nome: it.nome, p: it.p, em: it.em, k: it.k, txt: it.txt, eu: !!a.id && a.id === it.id };
    if (it.au) o.au = { ms: it.au.ms, foi: !!it.au.foi };   // 10/11: áudio (o som vem quando a pessoa toca para ouvir)
    return o;
  }
  // 10/11: pode mandar áudio: sentado ou na fila, sem menor na mesa, maior de 18 e sócio
  podeVoz(id) {
    if (!this.env.AI || !this.papoAberto() || !this.podeEscrever(id)) return false;
    const c = this.m.cad.concat(this.m.fila || []).find(x => x && x.id === id);
    return !!c && !!c.apoiador;
  }
  podeLer(it, a, menores) {
    if (!(a.id || a.assiste)) return false;
    if (a.so) return false;   // 10/11: quem assiste pelo Desafio ao vivo (sem o número da mesa) não lê o papo da turma
    if (it.au && !a.id) return false;   // 10/11: quem assiste não recebe áudio
    if (it.txt == null) return true;
    return !(a.assiste ? a.menor : menores.has(a.id));
  }
  mandarPapo(ws, att) {
    if (!this.m || this.m.publica) return;
    const menores = this.idsMenores();
    const itens = this.papo.filter(it => this.podeLer(it, att, menores)).map(it => { const o = this.paraQuem(it, att); delete o.t; return o; });
    this.enviar(ws, { t: 'papoLista', itens });
  }
  async guardarPapo(quem, p, o, jaMostrou) {
    const agora = Date.now(), ult = this.papo[this.papo.length - 1];
    const it = Object.assign({ n: ult ? ult.n + 1 : 1, id: quem.id, nome: quem.nome, p, em: agora }, o);
    this.papo.push(it);
    if (this.papo.length > PAPO.guarda) {
      const saiu = this.papo.splice(0, this.papo.length - PAPO.guarda);
      for (const x of saiu) if (x.au) { this.vozes.delete(x.n); try { await this.ctx.storage.delete('au:' + x.n); } catch (e) {} }   // 10/11
    }
    const menores = this.idsMenores();
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (!this.podeLer(it, a, menores)) continue;
      const msg = this.paraQuem(it, a);
      if (jaMostrou) msg.b = 1;   // o balão já saiu pela reação
      this.enviar(ws, msg);
    }
    try { await this.ctx.storage.put('papo', this.papo); } catch (e) {}
    return it;
  }
  // 10/11: mensagem de voz (até 10 s). O áudio vira texto e passa pelo filtro do papo antes de sair (voz.js).
  async falarVoz(ws, att, p, msg) {
    const m = this.m;
    if (!m || m.publica || !att.id) return;
    if (m.fase !== 'espera' && m.fase !== 'jogo') return;
    const quem = p >= 0 ? m.cad[p] : (m.fila || []).find(c => c.id === att.id);
    if (!quem || quem.bot) return;
    const nao = motivo => this.enviar(ws, { t: 'papoNao', motivo, voz: true });
    if (!this.env.AI) return nao('voz-off');
    if (!this.papoAberto() || quem.menor) return nao('fechado');
    if (!quem.apoiador) { const a = await this.apoiador(att.id); if (!a.apoiador) return nao('voz-socio'); }
    const agora = Date.now(), h = (this.vozRitmo[att.id] || []).filter(t => agora - t < 60000);
    if ((h.length && agora - h[h.length - 1] < VOZ.intervalo) || h.length >= VOZ.porMinuto) return nao('voz-rapido');
    const dados = typeof msg.dados === 'string' ? msg.dados : '', tipo = String(msg.tipo || '').slice(0, 60), ms = Math.round(Number(msg.ms) || 0);
    if (!VOZ.tipos.test(tipo) || dados.length < 200 || !/^[A-Za-z0-9+/]+={0,2}$/.test(dados)) return nao('voz-falhou');
    if (dados.length > VOZ.maxB64 || ms > VOZ.maxMs) return nao('voz-grande');
    if (ms < VOZ.minMs) return nao('voz-curto');
    h.push(agora); this.vozRitmo[att.id] = h;   // a tentativa barrada também conta
    const r = await transcrever(this.env, dados);
    if (r.erro) return nao(r.erro);
    // enquanto o áudio virava texto, a mesa pode ter mudado (fechou, entrou menor, a pessoa saiu)
    if (this.m !== m || !this.papoAberto() || (m.fase !== 'espera' && m.fase !== 'jogo')) return nao('fechado');
    const p2 = m.cad.findIndex(c => c && c.id === att.id), quem2 = p2 >= 0 ? m.cad[p2] : (m.fila || []).find(c => c.id === att.id);
    if (!quem2) return;
    const ult = this.papo[this.papo.length - 1], n = ult ? ult.n + 1 : 1;
    this.vozes.set(n, { dados, tipo });
    try { await this.ctx.storage.put('au:' + n, { dados, tipo }); } catch (e) {}
    const it = await this.guardarPapo(quem2, p2, { txt: r.txt, au: { ms: Math.min(ms, VOZ.maxMs), tipo } }, false);
    if (it && it.n !== n) {   // (não deve acontecer) outra mensagem passou na frente: o áudio muda de número junto
      this.vozes.set(it.n, { dados, tipo }); this.vozes.delete(n);
      try { await this.ctx.storage.put('au:' + it.n, { dados, tipo }); await this.ctx.storage.delete('au:' + n); } catch (e) {}
    }
    // só os 10 áudios mais novos ficam guardados; os de antes continuam na conversa, com o texto
    const comVoz = this.papo.filter(x => x.au && !x.au.foi), velhos = comVoz.slice(0, Math.max(0, comVoz.length - VOZ.guarda));
    for (const x of velhos) { x.au.foi = true; this.vozes.delete(x.n); try { await this.ctx.storage.delete('au:' + x.n); } catch (e) {} }
    if (velhos.length) { try { await this.ctx.storage.put('papo', this.papo); } catch (e) {} }
  }
  // 10/11: tocar um áudio do papo (quem pode ler a conversa e está na mesa)
  async ouvirVoz(ws, att, n) {
    if (!this.m || this.m.publica || !Number.isInteger(n) || !att.id) return;
    const agora = Date.now(), h = (this.ouvirRitmo[att.id] || []).filter(t => agora - t < 60000);
    if (h.length >= VOZ.ouvirPorMinuto) return this.enviar(ws, { t: 'papoVoz', n, sumiu: true, rapido: true });
    h.push(agora); this.ouvirRitmo[att.id] = h;
    const it = this.papo.find(x => x.n === n);
    if (!it || !it.au || it.au.foi || !this.podeLer(it, att, this.idsMenores())) return this.enviar(ws, { t: 'papoVoz', n, sumiu: true });
    let v = this.vozes.get(n);
    if (!v) { try { v = await this.ctx.storage.get('au:' + n); if (v) this.vozes.set(n, v); } catch (e) {} }
    if (!v) return this.enviar(ws, { t: 'papoVoz', n, sumiu: true });
    this.enviar(ws, { t: 'papoVoz', n, dados: v.dados, tipo: v.tipo });
  }
  async falar(ws, att, p, msg) {
    const m = this.m;
    if (m.publica || !att.id) return;   // mesa rápida: só as frases do "Reagir"; quem assiste só lê
    if (m.fase !== 'espera' && m.fase !== 'jogo') return;
    const quem = p >= 0 ? m.cad[p] : (m.fila || []).find(c => c.id === att.id);
    if (!quem || quem.bot) return;
    const nao = motivo => this.enviar(ws, { t: 'papoNao', motivo });
    const agora = Date.now();
    const h = (this.papoRitmo[att.id] || []).filter(t => agora - t < 60000);
    if ((h.length && agora - h[h.length - 1] < PAPO.intervalo) || h.length >= PAPO.porMinuto) return nao('rapido');
    if (Number.isInteger(msg.k)) {
      if (msg.k < 0 || msg.k > REACAO.maior) return;
      h.push(agora); this.papoRitmo[att.id] = h;
      this.contarReacao(msg.k);   // 02/12: só a conta da frase
      // no jogo, a frase sai também como reação (o balão em cima da cadeira, inclusive no app antigo)
      const reacao = m.fase === 'jogo' && p >= 0;
      if (reacao) for (const w of this.ctx.getWebSockets()) { const a = w.deserializeAttachment() || {}; if (a.id || a.assiste) this.enviar(w, { t: 'reacao', p, k: msg.k }); }
      return this.guardarPapo(quem, p, { k: msg.k }, reacao);
    }
    if (!this.papoAberto() || quem.menor) return nao('fechado');
    // planos (28/10): quem não é sócio só está nesta mesa (sentado ou na fila) com a partida do dia: escreve também
    const txt = limparPapo(msg.txt);
    if (!txt) return;
    if (tamanho(txt) > PAPO.max) return nao('grande');
    h.push(agora); this.papoRitmo[att.id] = h;   // a tentativa barrada também conta (ninguém fica testando o filtro)
    const ruim = papoRuim(txt);
    if (ruim) return nao(ruim);
    const igual = this.papo.slice().reverse().find(it => it.id === att.id && it.txt != null);
    if (igual && igual.txt.toLowerCase() === txt.toLowerCase() && agora - igual.em < PAPO.repetida) return nao('repetida');
    return this.guardarPapo(quem, p, { txt }, false);
  }
  // Denúncia: só a mensagem denunciada (e as 10 de antes) vai para o administrador; por até 30 dias
  async denunciarPapo(ws, att, n) {
    const m = this.m;
    if (m.publica || !att.id || !Number.isInteger(n)) return;
    const responde = (ok, motivo) => this.enviar(ws, { t: 'papoDenuncia', n, ok, motivo: motivo || null });
    const i = this.papo.findIndex(x => x.n === n);
    if (i < 0) return responde(false, 'sumiu');
    const it = this.papo[i];
    if (it.id === att.id || it.txt == null) return responde(false, 'nao');
    const agora = Date.now(), chave = att.id + '|' + it.em + '|' + it.id;
    if (this.denunciadas.has(chave)) return responde(true);
    const h = (this.denuncias[att.id] || []).filter(t => agora - t < 3600000);
    if (h.length >= PAPO.denunciasPorHora) return responde(false, 'muitas');
    const contexto = this.papo.slice(Math.max(0, i - PAPO.contexto), i + 1)
      .map(x => ({ nome: x.nome, txt: x.txt == null ? null : (x.au ? '🎤 ' : '') + x.txt, k: x.k == null ? null : x.k, em: x.em, autor: x.id === it.id }));
    try {
      await this.env.DB.prepare('DELETE FROM papo_denuncias WHERE em < ?').bind(agora - PAPO.dias * 86400000).run();
      await this.env.DB.prepare('INSERT OR IGNORE INTO papo_denuncias (em, mesa, msg_em, autor, autor_nome, denunciante, texto, contexto) VALUES (?, ?, ?, ?, ?, ?, ?, ?)')
        .bind(agora, m.codigo, it.em, it.id, it.nome, att.id, it.au ? '🎤 ' + it.txt : it.txt, JSON.stringify(contexto)).run();
      // 10/11: áudio denunciado: o som também vai para o administrador ouvir (30 dias)
      if (it.au) {
        let v = this.vozes.get(it.n); if (!v) { try { v = await this.ctx.storage.get('au:' + it.n); } catch (e) {} }
        if (v) await this.env.DB.prepare('INSERT OR IGNORE INTO papo_vozes (mesa, msg_em, em, tipo, dados) VALUES (?, ?, ?, ?, ?)').bind(m.codigo, it.em, agora, v.tipo, v.dados).run();
      }
    } catch (e) { return responde(false, 'falha'); }
    h.push(agora); this.denuncias[att.id] = h; this.denunciadas.add(chave);
    responde(true);
  }

  // ---------- Relógio: robôs, passe automático e quem caiu ----------
  agendar(extra) {
    const m = this.m, G = m.G;
    m.proximo = null; m.turnoEm = null;
    if (m.fase === 'espera' && m.publica && m.iniciaEm) {
      const robo = this.horaDoRobo();
      m.proximo = m.cad.some(c => !c) && robo < m.iniciaEm ? robo : m.iniciaEm;
    }
    if (m.fase === 'espera' && m.quinta) { const t = [m.quinta.comecaEm, m.quinta.ate, m.quinta.fecharEm].filter(Boolean); if (t.length) m.proximo = Math.min(...t); }   // 08/12: Quinta
    if (m.fase === 'jogo' && G && G.phase === 'handEnd' && !this.alguemOnline()) m.proximo = Date.now() + this.T.vazia;
    // 28/10: alguém pediu a próxima durante os 10 s de leitura: a mesa segue sozinha quando passarem
    else if (m.fase === 'jogo' && G && G.phase === 'handEnd') m.proximo = Math.max(Date.now() + 200, m.turnoDesde + this.limiteLeitura());   // 18/11: segue sozinha quando o tempo acabar
    if (m.fase === 'jogo' && G && G.phase === 'cinco' && G.cinco) { const c = m.cad[G.cinco.p]; m.proximo = m.turnoEm = (m.turnoDesde || Date.now()) + (c && c.bot ? 1800 : CINCO_MS); }   // 09/12
    if (m.fase === 'jogo' && G && G.phase === 'play') {
      const p = G.turn, c = m.cad[p], tem = legalMoves(G, p).length > 0, agora = Date.now();
      let espera;
      if (c.bot) espera = tem ? this.roboEspera(G, p) : this.T.passe;   // 03/12: o robô pensa como gente (pensaRobo)
      else if (!tem) espera = this.T.semPedra;
      else espera = Math.max(0, m.turnoDesde + this.limiteVez(p) + FOLGA_VEZ - agora);   // 3.41: 20 s; 18/11: 10 s para quem está sem conexão
      m.proximo = m.turnoEm = agora + espera + (extra || 0);
      // 28/10: quem ficou sem conexão: confere quando passar o tempo (o robô da turma entra no lugar). Só agenda se
      // ainda vai passar, ou se tem mais alguém conectado (senão não há troca e o alarme ficaria batendo à toa)
      const outro = k => m.cad.some((y, j) => j !== k && y && !y.bot && y.id && this.conectado(j));
      for (let k = 0; k < 4; k++) {
        const x = m.cad[k]; if (!x || x.bot || !x.id) continue;
        if (this.conectado(k)) { if (x.foraDesde) delete x.foraDesde; continue; }
        if (!x.foraDesde) x.foraDesde = agora;
        const t = x.foraDesde + this.largouMs();
        if (t > agora + 500 || outro(k)) m.proximo = Math.min(m.proximo, Math.max(agora + 1000, t));
      }
    }
    const quando = m.proximo ? Math.min(m.proximo, m.ultimo + VIDA) : m.ultimo + VIDA;
    this.ctx.storage.setAlarm(quando);
  }
  // 03/12: o tempo do robô é sorteado uma vez por vez (a mesa pode reagendar no meio da vez sem sortear de novo)
  roboEspera(G, p) {
    const m = this.m, k = m.turnoDesde + '|' + p;
    if (!m.pensa || m.pensa.k !== k) m.pensa = { k, ms: Math.round(pensaRobo(G, p) * this.T.jogada / TEMPO.jogada) };
    return m.pensa.ms;
  }
  // 03/12 (dono: reavaliar os 20 s): quantas vezes o tempo acabou e o robô jogou por alguém, por dia, sem quem nem a mesa.
  // esgotou: estava conectado; sem_conexao: caiu (10 s); troca: TEMPO_SEGUIDOS vezes seguidas e o robô assumiu a cadeira
  contarTempo(k) { const m = this.m; if (!m) return; m.tz = m.tz || {}; m.tz[k] = (m.tz[k] || 0) + 1; }
  async gravarTempos() {
    const m = this.m, tz = m && m.tz; if (!tz) return; delete m.tz;
    const ks = ['esgotou', 'sem_conexao', 'troca', 'saiu_botao', 'saiu_conexao', 'saiu_tempo', 'saiu_outro'].filter(k => tz[k] > 0); if (!ks.length) return;
    const agora = Date.now(), dia = diaBR(agora);
    try {
      const st = this.env.DB.prepare('INSERT INTO tempo_uso (dia, k, n) VALUES (?, ?, ?) ON CONFLICT (dia, k) DO UPDATE SET n = n + excluded.n');
      await this.env.DB.batch(ks.map(k => st.bind(dia, k, Math.min(tz[k], 500))));
      if (Math.random() < .02) await this.env.DB.prepare('DELETE FROM tempo_uso WHERE dia < ?').bind(diaBR(agora - 120 * 86400000)).run();
    } catch (e) {}
  }
  async alarm() {
    const m = this.m;
    if (!m) { if (await this.ctx.storage.get('qq')) return quintaAlarme(this); return; }   // 08/12: a fila da Quinta
    const agora = Date.now();
    if (m.ultimo + VIDA <= agora) { await this.apagar(); return; }
    if (m.quinta) {   // 08/12: Quinta das Duplas
      if (m.fase === 'espera') {
        this.quintaPronta(false);
        if (m.quinta.fecharEm && agora >= m.quinta.fecharEm - 50) { await this.quintaAvisarFila('/quinta/fechou', { codigo: m.codigo }); await this.apagar(); return; }
        if (m.quinta.comecaEm && agora >= m.quinta.comecaEm - 50) { m.quinta.comecaEm = null; m.quinta.ate = null; return this.comecar(); }
        if (m.quinta.ate && agora >= m.quinta.ate - 50) return this.quintaChegada();
        this.agendar(); await this.salvar(); return;
      }
      if (m.fase === 'jogo') { const p = this.quintaAusente(); if (p >= 0) return this.quintaFim(1 - p % 2, p); }
    }
    if (m.fase === 'jogo' && m.G && m.G.phase === 'handEnd') {
      if (this.alguemOnline() && (this.todosProntos() || agora >= m.turnoDesde + this.limiteLeitura() - 50)) return this.avancar();   // 18/11
      if (!this.alguemOnline() && m.proximo && agora >= m.proximo - 50) { await this.apagar(); return; }
      this.agendar(); await this.salvar(); return;
    }
    if (this.verificarAusentes()) {   // 28/10: um robô da turma entrou no lugar de quem ficou sem conexão
      const humanos = m.cad.filter(c => c && !c.bot);
      if (!humanos.some(c => c.id === m.dono) && humanos.length) m.dono = humanos[0].id;
      m.ultimo = agora; this.agendar(); await this.salvar(); this.espalhar();
      return;
    }
    if (m.fase === 'espera' && m.publica && m.iniciaEm && agora >= m.iniciaEm - 50) return this.comecarPublica();
    if (m.fase === 'espera' && m.publica && m.iniciaEm && m.cad.some(c => !c) && agora >= this.horaDoRobo() - 50) {
      this.sentarUmRobo(); m.ultimo = agora;
      if (Array.isArray(m.chegadas)) m.chegadas.shift();
      else m.proxRobo = agora + this.T.entreRobos * (0.75 + Math.random() * 0.5);
      this.agendar(); await this.salvar(); this.espalhar();
      return;
    }
    // 28/10: o alarme pode acordar antes da hora do lance (para conferir quem ficou sem conexão): o lance espera a hora dele
    if (!m.proximo || agora < (m.turnoEm != null ? m.turnoEm : m.proximo) - 50 || m.fase !== 'jogo') { this.agendar(); return; }
    // 09/12 (regra das carroças): o robô que tirou 5 carroças fica com elas (e os 50); a pessoa que não escolheu a tempo: mistura de novo
    if (m.G && m.G.phase === 'cinco' && m.G.cinco) {
      const q = m.G.cinco.p, c = m.cad[q];
      escolherCinco(m.G, q, !!(c && c.bot)); this.robosCarrocas();
      return this.depoisDaAcao(null, (m.G.events || []).some(e => e.type === 'redeal') ? this.tempoDistribuir() : 0);
    }
    const G = m.G, p = G.turn, c = m.cad[p], moves = legalMoves(G, p);
    G.gente = m.cad.map((x, i) => x && !x.bot ? i : -1).filter(i => i >= 0);   // 10/11: o robô não mata a pedra de parceiro que é gente
    if (c.bot) {
      this.marcarRobo(p);
      if (moves.length) applyMove(G, p, botChoose(G, p, undefined, await pesosRobo(this.env))); else applyPass(G, p);   // 13/11: pesos treinados
      if (G.pedido) pedirPonto(G, p, true);   // robô sempre pede o ponto dele
      await this.depoisDaAcao(null);
      return this.reacaoDosRobos();
    }
    if (!moves.length) { applyPass(G, p); await this.depoisDaAcao(null); return this.reacaoDosRobos(); }
    // 3.41: passou dos 20 s (em qualquer mesa online, não só no modo torneio), o robô joga pela pessoa (e pede o ponto)
    const limite = this.limiteVez(p);   // 18/11: 10 s se a pessoa está sem conexão
    if (agora - m.turnoDesde >= limite + FOLGA_VEZ - 50) {   // 16/12: a folga para a jogada do último segundo chegar
      // 03/11 (pedido do dono): quem está conectado e só passou do tempo perde a experiência daquela mão, mas a partida
      // continua valendo (ranking e bônus), até TEMPO_TOLERADO vezes na partida. Quem caiu ou saiu: como antes.
      this.contarTempo(this.conectado(p) ? 'esgotou' : 'sem_conexao');   // 03/12
      // 15/12 (dono: "o jogador não pode ser prejudicado"): a queda de internet conta como o tempo esgotado. Somando as
      // duas, até TEMPO_TOLERADO vezes na partida ela segue valendo; antes, uma queda só já fazia a partida não contar
      const t = m.tempos || (m.tempos = [0, 0, 0, 0]);
      t[p] = (t[p] || 0) + 1;
      if (this.conectado(p)) (m.tEsg || (m.tEsg = [0, 0, 0, 0]))[p]++;   // 24/12: estava na mesa (não caiu)
      const soMao = t[p] <= TEMPO_TOLERADO;
      this.marcarRobo(p, soMao);
      applyMove(G, p, this.jogadaDaVez(G, p));   // 11/12: a pedra que a pessoa levantou, se levantou
      if (G.pedido) pedirPonto(G, p, true);
      if (m.quinta) { if (this.quintaSeguidos(p)) return this.quintaFim(1 - p % 2, p); }   // 08/12: na Quinta, 3 vezes seguidas é W.O. (sem robô no lugar)
      else this.tempoSeguido(p);   // 24/11
      await this.depoisDaAcao(p);
      return this.reacaoDosRobos();
    }
    this.agendar(); await this.salvar();
    this.espalhar();   // atualiza quem está conectado
  }
  // Reações dos robôs (3.23): coerentes com o lance (galo, batida, ponto grande, passe) e com moderação. Só os robôs
  // da turma do bairro; o robô que joga no lugar de quem saiu não fala por ninguém. O celular mostra no balão do robô.
  reacaoDosRobos() {
    const m = this.m, G = m && m.G;
    if (!G || m.fase !== 'jogo') return;
    const robos = m.cad.map((c, p) => c && c.bot && !c.saiu ? p : -1).filter(p => p >= 0);
    if (!robos.length) return;
    this.memRobos = this.memRobos || { ult: {}, global: 0 };
    let r = null; try { r = reacaoRobo(G, G.events, robos, this.memRobos, Date.now()); } catch (e) {}
    if (!r) return;
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment() || {};
      if (a.id || a.assiste) this.enviar(ws, { t: 'reacao', p: r.p, k: r.k });
    }
  }
  async depoisDaAcao(porRobo, extra) {
    const m = this.m;
    await this.contarDesafio();
    await this.contarCarnaval();   // 30/12
    await this.contarVivo();
    await this.contarRanking();
    await this.contarPublicas();   // planos (28/10)
    if (!m.publica && m.G && m.G.phase === 'handEnd' && m.G.result && m.G.result.matchWinner != null) await this.conferirSocios();   // 10/11
    // 3.41: ritmo vai para o banco no fim da partida, ou ao fim da mão para quem já tem 15 jogadas medidas (menos escrita)
    if (m.G && m.G.phase === 'handEnd' && m.ritmo) { const fimPartida = !!(m.G.result && m.G.result.matchWinner != null); for (const id of Object.keys(m.ritmo)) { const x = m.ritmo[id]; if (fimPartida || x.n >= (Number(this.env.RITMO_LOTE) || 15)) { delete m.ritmo[id]; try { await anotarRitmo(this.env, id, x); } catch (e) {} } } }
    if (m.G && m.G.phase === 'handEnd' && m.rx && ((m.G.result && m.G.result.matchWinner != null) || Object.values(m.rx).reduce((a, b) => a + b, 0) >= 20)) await this.gravarReacoes();   // 02/12
    if (m.G && m.G.phase === 'handEnd' && m.tz && ((m.G.result && m.G.result.matchWinner != null) || Object.values(m.tz).reduce((a, b) => a + b, 0) >= 10)) await this.gravarTempos();   // 03/12
    if (await this.encerrarSeVazia()) return;
    m.seq++; m.porRobo = porRobo; m.porTempo = porRobo != null && this.conectado(porRobo); m.ultimo = Date.now(); m.turnoDesde = m.ultimo + (extra || 0);   // 3.41: os 20 s contam depois de distribuir as pedras
    this.agendar(extra);
    await this.salvar(); this.espalhar();
  }

  // "Hoje no Dominó Manauara" (3.24): a mesa soma galos e batidas de carroça e, ao fim de cada mão, manda para o
  // contador do dia (com a partida, se ela acabou). Cada lance é visto uma vez só (a lista de eventos é a do lance).
  async contarVivo() {
    const m = this.m, G = m.G; if (!G) return;
    const evs = G.events || [];
    if (evs.length && m.vivoVisto !== m.seq) {
      m.vivoVisto = m.seq;
      const v = m.vivo || (m.vivo = { g: 0, c: 0 });
      for (const e of evs) { if (e.type === 'galo') { v.g++; if (e.p >= 0 && e.p < 4) (m.sxG || (m.sxG = [0, 0, 0, 0]))[e.p]++; } if (e.type === 'batida' && e.carroca) { v.c++; if (e.p >= 0 && e.p < 4) (m.sxC || (m.sxC = [0, 0, 0, 0]))[e.p]++; } }   // 13/11: galos por cadeira (Placar da Sexta); 17/11: e as batidas de carroça (Sábado)
    }
    const r = G.result;
    if (G.phase !== 'handEnd' || !r || r.vivo) return;
    r.vivo = true;
    const v = m.vivo || { g: 0, c: 0 };
    m.vivo = { g: 0, c: 0 };
    try { await somarVivo(this.env, r.matchWinner != null ? 1 : 0, Math.min(v.g, 6), Math.min(v.c, 2)); } catch (e) {}
  }

  // 3.25: mesa sem ninguém. Quando todos saíram ou estão sem conexão, os robôs só terminam a mão. No fim da partida a
  // mesa é encerrada na hora; no fim de uma mão qualquer, espera 3 min por alguém voltar e encerra. Assim quem abrir o
  // app depois não cai de volta numa mesa de robôs.
  alguemOnline() { return (this.m.cad || []).some((c, p) => c && !c.bot && c.id && this.conectado(p)); }
  async encerrarSeVazia() {
    const m = this.m, G = m && m.G, r = G && G.result;
    if (!m || m.fase !== 'jogo' || !G || G.phase !== 'handEnd' || !r || this.alguemOnline()) return false;
    if (r.matchWinner != null) { await this.apagar(); return true; }
    return false;   // fim de mão: o relógio confere de novo daqui a 3 min (agendar)
  }

  // 3.25: experiência só para quem jogou de verdade. Guarda, por cadeira, se o robô jogou por ela nesta mão e nesta
  // partida; cada celular recebe só a marca da própria cadeira (o app não dá experiência da mão ou da partida marcada).
  marcarRobo(p, soMao) {
    const m = this.m;
    if (!m.robo) m.robo = { mao: [false, false, false, false], partida: [false, false, false, false] };
    m.robo.mao[p] = true; if (!soMao) m.robo.partida[p] = true;
  }
  // Ranking (3.29): quem estava em cada cadeira quando a partida começou (só conta quem jogou a partida inteira)
  inicioDePartida() {
    const m = this.m; delete m.tEsg; delete m.tTroca; delete m.comoSaiu; delete m.cotaFim; delete m.evFim; m.naPartida = m.cad.map(c => c && !c.bot && c.id ? c.id : null); m.sxG = [0, 0, 0, 0]; m.sxC = [0, 0, 0, 0];   // 13/11 (17/11: carroças)
    m.naPartidaInfo = m.cad.map(c => c && !c.bot && c.id ? { nome: c.nome, av: c.av || null, nv: c.nv || 1, menor: !!c.menor } : null);   // 10/11: para quem abandonar
  }
  // 24/12 (dono): "jogadores param de jogar somente para o robô jogar por eles?" Só mede, para o administrador ver quem repete: nada muda
  // no ranking nem na partida
  async anotarParados(vencedor) {
    const m = this.m, st = [], dia = diaBR(Date.now()); if (!m.naPartida || (!m.tEsg && !m.tTroca)) return;
    m.naPartida.forEach((id, p) => {
      const i = (m.naPartidaInfo || [])[p], jog = (m.tEsg || [])[p] || 0, troca = (m.tTroca || [])[p] || 0, c = m.cad[p];
      if (!id || !i || i.menor || (!jog && !troca)) return;
      const escapou = c && !c.bot && !c.saiu && c.id === id && p % 2 !== vencedor && !!(m.robo && m.robo.partida[p]) && jog > TEMPO_TOLERADO ? 1 : 0;
      st.push(this.env.DB.prepare('INSERT INTO parados (dia, aparelho, partidas, jogadas, trocas, escapou) VALUES (?, ?, 1, ?, ?, ?) ON CONFLICT (dia, aparelho) DO UPDATE SET partidas = partidas + 1, jogadas = jogadas + excluded.jogadas, trocas = trocas + excluded.trocas, escapou = escapou + excluded.escapou').bind(dia, id, jog, troca, escapou));
    });
    if (st.length) await this.env.DB.batch(st);
  }
  async contarRanking() {
    const m = this.m, G = m.G, r = G && G.result;
    if (!G || G.phase !== 'handEnd' || !r || r.matchWinner == null || r.ranking) return;
    r.ranking = true;
    try { await this.anotarParados(r.matchWinner); } catch (e) {}   // 24/12
    if ((G.alvo || 200) < 200 && !G.intervalo) return;   // 18/11: partida até 100 ou 150 não conta (ranking, placares da semana, abandono). 01/12: a partida do intervalo conta
    const quem = quemContaNoRanking(m, r.matchWinner);
    if (quem.length) { try { await somarRanking(this.env, quem); } catch (e) {} }
    if (quem.length) { try { await anotarEncontros(this.env, quem); } catch (e) {} }   // 23/12: a rede de jogadores
    if (quem.length && sextaValendo(this.env)) { try { await anotarSexta(this.env, m, quem); } catch (e) {} }   // 13/11: Placar da Sexta
    if (quem.length && segundaValendo(this.env)) { try { await anotarSegunda(this.env, m, quem); } catch (e) {} }   // 17/11: Placar da Segunda
    if (quem.length && intervaloValendo(this.env)) { try { await anotarIntervalo(this.env, m, quem); } catch (e) {} }   // 01/12: Placar do Intervalo
    if (quem.length && hhValendo(this.env)) { try { await anotarHH(this.env, m, quem); } catch (e) {} }   // 16/12: Placar do Happy Hour
    if (quem.length && sabadoValendo(this.env)) { try { await anotarSabado(this.env, m, quem); } catch (e) {} }   // 17/11: Sábado dos Torneios
    if (quem.length && quartaValendo(this.env)) { try { await anotarQuarta(this.env, m, quem); } catch (e) {} }   // 13/11: Duplas da Quarta (23/12: na mesa rápida, só dupla de amigos da lista)
    // 21/12 (auditoria): o fim da partida diz a cada um em que placar do evento ela entrou (menor de 18 não entra em placar)
    const ev = segundaValendo(this.env) ? 'Placar da Segunda' : intervaloValendo(this.env) ? 'Placar do Intervalo' : hhValendo(this.env) ? 'Placar do Happy Hour' : sextaValendo(this.env) ? 'Placar da Sexta'
      : sabadoValendo(this.env) ? torneioDeHoje(this.env) : null;   // na Quarta, o placar é das duplas de parceiros
    // 21/12: Quinta das Duplas: a vitória conta para a dupla de gente (partida que começou no evento, mesmo que acabe depois das 23h)
    if (m.publica && G.intervalo === 'quinta') { try { const d = await anotarDuplas(this.env, m, quem, r.matchWinner); if (d.some(Boolean)) m.evFim = d.map(x => x === 'conta' ? 'quinta' : x === 'turma' ? 'quinta-turma' : null); } catch (e) {} }
    else if (ev) m.evFim = m.cad.map(c => c && quem.some(q => q.id === c.id && !q.menor) ? ev : null);
    if (quem.length >= 2 && !m.publica) { try { await anotarDuelo(this.env, m.codigo, quem); } catch (e) {} }   // 25/11: o placar do Duelo entre sócios
    // 10/11: quem abandonou a partida perde como se tivesse perdido para pessoas; na mesa rápida, conta para a trava do dia
    const sairam = quemAbandonou(m);
    if (sairam.length) {
      try { await somarRanking(this.env, sairam); } catch (e) {}
      if (m.publica) for (const q of sairam) { try { await anotarAbandono(this.env, q.id); } catch (e) {} }
      // 01/01 (dono): das saídas no meio da partida, quantas foram pelo botão e quantas porque a conexão caiu (ou o aplicativo fechou). Só o total do dia
      if (m.publica) for (const q of sairam) { const c = (m.comoSaiu || {})[q.id]; this.contarTempo(c === 'saiu' ? 'saiu_botao' : c === 'conexao' ? 'saiu_conexao' : c === 'tempo' ? 'saiu_tempo' : 'saiu_outro'); }
    }
  }
  // 25/11: senta quem esperava a próxima mão (na cadeira prometida; se ela já tem gente, em outra do robô; senão, na fila
  // da mesa com os amigos). Quem não está mais conectado perde a vez.
  // 09/12 (auditoria; aprovado pelo dono): na mesa rápida, quem senta até o fim da 1ª mão joga a partida como se estivesse
  // desde o começo: ela conta no ranking, nas missões e no limite do dia. Quem senta depois da 1ª mão (só por outro caminho
  // que não a fila) não conta no ranking e, uma vez por dia, também não gasta a partida grátis (contarPublicas).
  entrouNoComeco(p, quem) {
    const m = this.m, G = m && m.G;
    if (!m || !m.publica || m.quinta || !G || !m.naPartida || !quem || !quem.id || (G.handNo || 1) > 1) return;
    m.naPartida[p] = quem.id;
    if (m.naPartidaInfo) m.naPartidaInfo[p] = { nome: quem.nome, av: quem.av || null, nv: quem.nv || 1, menor: !!quem.menor };
    if (m.robo) m.robo.partida[p] = false;
    if (m.tempos) m.tempos[p] = 0;
    if (m.tEsg) m.tEsg[p] = 0; if (m.tTroca) m.tTroca[p] = 0;   // 24/12
  }
  sentarChegando(nova, forca) {
    const m = this.m, ch = m && m.chegando; if (!ch || !m.G) return;
    delete m.chegando;
    const entraram = [], sairam = [], resto = {};
    const fecha = !nova && !forca && this.fechadaConfronto();   // 25/11: confronto do Desafio rolando: só na partida nova
    for (const k of Object.keys(ch)) {
      const quem = ch[k]; if (!quem || !this.conectadoId(quem.id)) continue;
      if (fecha) { resto[k] = quem; continue; }
      let p = Number(k);
      if (!(m.cad[p] && m.cad[p].bot)) p = m.cad.findIndex(c => c && c.bot && !c.lugarDe);
      if (p < 0) { if (!m.publica && (m.fila || []).length < 8) { m.fila = m.fila || []; m.fila.push(quem); } continue; }
      sairam.push(m.cad[p].nome);
      quem.nome = this.nomeUnico(quem.nome, p);
      m.cad[p] = quem; m.G.names[p] = quem.nome;
      if (m.seguidos) m.seguidos[p] = 0;
      if (!nova) this.entrouNoComeco(p, quem);   // 09/12: chegou na 1ª mão e senta no fim dela
      if (!m.publica && !nova) this.contarPartida(quem);   // planos: entrou no meio da partida, ela conta (na partida nova, conta com todos)
      if (!m.dono || !m.cad.some(c => c && c.id === m.dono && !c.bot)) m.dono = quem.id;
      entraram.push(quem.nome);
    }
    if (Object.keys(resto).length) m.chegando = resto;
    if (entraram.length) this.avisarTroca({ entraram, sairam });
  }
  // 25/11 (pedido do dono): quem espera a próxima mão tocou em "Entrar agora": senta já no lugar do robô, com as pedras
  // dele (como antes). No confronto do Desafio rolando, não (só na partida nova).
  async sentarJa(id) {
    const m = this.m, k = this.chegandoDe(id);
    if (k < 0 || !m.G || m.fase !== 'jogo' || this.fechadaConfronto()) return;
    const quem = m.chegando[k];
    let p = k;
    if (!(m.cad[p] && m.cad[p].bot)) p = m.cad.findIndex((c, i) => c && c.bot && !c.lugarDe && !this.reservada(i));
    if (p < 0) return;
    delete m.chegando[k]; if (!Object.keys(m.chegando).length) delete m.chegando;
    const sai = m.cad[p].nome;
    quem.nome = this.nomeUnico(quem.nome, p);
    m.cad[p] = quem; m.G.names[p] = quem.nome;
    if (m.seguidos) m.seguidos[p] = 0;
    if (!m.publica) this.contarPartida(quem);   // planos: entrou no meio da partida, ela conta
    this.entrouNoComeco(p, quem);   // 09/12
    if (!m.dono || !m.cad.some(c => c && c.id === m.dono && !c.bot)) m.dono = quem.id;
    this.avisarTroca({ entraram: [quem.nome], sairam: [sai] });
    m.ultimo = Date.now(); this.agendar(); await this.salvar(); this.espalhar();
  }
  novaMaoRobo(novaPartida) {
    const m = this.m;
    if (novaPartida) { this.inicioDePartida(); m.tempos = null; }   // 03/11: as vezes que passou do tempo contam por partida
    if (!m.robo) return;
    m.robo.mao = [false, false, false, false];
    if (novaPartida) m.robo.partida = [false, false, false, false];
  }

  // Desafio das Confrarias: fim de partida online, quem ganhou leva ponto para a Turma (se perdeu alguém de outra Turma)
  async contarDesafio() {
    const m = this.m, G = m.G, r = G && G.result;
    if (!r || r.matchWinner == null || r.desafio) return;
    r.desafio = true;
    if ((G.alvo || 200) < 200 && !G.intervalo) return;   // 18/11: partida curta não vale ponto no Desafio (01/12: a do intervalo vale)
    // 24/11 (o dono: "não daria vantagem em dobro?"): como no ranking, pontua só quem jogou a partida inteira, sem a turma
    // do bairro no lugar (quem sai e deixa o robô jogando não leva ponto para a Confraria). Do lado que perdeu, conta quem
    // estava na mesa no começo da partida: sair no meio não tira o ponto de quem ganhou.
    const inteiro = p => { const c = m.cad[p]; return !!(c && !c.bot && !c.saiu && c.id && m.naPartida && m.naPartida[p] === c.id && !(m.robo && m.robo.partida[p])); };
    const ganhou = [0, 1, 2, 3].filter(p => p % 2 === r.matchWinner && inteiro(p));
    const perdeuIds = [...new Set([0, 1, 2, 3].filter(p => p % 2 !== r.matchWinner)
      .map(p => (m.naPartida && m.naPartida[p]) || (m.cad[p] && !m.cad[p].bot && m.cad[p].id) || null).filter(Boolean))];
    if (!ganhou.length || !perdeuIds.length) return;
    let res = null;
    try { res = await pontuar(this.env, ganhou.map(p => m.cad[p].id), perdeuIds); } catch (e) {}
    if (res && res.turmas.length) m.desafio = { seq: m.seq + 1, turmas: res.turmas, pontos: res.pontos || 1, cadeiras: ganhou.filter(p => res.ids.includes(m.cad[p].id)) };   // 10/11: na reta final, 2 pontos
    // 11/11: ganhou de outra Turma, mas a Turma dele é só ele (precisa de pelo menos 2 pessoas para pontuar): o app avisa e chama a turma
    const sos = res && res.sozinhos && res.sozinhos.length ? ganhou.filter(p => res.sozinhos.includes(m.cad[p].id)) : [];
    if (sos.length) m.desafio = Object.assign(m.desafio && m.desafio.seq === m.seq + 1 ? m.desafio : { seq: m.seq + 1, turmas: [], pontos: 0, cadeiras: [] }, { sozinhos: sos });
  }

  // 30/12: Desafio Carnaval: vitória em qualquer mesa online (rápida ou com os amigos), de quem jogou a partida inteira, vale 1 ponto para a Turma
  async contarCarnaval() {
    const m = this.m, r = m.G && m.G.result;
    if (!r || r.matchWinner == null || r.carnaval) return;
    r.carnaval = true; m.carnaval = null;
    const ganhou = [0, 1, 2, 3].filter(p => { const c = m.cad[p]; return p % 2 === r.matchWinner && c && !c.bot && !c.saiu && !c.menor && c.id && m.naPartida && m.naPartida[p] === c.id && !(m.robo && m.robo.partida[p]); });
    if (!ganhou.length) return;
    let x = {}; try { x = await vitoriaCarnaval(this.env, ganhou.map(p => m.cad[p].id)); } catch (e) {}
    const de = {}; for (const p of ganhou) if (x[m.cad[p].id]) de[p] = x[m.cad[p].id];
    if (Object.keys(de).length) m.carnaval = { seq: m.seq + 1, de };
  }

  // ---------- Conexões e envio ----------
  // 18/11: limite da vez de uma pessoa: 20 s conectada; 10 s sem conexão (o robô joga por ela)
  // 15/12 (NPS: "30 s é exagero", "20 s por jogador"): na mesa com os amigos, quem criou (sócio) escolhe 15, 20 ou 25 s por jogada.
  // A mesa rápida, a Quinta e o desafio entre Turmas ficam com os 25 s
  vezDaMesa() { const m = this.m; return m && m.vezS && !m.publica && !m.quinta && !this.mesaDesafio() ? Math.round(m.vezS * 1000 * this.T.vez / TEMPO.vez) : this.T.vez; }
  limiteVez(p) { const vez = this.vezDaMesa(); return this.conectado(p) ? vez : Math.min(this.T.ausente, vez); }
  // 15/12 (NPS: "parceiro sai e eu tenho que jogar até o final"): o parceiro começou a partida e não a terminou na cadeira
  // (saiu, caiu e não voltou, ou a turma jogou por ele mais vezes do que o tolerado)
  parceiroSaiu(p) {
    const m = this.m, q = (p + 2) % 4, c = m && m.cad[q];
    if (!m || p < 0 || !m.naPartida || !m.naPartida[q]) return false;
    return !(c && !c.bot && !c.saiu && c.id && m.naPartida[q] === c.id && !(m.robo && m.robo.partida[q]));
  }
  conectado(p) {
    const c = this.m.cad[p];
    if (!c || c.bot || !c.id) return false;
    const agora = Date.now();
    return this.ctx.getWebSockets().some(ws => {
      if (ws.readyState != null && ws.readyState !== 1) return false;   // fechando ou fechado
      const a = ws.deserializeAttachment() || {};
      if (a.id !== c.id) return false;
      let visto = a.visto || 0;
      try { const t = this.ctx.getWebSocketAutoResponseTimestamp(ws); if (t) visto = Math.max(visto, +t); } catch (e) {}
      return agora - visto < SILENCIO;
    });
  }
  // id vazio = quem só assiste (3.28): sem bairro de ninguém. 10/11 (pedido do dono): a foto aprovada do sócio aparece
  // no lugar do avatar em todo lugar, inclusive para quem assiste e na fila
  vista(id, so) {
    const m = this.m, G = m.G;
    const minha = id ? m.cad.findIndex(c => c && c.id === id) : -1;
    const espera = minha < 0 ? this.chegandoDe(id) : -1;   // 25/11: esperando a próxima mão (assiste como quem está na fila)
    const naFila = id ? ((m.fila || []).findIndex(c => c.id === id) >= 0 ? (m.fila || []).findIndex(c => c.id === id) : espera >= 0 ? 0 : -1) : -1;
    let jogo = null;
    if (G) {
      // só a própria mão vai para cada celular; no fim da mão todas aparecem (o resultado mostra)
      jogo = Object.assign({}, G, {
        hands: G.hands.map((h, p) => p === minha || G.phase === 'handEnd' ? h : h.map(() => [-1, -1])),
        quatro: G.quatro ? G.quatro.map((q, p) => q && (p === minha || q.anunciou || G.phase === 'handEnd') ? q : null) : G.quatro   // 09/12
      });
    }
    // 10/11: quem assiste pelo Desafio ao vivo (so) não recebe o número da mesa; quem assiste pelo número recebe, como antes
    return { t: 'mesa', codigo: so ? null : m.codigo, fase: m.fase, seq: m.seq, minha, dono: !!id && m.dono === id, porRobo: m.porRobo,
      quinta: m.quinta ? { seq: m.quinta.seq || 0, souRei: !!(id && m.quinta.reisK && m.quinta.reisK.split('|').includes(id)), vagas: m.cad.filter(c => !c).length,
        faltaMs: m.quinta.ate ? Math.max(0, m.quinta.ate - Date.now()) : null, comeca: !!m.quinta.comecaEm } : null,   // 08/12: Quinta das Duplas
      leituraMs: G && G.phase === 'handEnd' ? Math.max(0, Math.round(m.turnoDesde + this.limiteLeitura() - Date.now())) : 0,   // 18/11: quanto falta para seguir sozinha
      prontos: G && G.phase === 'handEnd' ? this.prontosAgora().length : 0, precisam: G && G.phase === 'handEnd' ? this.precisamPronto().length : 0,   // 18/11
      euPronto: minha >= 0 && G && G.phase === 'handEnd' && m.prontosSeq === m.seq && (m.prontos || []).includes(minha),
      rev: this.revancheVista(),   // 02/12: no fim da partida, quem já tocou em Revanche e quem falta
      vezMs: G && G.phase === 'play' && m.cad[G.turn] && !m.cad[G.turn].bot ? this.limiteVez(G.turn) : null,   // 18/11: limite da vez de quem joga
      naFila, espera, esperaFim: espera >= 0 && this.fechadaConfronto(), fila: (m.fila || []).map(c => ({ nome: c.nome, av: c.av, foto: c.menor ? null : c.foto || null, on: this.conectadoId(c.id) })), fica: m.fica || null, troca: m.troca || null,
      tema: m.tema || null, temaSorteado: !!m.temaSorteado, daSocio: this.mesaDeSocio(), paraDupla: m.paraDupla || false, quarta: !m.publica && this.socioArg() === 'livre', meuUso: this.meuUso(id), vs: this.mesaDesafio() ? m.vs : null, torneio: !!m.torneio, alvo: m.alvo || 200, vence: m.vence || 2, vezS: m.vezS || 30, desafio: m.desafio || null, cv: minha >= 0 && m.carnaval && m.carnaval.de[minha] ? Object.assign({ seq: m.carnaval.seq }, m.carnaval.de[minha]) : undefined, turnoDesde: m.turnoDesde || null, porTempo: !!m.porTempo, publica: !!m.publica, papo: m.publica ? null : { aberto: this.papoAberto(), escreve: this.podeEscrever(id), voz: this.podeVoz(id), vozLigada: !!this.env.AI }, minGente: m.publica ? 1 : this.minAmigos(), iniciaEm: m.fase === 'espera' && m.iniciaEm ? m.iniciaEm : null,
      cad: m.cad.map((c, p) => c ? { nome: c.nome, av: c.av, bairro: c.bot || !id ? null : c.bairro || null, bot: !!c.bot, saiu: !!c.saiu, apoiador: !!c.apoiador && !c.saiu, f: !!c.f && !c.bot || undefined, rei: !!c.rei && !c.saiu && !c.bot, campeao: !!c.campeao && !c.saiu && !c.bot, campea: !!c.campea && !c.saiu && !c.bot, dourada: !!c.dourada && !c.saiu && !c.bot, sabado: !!c.sabado && !c.saiu && !c.bot, doador: c.saiu ? 0 : (c.doador || 0), k: !id || c.saiu || c.bot || c.menor ? undefined : kDe(c.id) || undefined, foto: c.saiu || c.bot || c.menor ? null : (c.foto || null), turma: c.bot ? null : (c.turma || null), nv: c.nv || 1, est: c.bot ? null : (c.est || null), on: c.bot ? true : this.conectado(p), sub: !!(c.bot && c.lugarDe) } : null),   // 28/10: sub = robô no lugar de quem saiu (etiqueta "robô")
      robo: minha >= 0 && m.robo ? { mao: !!m.robo.mao[minha], partida: !!m.robo.partida[minha] } : { mao: false, partida: false },
      cotaFim: minha >= 0 && m.cotaFim ? m.cotaFim[minha] || null : null,   // 21/12
      evFim: minha >= 0 && m.evFim && G && G.phase === 'handEnd' ? m.evFim[minha] || undefined : undefined,   // 21/12
      parceiroSaiu: minha >= 0 && this.parceiroSaiu(minha),   // 15/12: a derrota não conta pra quem ficou
      noMeio: minha >= 0 && m.fase === 'jogo' && !!m.naPartida && !!id && m.naPartida[minha] !== id,   // 08/12 (auditoria): entrou no meio, a partida não conta no ranking
      tempos: minha >= 0 && m.tempos ? m.tempos[minha] || 0 : 0, tolerado: TEMPO_TOLERADO, seguidos: minha >= 0 && m.seguidos ? m.seguidos[minha] || 0 : 0, seguidosMax: TEMPO_SEGUIDOS,   // 03/11
      jogo, agora: Date.now(), assistindo: this.quantosAssistem(),
      carrocas: (() => {   // 09/12: regra das carroças (mesa com os amigos)
        const k = m.carrocas;
        if (!k || !k.on) return G && G.regraCarrocas ? { on: true, valendo: true } : null;
        const hs = m.cad.filter(c => c && !c.bot && c.id), eu = minha >= 0 && m.cad[minha] ? m.cad[minha].id : null;
        return { on: true, valendo: !!(G && G.regraCarrocas), humanos: hs.length, aceitos: hs.filter(c => k.aceito[c.id] === true).length,
          recusou: hs.some(c => k.aceito[c.id] === false), meu: eu && eu in k.aceito ? k.aceito[eu] : null };
      })(),
      confronto: (() => { try { const cf = this.confrontoVivo(m); return cf ? { a: cf.a, b: cf.b } : null; } catch (e) { return null; } })() };   // 11/11: o nome das Turmas para quem assiste
  }
  enviar(ws, obj) { try { ws.send(JSON.stringify(obj)); } catch (e) {} }
  espalhar(menos) {
    if (!this.m) return;
    let deFora = null, deForaSo = null;   // a vista de quem assiste é a mesma para todos (a do Desafio ao vivo vem sem o número)
    for (const ws of this.ctx.getWebSockets()) {
      if (ws === menos) continue;
      const a = ws.deserializeAttachment() || {};
      if (a.id) this.enviar(ws, this.vista(a.id));
      else if (a.assiste && a.so) this.enviar(ws, deForaSo || (deForaSo = this.vista(null, true)));
      else if (a.assiste) this.enviar(ws, deFora || (deFora = this.vista(null)));
    }
  }
  async salvar() { if (this.m) { await this.ctx.storage.put('m', this.m); await this.contarAFila(); } }   // 28/10: e conta à fila, se mudou
  async apagar(calado) {   // 21/12: calado: a dupla foi para outra mesa (os dois já receberam o número dela)
    await this.gravarReacoes();   // 02/12: a conta das frases desta mesa
    await this.gravarTempos();   // 03/12: as vezes que o tempo acabou
    await this.contarAFila(true);   // 28/10: sai do quadro da fila
    for (const ws of this.ctx.getWebSockets()) { const a = calado ? ws.deserializeAttachment() || {} : null; if (!a || a.id || a.so) this.enviar(ws, { t: 'erro', cod: 'encerrada' }); try { ws.close(4001, 'encerrada'); } catch (e) {} }
    this.m = null;
    await this.ctx.storage.deleteAll();
    try { await this.ctx.storage.deleteAlarm(); } catch (e) {}
  }
}
