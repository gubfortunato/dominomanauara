// 25/11 (pedido do dono): uma dica do jogo por semana, toda sexta de manhã (a partir das 9h em Manaus), no sino do app,
// na notificação (para quem ligou os avisos: só maiores de 18) e numa janela ao abrir o jogo (o app pega no sino). As dicas
// seguem esta lista na ordem, uma por semana, a partir de 27/11/2026, e recomeçam do início no fim. As que falam do Sócio da Calçada levam "apoio=" no link: no sino, o
// app não mostra para menor de 18 (como os outros avisos do plano). O app abre o lugar certo pelo "abrir=" do link.
const DIA = 86400000, SEMANA = 7 * DIA;
const INICIO = Date.UTC(2026, 10, 27, 12, 0, 0);   // sexta, 27/11/2026 (meio-dia UTC, para contar as semanas sem erro de fuso)
const socio = ver => `/?abrir=socio&ver=${ver}&apoio=dica`;
export const DICAS = [
  { t: 'Chame a turma pro dominó', x: 'Em "Jogar com os amigos", crie a mesa e mande o convite pelo WhatsApp. Cada um joga no seu celular, de onde estiver.', u: '/?abrir=amigos' },
  // 02/12 (dono): Noites de Sábado (na semana da primeira) e a Revanche
  { t: 'Noites de Sábado', x: 'Todo sábado, das 22h às 4h, a calçada vira balada: quem não é sócio ganha 10 partidas na mesa rápida à parte, o sócio ganha moral em dobro e cada vitória entra no Placar da Noite.', u: '/?abrir=calcada' },
  // 01/12 (dono): as novas, intercaladas com as de antes; a de Natal só de 1º a 25/12
  { t: 'Natal no Largo', x: 'Até o dia 25, a mesa de Natal, com o Teatro Amazonas iluminado, é de todo mundo. Toque no cartão de Natal no início e jogue online!', u: '/', de: '12-01', ate: '12-25' },
  { t: 'Intervalo da Facul', x: 'Toda terça, das 20h às 22h, a mesa rápida vai até 100 pontos e quem não é sócio ganha 10 partidas à parte. Cada vitória entra no Placar do Intervalo.', u: '/?abrir=calcada' },
  { t: 'Revanche!', x: 'No fim da partida online, toque em Revanche e jogue de novo com a mesma turma. Quem não tocar em 30 segundos sai da mesa e alguém da turma do bairro senta no lugar.', u: '/?abrir=calcada' },
  { t: 'Mesa Básica na sua cor', x: 'Sócio tem a Mesa Básica: escolha entre 12 cores. Na mesa online que você criar, a turma toda joga na sua cor.', u: socio('mesas') },
  { t: 'Arrume a mão do seu jeito', x: 'Segure uma pedra e arraste pro lado: as outras abrem espaço. Dá pra arrumar até fora da sua vez, enquanto a turma joga.', u: '/' },
  { t: 'Segunda é de Lei', x: 'Toda segunda, das 19h às 23h, cada partida online conta no Placar da Segunda: partidas, vitórias e galos. Começa a semana na calçada!', u: '/?abrir=calcada' },
  { t: 'A carteira do Sócio da Calçada', x: 'Sócio tem carteira com número e foto, guardada no Perfil. Mostre pra turma no WhatsApp ou no Instagram!', u: socio('carteira') },
  { t: 'Pedra do seu jeito', x: 'Sócio monta a própria pedra: escolha a cor da pedra e a das bolinhas, qualquer cor. Fica em Personalizar › Pedras.', u: socio('pedras') },
  { t: 'Missões do dia', x: 'Todo dia tem 3 missões novas e o Desafio do dia. Cada uma dá moral pra subir de nível, e quem completa 3, 7 e 15 dias ganha comida pro avatar.', u: '/' },
  { t: 'Sexta da Calçada', x: 'Toda sexta, das 20h às 23h, o sócio ganha moral em dobro, e o Placar da Sexta conta as vitórias e os galos da noite.', u: '/?abrir=calcada' },
  { t: 'Papo de mesa', x: 'Na mesa com os amigos, toque em "Papo de mesa" e mande recado pra turma durante a partida. Sócio manda até áudio de 10 segundos.', u: socio('papo') },
  { t: 'Abra a sua mesa', x: 'Na Calçada, mesmo com mesa com lugar vago, dá pra abrir uma mesa nova só sua: a turma do bairro completa e o pessoal vai chegando.', u: '/?abrir=calcada' },
  { t: 'Conquistas com gosto de Manaus', x: 'Cada conquista libera um prêmio pro seu avatar: tapioca com tucumã, cuia de tacacá, X-caboquinho... Veja a próxima no Perfil.', u: '/' },
  { t: 'Rei ou Rainha da Calçada', x: 'Cada vitória online contra pessoas vale 3 pontos no ranking. O sócio que mais pontua na semana leva a coroa. Marque no Perfil se é Rei ou Rainha!', u: '/?abrir=ranking&apoio=dica' },
  { t: 'Passe de 7 ou 15 dias', x: 'Quer jogar sem limite só por uns dias? O Passe da semana sai por R$ 5,90 e o quinzenal por R$ 7,90, no Pix, sem renovar.', u: socio('passe') },
  { t: 'Jogue sem arrastar', x: 'Toque na pedra e depois na ponta onde ela encaixa. Só ficam marcadas as pontas certas: sem erro e sem pressa.', u: '/' },
  { t: 'Assista às mesas ao vivo', x: 'Na Calçada, toque em "Assistir" numa mesa rápida e veja a partida rolando, com o placar e os lances. Gostou? Entre no lugar vago.', u: '/?abrir=calcada' },
  { t: 'Monte a sua Turma', x: 'Junte até 40 amigos numa Turma, com nome e código pra chamar a galera. No Desafio das Confrarias, cada vitória de vocês conta ponto pra Turma.', u: '/?abrir=turma' },
  { t: 'Avatar do seu jeito', x: 'Sócio monta o avatar como quiser: pele, cabelo, rosto, roupa, o que leva na mão e o fundo. Fica no Perfil, em Personalizar.', u: socio('avatar') },
  { t: 'Cada mesa tem uma história', x: 'Ao trocar a mesa, toque em "Conheça a história das mesas": o Teatro, a Ponte, o Rio Solimões, o tucumã... cada uma conta um pedaço de Manaus.', u: '/' },
  { t: 'Quarta dos Amigos', x: 'Toda quarta, das 20h às 23h, a sua mesa com os amigos fica liberada: quem você chamar joga sem limite. Já combina com a turma!', u: '/?abrir=amigos' },
  { t: 'Sua estante de troféus', x: 'No Perfil fica a sua estante: troféus de bronze, prata e ouro com 100, 500 e 1.000. Na mesa online, toque no avatar de alguém pra ver a dele.', u: '/' },
  { t: 'Sábado dos Torneios', x: 'Todo sábado, das 10h às 22h, tem torneio com tema: cada partida online conta ponto, e o sócio mais bem colocado vira Campeão do Sábado.', u: '/?abrir=ranking&apoio=dica' },
  { t: 'Trocou de celular?', x: 'O plano e o progresso do sócio ficam guardados. No celular novo, o app acha o seu plano sozinho ou use o código em "Já sou sócio em outro aparelho".', u: socio('nuvem') },
  { t: 'Hall da Fama', x: 'Em Mais › Hall da Fama ficam os campeões da Calçada: Rei da semana, Campeão do Mês, Copa e Sábado. E quem está na disputa agora.', u: '/?abrir=campeoes' },
  { t: 'Treine de cabeça', x: 'No jogo offline, ligue o Modo torneio: 20 segundos por jogada e sem o contador das pontas. Ótimo treino pra mesa online.', u: '/' }
];
// a dica da semana do dia (de Manaus) de `agora`, ou null antes da primeira
export function dicaDaSemana(agora) {
  const m = new Date((agora || Date.now()) - 4 * 3600000), dia = m.toISOString().slice(0, 10);
  const k = Math.floor((Date.parse(dia + 'T12:00:00Z') - INICIO) / SEMANA);   // a semana vai de sexta a quinta
  if (k < 0) return null;
  // 01/12: dica de época (de/ate, mês-dia) fora da época: sai a seguinte
  const md = dia.slice(5), fora = d => d && d.de && !(md >= d.de && md <= d.ate);
  let i = k % DICAS.length; if (fora(DICAS[i])) i = (i + 1) % DICAS.length;
  return Object.assign({ n: i, semana: k }, DICAS[i]);
}
// os avisos para a rotina (index.js, avisosDeEvento): só na sexta, das 9h ao meio-dia de Manaus (as rodadas da manhã)
export function avisosDicas(agora) {
  agora = agora || Date.now();
  const m = new Date(agora - 4 * 3600000), h = m.getUTCHours();
  if (m.getUTCDay() !== 5 || h < 9 || h >= 12) return [];
  const d = dicaDaSemana(agora); if (!d) return [];
  return [{ chave: 'dica:' + m.toISOString().slice(0, 10), para: 'todos', caixa: true, msg: { titulo: '💡 Dica da semana: ' + d.t, texto: d.x, url: d.u } }];
}
