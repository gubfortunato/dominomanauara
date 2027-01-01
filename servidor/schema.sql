-- Caixa de mensagens do "Fale com a gente"
CREATE TABLE IF NOT EXISTS mensagens (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  criado_em INTEGER NOT NULL,
  tipo TEXT NOT NULL,
  texto TEXT NOT NULL,
  nome TEXT,
  contato TEXT,
  versao TEXT,
  aparelho TEXT,
  marca TEXT,
  status TEXT NOT NULL DEFAULT 'novo'
);
CREATE INDEX IF NOT EXISTS mensagens_status ON mensagens (status, criado_em);
CREATE INDEX IF NOT EXISTS mensagens_marca ON mensagens (marca, criado_em);

-- Lembretes para jogar (Web Push)
CREATE TABLE IF NOT EXISTS avisos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  endpoint TEXT NOT NULL UNIQUE,
  p256dh TEXT NOT NULL,
  auth TEXT NOT NULL,
  aparelho TEXT,
  criado_em INTEGER NOT NULL,
  ultimo_jogo INTEGER,
  ultimo_envio INTEGER,
  envios INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS avisos_envio ON avisos (ultimo_envio);
-- 18/11: lembretes por faixa (fase 7 = sentimos sua falta, 30 = o último), por ausência (base = quando a pessoa sumiu)
CREATE TABLE IF NOT EXISTS avisos_volta (id INTEGER PRIMARY KEY, fase INTEGER NOT NULL, base INTEGER NOT NULL, em INTEGER NOT NULL);

-- Mesa online: limite de mesas criadas por hora (resumo do endereço que muda todo dia)
CREATE TABLE IF NOT EXISTS mesas_criadas (marca TEXT NOT NULL, criado_em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS mesas_criadas_marca ON mesas_criadas (marca, criado_em);
-- 29/12 (conferência do painel): mesas abertas por dia, com os amigos e na mesa rápida. mesas_criadas é só o limite por hora: guarda 2 dias e
-- junta os dois tipos, então "mesas com os amigos em 7 dias" saía errado
CREATE TABLE IF NOT EXISTS mesas_dia (dia TEXT NOT NULL, tipo TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, tipo));

-- Plano Apoiador e doações (Asaas). Só código do aparelho, produto, valor e datas; nada de CPF ou cartão.
CREATE TABLE IF NOT EXISTS pedidos (id TEXT PRIMARY KEY, checkout TEXT, aparelho TEXT, produto TEXT NOT NULL, valor REAL NOT NULL, status TEXT NOT NULL, criado_em INTEGER NOT NULL, pago_em INTEGER, marca TEXT);
CREATE INDEX IF NOT EXISTS pedidos_checkout ON pedidos (checkout);
CREATE INDEX IF NOT EXISTS pedidos_marca ON pedidos (marca, criado_em);
CREATE TABLE IF NOT EXISTS planos (aparelho TEXT PRIMARY KEY, ate INTEGER NOT NULL, desde INTEGER NOT NULL, codigo TEXT NOT NULL);
-- 08/12 (auditoria: "nº de sócio divergente, 0336, 0335, 0334"): o número da carteira, gravado uma vez por conta (código) e nunca mais recalculado
CREATE TABLE IF NOT EXISTS socio_numeros (codigo TEXT PRIMARY KEY, numero INTEGER NOT NULL UNIQUE, desde INTEGER NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS planos_codigo ON planos (codigo);
CREATE TABLE IF NOT EXISTS eventos_asaas (id TEXT PRIMARY KEY, recebido_em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS tentativas (marca TEXT NOT NULL, tipo TEXT NOT NULL, criado_em INTEGER NOT NULL);
-- 10/11: números de mesa errados por rede (resumo; o endereço nunca é guardado), para travar quem testa número por número. 2 horas.
CREATE TABLE IF NOT EXISTS codigos_errados (marca TEXT NOT NULL, codigo TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (marca, codigo));
-- 10/11: chave do dono trocada pela Área do administrador: o resumo da chave nova e ela cifrada com a senha nova (uma linha só)
CREATE TABLE IF NOT EXISTS dono_cofre (id INTEGER PRIMARY KEY CHECK (id = 1), hash TEXT NOT NULL, cofre TEXT NOT NULL, trocado_em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS pedidos_aparelho ON pedidos (aparelho, status);
-- Lembrete de renovação: qual inscrição de aviso é de qual aparelho, e quais avisos de "seu plano está acabando" já foram
CREATE TABLE IF NOT EXISTS avisos_id (endpoint TEXT PRIMARY KEY, aparelho TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS avisos_id_aparelho ON avisos_id (aparelho);
-- Foto na mesa online (Plano Apoiador): uma por aparelho; "pub" é o código público da foto (o do aparelho nunca aparece)
CREATE TABLE IF NOT EXISTS fotos (aparelho TEXT PRIMARY KEY, pub TEXT NOT NULL UNIQUE, mime TEXT NOT NULL, dados TEXT NOT NULL, status TEXT NOT NULL, criado_em INTEGER NOT NULL, revisado_em INTEGER, denuncias INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS fotos_status ON fotos (status, criado_em);
-- O que a IA achou de cada foto (o motivo que o jogador lê quando é recusada) e o teste de saúde da IA
CREATE TABLE IF NOT EXISTS fotos_ia (aparelho TEXT PRIMARY KEY, pub TEXT, veredito TEXT, categoria TEXT, modelo TEXT, em INTEGER, tentou_em INTEGER, denuncias_vistas INTEGER);
CREATE TABLE IF NOT EXISTS ia_teste (id INTEGER PRIMARY KEY, em INTEGER NOT NULL, resultado TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lembretes_plano (aparelho TEXT NOT NULL, ate INTEGER NOT NULL, enviado_em INTEGER NOT NULL, PRIMARY KEY (aparelho, ate));
-- 3.38: aviso no dia em que o tempo de Apoiador acaba (um por vencimento)
CREATE TABLE IF NOT EXISTS lembretes_plano_fim (aparelho TEXT NOT NULL, ate INTEGER NOT NULL, enviado_em INTEGER NOT NULL, PRIMARY KEY (aparelho, ate));

-- Patrocinadores (cadastrados pelo dono) e quantas vezes cada espaço apareceu / foi tocado por dia
CREATE TABLE IF NOT EXISTS patrocinadores (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, texto TEXT, link TEXT, logo INTEGER, banners TEXT, espacos TEXT NOT NULL, inicio INTEGER, fim INTEGER, ativo INTEGER NOT NULL DEFAULT 1, peso INTEGER NOT NULL DEFAULT 1, criado_em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS patro_imgs (id INTEGER PRIMARY KEY AUTOINCREMENT, mime TEXT NOT NULL, dados TEXT NOT NULL, criado_em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS patro_contagem (patro INTEGER NOT NULL, dia TEXT NOT NULL, espaco TEXT NOT NULL, vistas INTEGER NOT NULL DEFAULT 0, cliques INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (patro, dia, espaco));

-- Turmas (grupos por código) e o Desafio das Confrarias (1º/11 a 20/12; 3 títulos = Grande Taça)
CREATE TABLE IF NOT EXISTS turmas (codigo TEXT PRIMARY KEY, nome TEXT NOT NULL, criador TEXT, criada INTEGER NOT NULL, titulos INTEGER NOT NULL DEFAULT 0);
CREATE UNIQUE INDEX IF NOT EXISTS turmas_nome ON turmas (lower(nome));
CREATE TABLE IF NOT EXISTS turma_membros (aparelho TEXT PRIMARY KEY, turma TEXT NOT NULL, nome TEXT, entrou INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS turma_membros_turma ON turma_membros (turma, entrou);
-- 24/11 (ideia de jogador, aprovada pelo dono): o escudo da Turma, escolhido por quem criou (sócio): a cor e o símbolo
CREATE TABLE IF NOT EXISTS turma_escudo (turma TEXT PRIMARY KEY, cor INTEGER NOT NULL, simbolo TEXT NOT NULL, por TEXT, em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS desafio_pontos (edicao INTEGER NOT NULL, turma TEXT NOT NULL, pontos INTEGER NOT NULL DEFAULT 0, ultimo INTEGER, PRIMARY KEY (edicao, turma));
CREATE TABLE IF NOT EXISTS desafio_jogos (edicao INTEGER NOT NULL, dia TEXT NOT NULL, vencedora TEXT NOT NULL, perdedora TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (edicao, dia, vencedora, perdedora));
CREATE TABLE IF NOT EXISTS desafio_campeas (edicao INTEGER PRIMARY KEY, turma TEXT, pontos INTEGER, fechada_em INTEGER);
-- 10/11: o craque de cada Turma (quem trouxe os pontos na edição) e a posição de cada Turma no último aviso das 18h
CREATE TABLE IF NOT EXISTS desafio_membros (edicao INTEGER NOT NULL, turma TEXT NOT NULL, aparelho TEXT NOT NULL, pontos INTEGER NOT NULL DEFAULT 0, ultimo INTEGER, PRIMARY KEY (edicao, turma, aparelho));
CREATE TABLE IF NOT EXISTS desafio_pos (edicao INTEGER NOT NULL, turma TEXT NOT NULL, pos INTEGER NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (edicao, turma));
-- 10/11 (pedido do dono): quem era da Turma campeã quando o Desafio fechou (brasão dourado, selo 🏆 e a Mesa da Campeã
-- até o fim do Desafio seguinte)
CREATE TABLE IF NOT EXISTS desafio_campeas_membros (edicao INTEGER NOT NULL, aparelho TEXT NOT NULL, PRIMARY KEY (edicao, aparelho));
-- 10/11: os pontos de cada Turma por dia (na reta final, a vitória vale 1 ou 2, conforme tenha sócio na dupla)
CREATE TABLE IF NOT EXISTS desafio_dia (edicao INTEGER NOT NULL, dia TEXT NOT NULL, turma TEXT NOT NULL, pontos INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (edicao, dia, turma));
-- 04/11 (dono): sem plano, as partidas de desafio entre Turmas não gastam a partida grátis do dia (até 2 por dia, contadas aqui)
CREATE TABLE IF NOT EXISTS desafio_uso (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- 04/11 (dono): trava do jogo offline: quantas partidas offline cada aparelho jogou no dia (o app confere a cada 48 h, no máximo)
CREATE TABLE IF NOT EXISTS offline_uso (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));

-- "Hoje no Dominó Manauara" (3.24): partidas terminadas, galos e batidas de carroça do dia (dia de Manaus)
CREATE TABLE IF NOT EXISTS vivo_dia (dia TEXT PRIMARY KEY, partidas INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, carrocas INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS vivo_envios (marca TEXT NOT NULL, criado_em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS vivo_envios_marca ON vivo_envios (marca, criado_em);

-- Cortesia do dono (3.25): o aparelho do administrador fica com selo de doador e tempo de Apoiador, sem pagamento
CREATE TABLE IF NOT EXISTS cortesias (aparelho TEXT PRIMARY KEY, nivel INTEGER NOT NULL DEFAULT 1, desde INTEGER NOT NULL);

-- Bloqueio de jogadores pelo administrador (3.25) e a lista de quem jogou online nos últimos dias (para bloquear)
CREATE TABLE IF NOT EXISTS bloqueios (aparelho TEXT PRIMARY KEY, nome TEXT, motivo TEXT, em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS jogadores_vistos (aparelho TEXT PRIMARY KEY, nome TEXT, av TEXT, mesa TEXT, visto_em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS jogadores_vistos_em ON jogadores_vistos (visto_em);

-- "No app agora" (3.26): em que parte do jogo cada pessoa está (o app avisa a cada minuto); some depois de 1 dia
CREATE TABLE IF NOT EXISTS presenca (aparelho TEXT PRIMARY KEY, nome TEXT, av TEXT, nv INTEGER, tela TEXT, modo TEXT, detalhe TEXT, menor INTEGER NOT NULL DEFAULT 0, visto_em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS presenca_visto ON presenca (visto_em);

-- Ranking da calçada (3.29): partidas online ganhas e jogadas (inteiras) por pessoa, por semana (S2026-10-19) e por mês
-- (M2026-10); quem pediu para não aparecer fica em ranking_fora
CREATE TABLE IF NOT EXISTS ranking (periodo TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, av TEXT, nv INTEGER, ganhas INTEGER NOT NULL DEFAULT 0, jogadas INTEGER NOT NULL DEFAULT 0, atualizado INTEGER NOT NULL, PRIMARY KEY (periodo, aparelho));
CREATE INDEX IF NOT EXISTS ranking_top ON ranking (periodo, ganhas DESC, jogadas, atualizado);
CREATE TABLE IF NOT EXISTS ranking_fora (aparelho TEXT PRIMARY KEY, em INTEGER NOT NULL);

-- 3.37: ranking por pontos (semanas a partir de 26/10/2026 e meses a partir de novembro). Vitória contra pessoas +3,
-- contra robôs +1 (só as 3 primeiras do dia), derrota contra pessoas -1 (nunca abaixo de 0); contra a mesma pessoa,
-- só as 5 primeiras partidas do dia contam ponto. calcada_robo e calcada_par guardam essas contas do dia (2 dias).
CREATE TABLE IF NOT EXISTS calcada (periodo TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, av TEXT, nv INTEGER, pontos INTEGER NOT NULL DEFAULT 0, ganhas INTEGER NOT NULL DEFAULT 0, jogadas INTEGER NOT NULL DEFAULT 0, ganhas_gente INTEGER NOT NULL DEFAULT 0, jogadas_gente INTEGER NOT NULL DEFAULT 0, atualizado INTEGER NOT NULL, PRIMARY KEY (periodo, aparelho));
CREATE INDEX IF NOT EXISTS calcada_top ON calcada (periodo, pontos DESC);
CREATE TABLE IF NOT EXISTS calcada_robo (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
CREATE TABLE IF NOT EXISTS calcada_par (dia TEXT NOT NULL, a TEXT NOT NULL, b TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, a, b));

-- 3.39: progresso do jogo guardado para quem apoia (nível, conquistas, avatar e histórico), para não perder ao trocar de
-- celular ou se o navegador apagar os dados. Ligado ao código do aparelho; vai junto com o código do plano.
CREATE TABLE IF NOT EXISTS progresso (aparelho TEXT PRIMARY KEY, dados TEXT NOT NULL, atualizado INTEGER NOT NULL);
-- 3.41: o administrador pediu outro apelido (apelido ofensivo que passou pelo filtro); some quando o apelido muda
CREATE TABLE IF NOT EXISTS apelidos_trocar (aparelho TEXT PRIMARY KEY, nome TEXT NOT NULL, em INTEGER NOT NULL);
-- 3.41: ritmo das jogadas por aparelho e dia (robôs de fora); 30 dias
CREATE TABLE IF NOT EXISTS ritmo (dia TEXT NOT NULL, aparelho TEXT NOT NULL, jogadas INTEGER NOT NULL DEFAULT 0, rapidas INTEGER NOT NULL DEFAULT 0, soma_ms INTEGER NOT NULL DEFAULT 0, sem_app INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));

-- 3.41: caixa de notificações do app (mensagens para todos e avisos de evento; o celular busca no máximo a cada 30 min)
CREATE TABLE IF NOT EXISTS caixa (id INTEGER PRIMARY KEY AUTOINCREMENT, chave TEXT UNIQUE, titulo TEXT NOT NULL, texto TEXT NOT NULL, url TEXT, em INTEGER NOT NULL);

-- 28/10: o aparelho do teste automático de cada publicação nunca fica bloqueado (ele cria uma mesa, entra e sai)
DELETE FROM bloqueios WHERE aparelho LIKE 'teste-publicacao-%';
DELETE FROM ritmo WHERE aparelho LIKE 'teste-publicacao-%';

-- 3.42: papo da mesa (mesa com os amigos). As mensagens ficam só na mesa enquanto ela existe; aqui fica apenas a
-- mensagem denunciada (com as 10 de antes) para o administrador ver, por até 30 dias.
CREATE TABLE IF NOT EXISTS papo_denuncias (id INTEGER PRIMARY KEY AUTOINCREMENT, em INTEGER NOT NULL, mesa TEXT NOT NULL, msg_em INTEGER NOT NULL,
  autor TEXT NOT NULL, autor_nome TEXT, denunciante TEXT NOT NULL, texto TEXT, contexto TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS papo_denuncias_um ON papo_denuncias (mesa, msg_em, autor, denunciante);
CREATE INDEX IF NOT EXISTS papo_denuncias_em ON papo_denuncias (em);
-- 10/11: áudio do papo denunciado (o som, para o administrador ouvir), por até 30 dias
CREATE TABLE IF NOT EXISTS papo_vozes (mesa TEXT NOT NULL, msg_em INTEGER NOT NULL, em INTEGER NOT NULL, tipo TEXT NOT NULL, dados TEXT NOT NULL, PRIMARY KEY (mesa, msg_em));

-- 28/10: planos. Sem plano: nas mesas com os amigos, cria 1 mesa e joga 1 partida por dia; na mesa rápida, 5 partidas
-- completas por dia (dia de Brasília). Guarda só a contagem do dia por aparelho, por 7 dias.
CREATE TABLE IF NOT EXISTS limites (dia TEXT NOT NULL, aparelho TEXT NOT NULL, mesas INTEGER NOT NULL DEFAULT 0, partidas INTEGER NOT NULL DEFAULT 0,
  publicas INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- 28/10 (pedido do dono): contra quem apaga os dados do app para jogar mais de graça no mesmo dia. aparelhos: quando cada
-- código de aparelho apareceu numa mesa online pela 1ª vez (os que já existiam ficam com 0). limites_rede: quem bateu o
-- limite hoje, por rede (só um resumo do endereço com o dia, que muda todo dia; o endereço nunca é guardado), por 2 dias.
CREATE TABLE IF NOT EXISTS marcos (chave TEXT PRIMARY KEY, em INTEGER NOT NULL);   -- (o que roda uma vez só; criada aqui antes do 1º uso)
CREATE TABLE IF NOT EXISTS aparelhos (aparelho TEXT PRIMARY KEY, desde INTEGER NOT NULL);
-- 10/11: limites herdados (pela rede ou pelo apelido) para o painel "Possíveis burlas" do dono
CREATE TABLE IF NOT EXISTS burlas (dia TEXT NOT NULL, aparelho TEXT NOT NULL, tipo TEXT NOT NULL, via TEXT NOT NULL, nome TEXT, em INTEGER NOT NULL, PRIMARY KEY (dia, aparelho, tipo));
-- (uma tabela por vez: o D1 recusa SELECT composto grande, "too many terms in compound SELECT")
INSERT OR IGNORE INTO aparelhos (aparelho, desde) SELECT aparelho, 0 FROM jogadores_vistos WHERE aparelho IS NOT NULL AND aparelho <> '' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'aparelhos-antigos');
INSERT OR IGNORE INTO aparelhos (aparelho, desde) SELECT aparelho, 0 FROM planos WHERE aparelho IS NOT NULL AND aparelho <> '' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'aparelhos-antigos');
INSERT OR IGNORE INTO aparelhos (aparelho, desde) SELECT aparelho, 0 FROM presenca WHERE aparelho IS NOT NULL AND aparelho <> '' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'aparelhos-antigos');
INSERT OR IGNORE INTO aparelhos (aparelho, desde) SELECT DISTINCT aparelho, 0 FROM ranking WHERE aparelho IS NOT NULL AND aparelho <> '' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'aparelhos-antigos');
INSERT OR IGNORE INTO aparelhos (aparelho, desde) SELECT DISTINCT aparelho, 0 FROM calcada WHERE aparelho IS NOT NULL AND aparelho <> '' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'aparelhos-antigos');
INSERT OR IGNORE INTO aparelhos (aparelho, desde) SELECT DISTINCT aparelho, 0 FROM pedidos WHERE aparelho IS NOT NULL AND aparelho <> '' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'aparelhos-antigos');
INSERT OR IGNORE INTO marcos (chave, em) VALUES ('aparelhos-antigos', CAST(strftime('%s', 'now') AS INTEGER) * 1000);
CREATE TABLE IF NOT EXISTS limites_rede (dia TEXT NOT NULL, marca TEXT NOT NULL, tipo TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, em INTEGER NOT NULL,
  PRIMARY KEY (dia, marca, tipo, aparelho));
-- 28/10: aviso dos planos no sino, uma vez (7 dias antes de os limites valerem)
INSERT OR IGNORE INTO caixa (chave, titulo, texto, url, em) VALUES ('planos-2026-11-05', 'Chegou o Sócio da Calçada',
  'Sócio da Calçada: partidas sem limite, ranking completo, estatísticas, foto, selo e avatares. Promoção de lançamento até 4/11: R$ 9,90 por mês nos 3 primeiros meses (depois R$ 14,90). A partir de 5/11, sem plano: 5 partidas por dia na mesa rápida e 1 partida por dia com os amigos. O jogo offline continua sem limite. Toque para ver.',
  './?apoio=renovar', CAST(strftime('%s', 'now') AS INTEGER) * 1000);   -- a hora da publicação (não no futuro: o sino marcaria como nova de novo)

-- 28/10 (pedido do dono): o aviso já publicado sai sem a frase do presente de quem já tinha pago (a hora fica a mesma)
UPDATE caixa SET texto = 'Sócio da Calçada: partidas sem limite, ranking completo, estatísticas, foto, selo e avatares. Promoção de lançamento até 4/11: R$ 9,90 por mês nos 3 primeiros meses (depois R$ 14,90). A partir de 5/11, sem plano: 5 partidas por dia na mesa rápida e 1 partida por dia com os amigos. O jogo offline continua sem limite. Toque para ver.' WHERE chave = 'planos-2026-11-05' AND texto <> 'Sócio da Calçada: partidas sem limite, ranking completo, estatísticas, foto, selo e avatares. Promoção de lançamento até 4/11: R$ 9,90 por mês nos 3 primeiros meses (depois R$ 14,90). A partir de 5/11, sem plano: 5 partidas por dia na mesa rápida e 1 partida por dia com os amigos. O jogo offline continua sem limite. Toque para ver.';

-- 28/10: Sócio da Calçada que renova sozinho (assinatura do Asaas, no cartão): mensal, trimestral ou anual. Uma linha por
-- pedido de assinatura: o aparelho, o checkout, a assinatura e o cliente do Asaas (só os códigos, para ligar cada cobrança
-- ao aparelho), o produto, o valor da 1ª cobrança, quantas cobranças têm o preço da promoção (0 = sem promoção), quantas
-- já foram pagas e quando o valor passou para o normal no Asaas (reajustada; reajuste_erro guarda o último erro).
CREATE TABLE IF NOT EXISTS assinaturas (pedido TEXT PRIMARY KEY, aparelho TEXT NOT NULL, checkout TEXT, assinatura TEXT, cliente TEXT,
  status TEXT NOT NULL, criado_em INTEGER NOT NULL, pago_em INTEGER, cancelada_em INTEGER,
  produto TEXT NOT NULL DEFAULT 'apm', valor REAL, promo INTEGER NOT NULL DEFAULT 0, pagos INTEGER NOT NULL DEFAULT 0,
  reajustada INTEGER, reajuste_tentado INTEGER, reajuste_erro TEXT);
CREATE INDEX IF NOT EXISTS assinaturas_ass ON assinaturas (assinatura);
-- 24/11 (dono): preços novos (12,90 / 27,90 / 84,90). Quem já teve a renovação ajustada para o preço antigo (14,90 / 37,90 /
-- 99,90) volta para a fila e o servidor ajusta no Asaas para o novo. Só os ajustes feitos até 24/11 (o corte é meia-noite de 25/11 em Manaus).
UPDATE assinaturas SET reajustada = NULL, reajuste_tentado = NULL WHERE status = 'ativa' AND produto IN ('apm', 'ap3', 'ap12') AND reajustada IS NOT NULL AND reajustada < 1795579200000;
CREATE INDEX IF NOT EXISTS assinaturas_cli ON assinaturas (cliente);
CREATE INDEX IF NOT EXISTS assinaturas_ap ON assinaturas (aparelho);
CREATE INDEX IF NOT EXISTS assinaturas_ck ON assinaturas (checkout);

-- 28/10 (pedido do dono: honrar quem já pagou): na primeira publicação com o Sócio da Calçada, todo aparelho que já tinha
-- pago qualquer valor ganha 1 ano (365 dias) de sócio de presente, contados do lançamento dos limites (LANCAMENTO_MS) e
-- somados ao tempo que ainda tiver. Roda uma vez só (marco 'presente-fundador'); quem pagar depois não entra.
CREATE TABLE IF NOT EXISTS marcos (chave TEXT PRIMARY KEY, em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS presentes (aparelho TEXT NOT NULL, tipo TEXT NOT NULL, dias INTEGER NOT NULL, ate INTEGER NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (aparelho, tipo));
INSERT OR IGNORE INTO presentes (aparelho, tipo, dias, ate, em)
  SELECT DISTINCT aparelho, 'fundador', 365, 0, CAST(strftime('%s', 'now') AS INTEGER) * 1000 FROM pedidos
  WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> '' AND aparelho NOT LIKE 'teste-publicacao-%'
    AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador');
INSERT OR IGNORE INTO planos (aparelho, ate, desde, codigo)
  SELECT p.aparelho, 0, CAST(strftime('%s', 'now') AS INTEGER) * 1000, upper(hex(randomblob(4))) FROM presentes p
  WHERE p.tipo = 'fundador' AND NOT EXISTS (SELECT 1 FROM planos x WHERE x.aparelho = p.aparelho)
    AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador');
UPDATE planos SET ate = MAX(ate, 1793847600000) + 365 * 86400000   -- LANCAMENTO_MS; 28/10 (dono): 1 ano de presente
  WHERE aparelho IN (SELECT aparelho FROM presentes WHERE tipo = 'fundador')
    AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador');
UPDATE presentes SET ate = (SELECT ate FROM planos WHERE planos.aparelho = presentes.aparelho)
  WHERE tipo = 'fundador' AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador');
INSERT OR IGNORE INTO marcos (chave, em) VALUES ('presente-fundador', CAST(strftime('%s', 'now') AS INTEGER) * 1000);

-- 03/11 (dono): o presente de quem pagou antes do Sócio da Calçada é 1 ano NO TOTAL: vale até 05/11/2027 (no app, que mostra a
-- data de Manaus; 1825470000000 = 06/11/2027 00:00 de Brasília), e não 1 ano somado ao tempo comprado. Ninguém perde tempo pago (todos tinham comprado menos de 1
-- ano). Não mexe em quem pagou de novo depois do presente (o tempo novo é dele) nem nas cortesias. A data de antes fica
-- guardada em presentes_ajuste (dá para desfazer). Roda uma vez (marco 'presente-fundador-1ano').
-- 17/11 (pedido do dono): presentes que o administrador deu (ate_antes: o "até" do plano antes, para desfazer)
CREATE TABLE IF NOT EXISTS presentes_dono (id INTEGER PRIMARY KEY AUTOINCREMENT, aparelho TEXT NOT NULL, tipo TEXT NOT NULL, ate_antes INTEGER, ate INTEGER NOT NULL, cortesia_nova INTEGER NOT NULL DEFAULT 0, em INTEGER NOT NULL, tirado INTEGER);
CREATE INDEX IF NOT EXISTS presentes_dono_ap ON presentes_dono (aparelho, em);
CREATE TABLE IF NOT EXISTS presentes_ajuste (aparelho TEXT PRIMARY KEY, ate_antes INTEGER NOT NULL, em INTEGER NOT NULL);
INSERT OR IGNORE INTO presentes_ajuste (aparelho, ate_antes, em)
  SELECT aparelho, ate, CAST(strftime('%s', 'now') AS INTEGER) * 1000 FROM planos
  WHERE aparelho IN (SELECT aparelho FROM presentes WHERE tipo = 'fundador')
    AND aparelho NOT IN (SELECT aparelho FROM cortesias)
    AND ate > 1825470000000
    AND NOT EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = planos.aparelho AND x.status = 'pago'
      AND x.pago_em > (SELECT em FROM marcos WHERE chave = 'presente-fundador'))
    AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador-1ano');
UPDATE planos SET ate = 1825470000000
  WHERE aparelho IN (SELECT aparelho FROM presentes_ajuste)
    AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador-1ano');
UPDATE presentes SET ate = 1825470000000
  WHERE tipo = 'fundador' AND aparelho IN (SELECT aparelho FROM presentes_ajuste)
    AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'presente-fundador-1ano');
INSERT OR IGNORE INTO marcos (chave, em) VALUES ('presente-fundador-1ano', CAST(strftime('%s', 'now') AS INTEGER) * 1000);

-- 03/11 (pedido do dono): números da área do administrador. "jogadores": um aparelho por linha (quando apareceu pela
-- primeira vez, a última vez no dia, partidas e mãos que o app dele já contou). "semente" = 1: veio das tabelas que já
-- existiam (quem jogou online, salvou o progresso, é sócio ou abriu o app nas últimas 24 h) antes de a contagem começar.
CREATE TABLE IF NOT EXISTS jogadores (aparelho TEXT PRIMARY KEY, primeiro INTEGER NOT NULL, ultimo INTEGER NOT NULL,
  partidas INTEGER NOT NULL DEFAULT 0, maos INTEGER NOT NULL DEFAULT 0, jogou INTEGER NOT NULL DEFAULT 0,
  informou INTEGER NOT NULL DEFAULT 0, semente INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS jogadores_primeiro ON jogadores (primeiro);
CREATE INDEX IF NOT EXISTS jogadores_ultimo ON jogadores (ultimo);
-- 18/11 (painel do dono: quem joga e quem sumiu): o último apelido que o app mandou de cada aparelho (menor de 18: sem apelido)
CREATE TABLE IF NOT EXISTS jogadores_nome (aparelho TEXT PRIMARY KEY, nome TEXT, av TEXT, menor INTEGER NOT NULL DEFAULT 0, em INTEGER NOT NULL);
-- quem abriu o app em cada hora (horário de Manaus); fica 60 dias
CREATE TABLE IF NOT EXISTS acessos_hora (dia TEXT NOT NULL, hora INTEGER NOT NULL, aparelho TEXT NOT NULL, PRIMARY KEY (dia, hora, aparelho));
-- o maior número de pessoas com o app aberto ao mesmo tempo em cada hora
CREATE TABLE IF NOT EXISTS pico_hora (dia TEXT NOT NULL, hora INTEGER NOT NULL, maximo INTEGER NOT NULL, em INTEGER, PRIMARY KEY (dia, hora));
-- 24/12: quantos estavam jogando online e offline em cada hora (soma das medidas, o maior e quantas medidas). Só totais
CREATE TABLE IF NOT EXISTS jogo_hora (dia TEXT NOT NULL, hora INTEGER NOT NULL, online INTEGER NOT NULL DEFAULT 0, offline INTEGER NOT NULL DEFAULT 0,
  online_max INTEGER NOT NULL DEFAULT 0, offline_max INTEGER NOT NULL DEFAULT 0, medidas INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, hora));
-- partidas (200 pontos) terminadas por dia e aparelho, offline e online
CREATE TABLE IF NOT EXISTS partidas_dia (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- quem já existia antes da contagem (uma tabela por vez: o D1 recusa um SELECT composto grande)
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, desde, desde, 1, 1 FROM aparelhos WHERE aparelho NOT LIKE 'teste-%' AND desde < 1793764800000;
-- 31/12 (conferência do dono): cada publicação copiava também quem só passou pela entrada e saiu, sem abrir o jogo (182 em dez dias contavam como "já jogaram")
DELETE FROM jogadores WHERE semente = 1 AND primeiro >= 1793764800000 AND partidas = 0 AND maos = 0 AND informou = 0 AND ultimo = primeiro;
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, visto_em, visto_em, 1, 1 FROM jogadores_vistos WHERE aparelho NOT LIKE 'teste-%' AND visto_em < 1793764800000;
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, MIN(atualizado), MAX(atualizado), 1, 1 FROM calcada WHERE aparelho NOT LIKE 'teste-%' GROUP BY aparelho HAVING MIN(atualizado) < 1793764800000;
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, MIN(atualizado), MAX(atualizado), 1, 1 FROM ranking WHERE aparelho NOT LIKE 'teste-%' GROUP BY aparelho HAVING MIN(atualizado) < 1793764800000;
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, atualizado, atualizado, 1, 1 FROM progresso WHERE aparelho NOT LIKE 'teste-%' AND atualizado < 1793764800000;
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, desde, desde, 1, 1 FROM planos WHERE aparelho NOT LIKE 'teste-%' AND desde < 1793764800000;
INSERT OR IGNORE INTO jogadores (aparelho, primeiro, ultimo, jogou, semente)
  SELECT aparelho, CASE WHEN visto_em > 0 THEN visto_em ELSE CAST(strftime('%s', 'now') AS INTEGER) * 1000 END,
    CASE WHEN visto_em > 0 THEN visto_em ELSE CAST(strftime('%s', 'now') AS INTEGER) * 1000 END, 0, 1 FROM presenca WHERE aparelho NOT LIKE 'teste-%' AND visto_em > 0 AND visto_em < 1793764800000;

-- 03/11 (pedido do dono): os aparelhos com cortesia (o dono e a Erika) são sócios como um jogador de verdade: plano de
-- sócio por 10 anos (o mesmo que o /dono/cortesia dá desde a 3.36; os aparelhos de antes da 3.36 ficaram sem plano).
INSERT OR IGNORE INTO planos (aparelho, ate, desde, codigo)
  SELECT c.aparelho, CAST(strftime('%s', 'now') AS INTEGER) * 1000 + 3650 * 86400000, c.desde, upper(hex(randomblob(4))) FROM cortesias c
  WHERE NOT EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = c.aparelho);
UPDATE planos SET ate = CAST(strftime('%s', 'now') AS INTEGER) * 1000 + 3650 * 86400000
  WHERE aparelho IN (SELECT aparelho FROM cortesias) AND ate < CAST(strftime('%s', 'now') AS INTEGER) * 1000 + 365 * 86400000;

-- 04/11 (dono): Turma com nome de baixo calão ("Pombona") renomeada; os pontos ficam
UPDATE turmas SET nome = 'Turma sem nome' WHERE lower(nome) LIKE '%pombon%' OR lower(nome) LIKE '%pombao%' OR lower(nome) LIKE '%pombão%';

-- 10/11 (pedido do dono: pertencimento dos sócios, tudo automático)
-- Copa dos Sócios (de 3 em 3 meses): o resultado de cada edição. pos 1 a 3 = pódio, 0 = participou, -1 = edição sem ninguém
CREATE TABLE IF NOT EXISTS copa_premios (
  edicao TEXT NOT NULL,          -- C2026-11
  n INTEGER NOT NULL,            -- 1 = 1ª Copa
  aparelho TEXT NOT NULL,
  codigo TEXT,                   -- código do plano (o prêmio vai junto para outro celular)
  nome TEXT,
  pos INTEGER NOT NULL,
  pontos INTEGER NOT NULL DEFAULT 0,
  em INTEGER NOT NULL,
  PRIMARY KEY (edicao, aparelho)
);
CREATE INDEX IF NOT EXISTS copa_premios_codigo ON copa_premios (codigo);
-- Tempo de casa: desde quando a conta de sócio (código) está seguida, sem ficar mais de 7 dias vencida
CREATE TABLE IF NOT EXISTS socio_casa (
  codigo TEXT PRIMARY KEY,
  desde INTEGER NOT NULL
);
-- marcas de tempo de casa (3, 6, 12 meses) que já tiveram aviso
CREATE TABLE IF NOT EXISTS socio_marcas (
  codigo TEXT NOT NULL,
  marca INTEGER NOT NULL,
  em INTEGER NOT NULL,
  PRIMARY KEY (codigo, marca)
);
-- 24/12 (dono): quem deixa o tempo acabar estando na mesa (o robô joga por ele), por dia e aparelho, só para o administrador. 30 dias.
-- partidas: em quantas isso aconteceu; jogadas: quantas o robô fez; trocas: vezes que o robô assumiu a cadeira; escapou: derrotas que
-- não contaram porque o robô jogou demais por ela (todas com a pessoa conectada). Queda de internet não entra; menor de 18 também não
CREATE TABLE IF NOT EXISTS parados (dia TEXT NOT NULL, aparelho TEXT NOT NULL, partidas INTEGER NOT NULL DEFAULT 0, jogadas INTEGER NOT NULL DEFAULT 0,
  trocas INTEGER NOT NULL DEFAULT 0, escapou INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- 10/11: partidas abandonadas no dia por aparelho (a 3ª deixa 15 min sem mesa rápida), guardadas por 2 dias
CREATE TABLE IF NOT EXISTS abandonos (
  dia TEXT NOT NULL,
  aparelho TEXT NOT NULL,
  n INTEGER NOT NULL DEFAULT 0,
  ultimo INTEGER NOT NULL,
  PRIMARY KEY (dia, aparelho)
);
-- avisos automáticos de evento (Sexta da Calçada, Copa, tempo de casa): cada um sai uma vez por inscrição
CREATE TABLE IF NOT EXISTS avisos_ev (
  aviso INTEGER NOT NULL,        -- avisos.id
  chave TEXT NOT NULL,
  em INTEGER NOT NULL,
  PRIMARY KEY (aviso, chave)
);
-- 11/11: os aparelhos do dono (aviso dos confrontos do Desafio ao vivo)
CREATE TABLE IF NOT EXISTS dono_aparelhos (aparelho TEXT PRIMARY KEY, em INTEGER NOT NULL);
-- 11/11: apelidos bloqueados (quem volta com outro aparelho e o mesmo apelido cai sozinho). parte = 1: qualquer apelido que contém
CREATE TABLE IF NOT EXISTS apelidos_bloqueados (termo TEXT PRIMARY KEY, parte INTEGER NOT NULL DEFAULT 0, motivo TEXT, em INTEGER NOT NULL);
INSERT OR IGNORE INTO apelidos_bloqueados (termo, parte, motivo, em) SELECT lower(nome), 0, 'de quem já estava bloqueado', em FROM bloqueios
  WHERE nome IS NOT NULL AND length(nome) >= 4 AND NOT EXISTS (SELECT 1 FROM marcos WHERE chave = 'apelidos-bloqueados-1');
INSERT OR IGNORE INTO marcos (chave, em) VALUES ('apelidos-bloqueados-1', 0);
-- 12/11 (pedido do dono: endurecer contra quem usa vários aparelhos para jogar mais que o limite grátis; pessoa.js).
-- pessoa_dia: os aparelhos que jogaram hoje (sem plano), com o apelido limpo e o resumo da rede do dia, por 2 dias.
-- apelidos_vigia: apelido em vários aparelhos: por 7 dias, os aparelhos com ele dividem um limite só (perdao: o dono tirou
-- da vigia, não volta até essa data). vigia_tentativas: aparelhos novos que tentaram passar do limite depois do aviso.
CREATE TABLE IF NOT EXISTS pessoa_dia (dia TEXT NOT NULL, nome TEXT NOT NULL, marca TEXT NOT NULL, aparelho TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (dia, nome, marca, aparelho));
CREATE INDEX IF NOT EXISTS pessoa_dia_ap ON pessoa_dia (aparelho);
CREATE TABLE IF NOT EXISTS apelidos_vigia (nome TEXT PRIMARY KEY, apelido TEXT, motivo TEXT, desde INTEGER NOT NULL, ate INTEGER NOT NULL, avisado INTEGER, bloqueado INTEGER, aparelhos TEXT, perdao INTEGER);
CREATE TABLE IF NOT EXISTS vigia_tentativas (nome TEXT NOT NULL, aparelho TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (nome, aparelho));
-- 12/11 (pedido do dono): Quarta dos Amigos (quarta.js). quarta_jog: partidas sem limite na mesa de um sócio, por dia e
-- aparelho (para o painel). convites: quem abriu o app pela 1ª vez pelo link de uma mesa e entrou nela (só para medir).
CREATE TABLE IF NOT EXISTS quarta_jog (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- 08/12 (pedido do dono): Placar da Quinta das Duplas (quinta.js): por quinta (semana = o dia da quinta, Manaus) e aparelho
-- 08/12 (pedido do dono): NPS (nps.js). Sem dado pessoal: a chave é sorteada no celular só para juntar o questionário à nota
-- aparelho: só de quem marcou "Sim" na P10 (topa ser chamado), para o dono responder no Ajuda e suporte; status/obs: a tratativa do dono
CREATE TABLE IF NOT EXISTS nps (chave TEXT PRIMARY KEY, criado INTEGER NOT NULL, nota INTEGER NOT NULL, classe TEXT NOT NULL, versao TEXT, socio INTEGER NOT NULL DEFAULT 0, gatilho TEXT, q TEXT, completo INTEGER NOT NULL DEFAULT 0, aparelho TEXT, status TEXT, obs TEXT, respondido INTEGER);
CREATE INDEX IF NOT EXISTS nps_criado ON nps (criado);
CREATE TABLE IF NOT EXISTS nps_visto (dia TEXT NOT NULL, gatilho TEXT NOT NULL, socio INTEGER NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, gatilho, socio));
CREATE TABLE IF NOT EXISTS quinta_placar (semana TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, av TEXT, vitorias INTEGER NOT NULL DEFAULT 0, seq INTEGER NOT NULL DEFAULT 0, maxseq INTEGER NOT NULL DEFAULT 0, disputas INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (semana, aparelho));
CREATE TABLE IF NOT EXISTS convites (aparelho TEXT PRIMARY KEY, anfitriao TEXT, socio_anfitriao INTEGER NOT NULL DEFAULT 0, quarta INTEGER NOT NULL DEFAULT 0, mesa TEXT, em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS convites_em ON convites (em);
-- 12/11 (pedido do dono): conversa com o suporte (suporte.js). Cada mensagem do "Fale com a gente" mandada pelo app fica
-- ligada ao aparelho (de = 'j'); a resposta do dono (de = 'd') aparece no app de quem mandou. msg: a mensagem da caixa.
CREATE TABLE IF NOT EXISTS suporte (id INTEGER PRIMARY KEY AUTOINCREMENT, msg INTEGER, aparelho TEXT NOT NULL, de TEXT NOT NULL, texto TEXT NOT NULL, em INTEGER NOT NULL, lida INTEGER);
CREATE INDEX IF NOT EXISTS suporte_ap ON suporte (aparelho, em);
CREATE INDEX IF NOT EXISTS suporte_msg ON suporte (msg);
-- 13/11 (pedido do dono): relatório do dia (gestor.js): os números de cada dia, fechados às 9h (Manaus) do dia seguinte, por 90 dias
CREATE TABLE IF NOT EXISTS relatorios (dia TEXT PRIMARY KEY, dados TEXT NOT NULL, em INTEGER NOT NULL);
-- 13/11: sugestão de resposta da IA para cada mensagem do suporte (o dono confere no painel; nunca vai sozinha)
CREATE TABLE IF NOT EXISTS suporte_sugestao (msg INTEGER PRIMARY KEY, texto TEXT NOT NULL, modelo TEXT, em INTEGER NOT NULL);
-- 13/11 (pedido do dono): robô que treina toda noite (servidor/treino/treinar.mjs, robo-treino.yml; robo.js). robo_pesos: cada
-- versão que ganhou e confirmou (só a ativa mais nova vale nas mesas online); robo_treinos: o resultado de cada noite (só números).
CREATE TABLE IF NOT EXISTS robo_pesos (versao INTEGER PRIMARY KEY AUTOINCREMENT, pesos TEXT NOT NULL, ganho REAL, z REAL, pares INTEGER, em INTEGER NOT NULL, ativo INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS robo_treinos (em INTEGER PRIMARY KEY, mudou INTEGER NOT NULL, motivo TEXT, media REAL, z REAL, segundos INTEGER);
-- 13/11 (pedido do dono): Placar da Sexta (sexta.js): partidas, vitórias e galos nas mesas online das 20h às 23h de sexta
CREATE TABLE IF NOT EXISTS sexta_placar (dia TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, aparelho));
CREATE INDEX IF NOT EXISTS sexta_placar_dia ON sexta_placar (dia, vitorias);
-- 13/11 (pedido do dono): Duplas da Quarta (quarta.js). Cada dupla de parceiros (duas pessoas, na mesa com os amigos) na Quarta
CREATE TABLE IF NOT EXISTS quarta_duplas (dia TEXT NOT NULL, chave TEXT NOT NULL, a TEXT, b TEXT, nome_a TEXT, nome_b TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, chave));
CREATE INDEX IF NOT EXISTS quarta_duplas_dia ON quarta_duplas (dia, vitorias);
-- 17/11 (pedido do dono): Placar da Segunda (segunda.js). Segunda é de Lei, das 19h às 22h: partidas, vitórias e galos de
-- cada um nas mesas online, como o Placar da Sexta.
CREATE TABLE IF NOT EXISTS segunda_placar (dia TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, aparelho));
CREATE INDEX IF NOT EXISTS segunda_placar_dia ON segunda_placar (dia, vitorias);
-- 17/11 (pedido do dono): Sábado dos Torneios (sabado.js). Das 10h às 22h, pontos de cada um nas mesas online (vitória 3 +
-- o bônus do tema). O campeão (o sócio mais bem colocado) fica guardado em sabado_campeao (lider: o 1º, quando não é sócio).
CREATE TABLE IF NOT EXISTS sabado_placar (dia TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, carrocas INTEGER NOT NULL DEFAULT 0, pontos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, aparelho));
CREATE INDEX IF NOT EXISTS sabado_placar_dia ON sabado_placar (dia, pontos);
CREATE TABLE IF NOT EXISTS sabado_campeao (dia TEXT PRIMARY KEY, aparelho TEXT, nome TEXT, pontos INTEGER, lider TEXT, em INTEGER);

-- 24/11 (dono: "bastante destaque para os campeões"): o Hall da Fama. O Rei da Calçada de cada semana e o Campeão de cada
-- mês, guardados quando aparecem (a Copa fica em copa_premios e o sábado em sabado_campeao). 13 meses (faxina da Privacidade).
CREATE TABLE IF NOT EXISTS campeoes (tipo TEXT NOT NULL, periodo TEXT NOT NULL, aparelho TEXT, nome TEXT, av TEXT, pontos INTEGER, em INTEGER NOT NULL, PRIMARY KEY (tipo, periodo));

-- 25/11 (ideia de jogador, aprovada pelo dono): pedir para entrar numa Turma (30 dias) e quem foi tirado de uma Turma (13 meses)
CREATE TABLE IF NOT EXISTS turma_pedidos (id INTEGER PRIMARY KEY AUTOINCREMENT, turma TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, em INTEGER NOT NULL, estado TEXT NOT NULL DEFAULT 'aberto', decidido INTEGER);
CREATE INDEX IF NOT EXISTS turma_pedidos_ap ON turma_pedidos (aparelho, em);
CREATE INDEX IF NOT EXISTS turma_pedidos_t ON turma_pedidos (turma, estado);
CREATE TABLE IF NOT EXISTS turma_fora (turma TEXT NOT NULL, aparelho TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (turma, aparelho));
-- 25/11: Duelo entre sócios: os desafios (30 dias), quem não quer receber e o placar de cada dupla de sócios (a < b)
CREATE TABLE IF NOT EXISTS duelos (id INTEGER PRIMARY KEY AUTOINCREMENT, de TEXT NOT NULL, para TEXT NOT NULL, de_nome TEXT, mesa TEXT NOT NULL, frase INTEGER NOT NULL DEFAULT 0, em INTEGER NOT NULL, estado TEXT NOT NULL DEFAULT 'aberto', decidido INTEGER, partidas INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS duelos_para ON duelos (para, em);
CREATE INDEX IF NOT EXISTS duelos_de ON duelos (de, em);
CREATE INDEX IF NOT EXISTS duelos_mesa ON duelos (mesa, em);
CREATE TABLE IF NOT EXISTS duelo_off (aparelho TEXT PRIMARY KEY, em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS duelo_placar (a TEXT NOT NULL, b TEXT NOT NULL, va INTEGER NOT NULL DEFAULT 0, vb INTEGER NOT NULL DEFAULT 0, em INTEGER NOT NULL, PRIMARY KEY (a, b));

-- 26/11 (pedido do dono): vínculo de 7 dias entre dois aparelhos sem plano com apelidos iguais ou parecidos que já apareceram
-- na mesma internet no mesmo dia: dividem o limite grátis do dia em qualquer internet. Só os dois códigos (a < b) e quando.
CREATE TABLE IF NOT EXISTS vinculos (a TEXT NOT NULL, b TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (a, b));
CREATE INDEX IF NOT EXISTS vinculos_b ON vinculos (b);

-- 01/12 (pedido do dono): Placar do Intervalo (Intervalo da Facul, terça das 20h às 22h): por dia e aparelho, as partidas,
-- vitórias e galos das partidas online inteiras. Apagado depois de 13 meses (como os outros placares).
CREATE TABLE IF NOT EXISTS intervalo_placar (dia TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, aparelho));
CREATE INDEX IF NOT EXISTS intervalo_placar_dia ON intervalo_placar (dia, vitorias);
-- 16/12: Placar do Happy Hour (sexta, das 17h às 20h)
CREATE TABLE IF NOT EXISTS hh_placar (dia TEXT NOT NULL, aparelho TEXT NOT NULL, nome TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, aparelho));
CREATE INDEX IF NOT EXISTS hh_placar_dia ON hh_placar (dia, vitorias);
-- 01/12 (pedido do dono): as partidas da mesa rápida no Intervalo da Facul (terça, 20h às 22h), contadas à parte das do dia
-- (quem não é sócio tem 10 ali). Só o código do aparelho e quantas; apagado depois de 7 dias.
CREATE TABLE IF NOT EXISTS intervalo_uso (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- 09/12 (auditoria; aprovado pelo dono): mesa rápida: quantas vezes no dia o aparelho entrou depois da 1ª mão (a 1ª não gasta a partida grátis)
CREATE TABLE IF NOT EXISTS meio_uso (dia TEXT NOT NULL, aparelho TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, aparelho));
-- 01/12 (pedido do dono): o sexo marcado no perfil (m, f ou n = prefiro não dizer), só para os títulos no feminino (Rainha
-- da Calçada, Campeã do Mês). Só o código do aparelho e a letra; menor de 18 não manda.
CREATE TABLE IF NOT EXISTS perfil_sexo (aparelho TEXT PRIMARY KEY, sx TEXT NOT NULL, em INTEGER NOT NULL);
-- 01/01/2027 (pedido do dono): quando cada aparelho aceitou os Termos, e qual versão. Só de quem tem 18 anos ou mais; apagado depois de 5 anos
CREATE TABLE IF NOT EXISTS termos_aceite (aparelho TEXT NOT NULL, versao TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (aparelho, versao));
-- 01/12 (pedido do dono: controle rígido das assinaturas): a última conferência de cada assinatura no Asaas (situação, valor
-- da próxima cobrança, as que vão vencer e os alertas quando algo sai do prometido). Sem dados de cartão nem de pessoa.
CREATE TABLE IF NOT EXISTS assinaturas_auditoria (pedido TEXT PRIMARY KEY, em INTEGER NOT NULL, alertas TEXT NOT NULL DEFAULT '[]', asaas TEXT,
  valor_asaas REAL, proxima TEXT, proxima_valor REAL, esperado_prox REAL, pagas INTEGER, a_vencer TEXT);
-- 02/12 (dono: "avalie as frases de reação mais usadas e menos usadas"): quantas vezes cada frase pronta (o número dela) foi mandada
-- por pessoas nas mesas online, por dia. Sem quem mandou e sem a mesa. 90 dias.
CREATE TABLE IF NOT EXISTS reacao_uso (dia TEXT NOT NULL, k INTEGER NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, k));
-- 02/12 (dono: descobrir onde os novos param antes da primeira mão): o caminho de entrada, contado sem saber quem (por dia,
-- passo e jeito de abrir: navegador, app instalado ou dentro de outro app). Sem código do aparelho. 120 dias.
CREATE TABLE IF NOT EXISTS funil_uso (dia TEXT NOT NULL, passo TEXT NOT NULL, modo TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, passo, modo));
-- 03/12 (dono: reavaliar os 20 s da vez): quantas vezes o tempo acabou e o robô jogou por alguém, por dia (esgotou: conectado;
-- sem_conexao: caiu; troca: 3 seguidas e o robô assumiu a cadeira). Sem quem e sem a mesa. 120 dias.
CREATE TABLE IF NOT EXISTS tempo_uso (dia TEXT NOT NULL, k TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, k));
-- 16/12 (dono: "É rainha da calçada"): os avisos já guardados na caixa do app com "X é o Rei da Calçada!" passam para
-- "a Rainha" quando a campeã daquela semana marcou Feminino no perfil (sem nomes aqui: confere pela tabela dos campeões)
UPDATE caixa SET titulo = SUBSTR(titulo, 1, LENGTH(titulo) - LENGTH(' é o Rei da Calçada!')) || ' é a Rainha da Calçada!'
  WHERE chave LIKE 'ev:%:rei' AND titulo LIKE '% é o Rei da Calçada!'
  AND EXISTS (SELECT 1 FROM campeoes c JOIN perfil_sexo s ON s.aparelho = c.aparelho AND s.sx = 'f' WHERE c.tipo = 'semana' AND c.nome || ' é o Rei da Calçada!' = caixa.titulo);
-- 21/12 (dono): presente de fim de ano (7 dias de sócio), quem deu e o "até" de antes; e os convites de cada pessoa (ver src/natal.js)
CREATE TABLE IF NOT EXISTS natal_presente (aparelho TEXT PRIMARY KEY, via TEXT NOT NULL, padrinho TEXT, padrinho_nome TEXT, ate_antes INTEGER, ate INTEGER NOT NULL, em INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS natal_presente_pad ON natal_presente (padrinho);
CREATE TABLE IF NOT EXISTS natal_convite (codigo TEXT PRIMARY KEY, aparelho TEXT NOT NULL UNIQUE, nome TEXT, tipo TEXT NOT NULL, em INTEGER NOT NULL);
-- 21/12 (auditoria: "o sino diz 30 segundos e o botão mostra 45"; "10 partidas no Intervalo"): as dicas já guardadas no sino com o número antigo
UPDATE caixa SET texto = replace(texto, 'Quem não tocar em 30 segundos', 'Quem não tocar em 45 segundos') WHERE texto LIKE '%Quem não tocar em 30 segundos%';
UPDATE caixa SET texto = replace(texto, 'ganha 10 partidas à parte', 'ganha 5 partidas à parte') WHERE texto LIKE '%ganha 10 partidas à parte%';
-- 22/12 (conferência dos sócios): quem pagou cada pedido no Asaas (o número do cliente e um resumo do CPF; o CPF nunca é
-- guardado), para contar sócios por pessoa e não por código; os apelidos que cada aparelho já usou; e o registro de
-- quando um pagamento novo trouxe o código antigo da mesma pessoa para o aparelho novo
CREATE TABLE IF NOT EXISTS pagadores (pedido TEXT PRIMARY KEY, cliente TEXT, pessoa TEXT, em INTEGER NOT NULL, tentou INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS pagadores_pessoa ON pagadores (pessoa);
CREATE TABLE IF NOT EXISTS apelidos_hist (aparelho TEXT NOT NULL, nome TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (aparelho, nome));
CREATE TABLE IF NOT EXISTS codigos_unidos (codigo TEXT NOT NULL, de TEXT NOT NULL, para TEXT NOT NULL, codigo_novo TEXT, pedido TEXT, em INTEGER NOT NULL);
INSERT OR IGNORE INTO apelidos_hist (aparelho, nome, em) SELECT aparelho, nome, em FROM jogadores_nome WHERE nome IS NOT NULL AND nome <> '';
-- 21/12 (dono): a Quinta das Duplas nova (na mesa rápida, sem fila): as duplas de gente com mais vitórias juntas na noite
CREATE TABLE IF NOT EXISTS quinta_duplas (dia TEXT NOT NULL, chave TEXT NOT NULL, a TEXT, b TEXT, nome_a TEXT, nome_b TEXT, partidas INTEGER NOT NULL DEFAULT 0, vitorias INTEGER NOT NULL DEFAULT 0, reais INTEGER NOT NULL DEFAULT 0, galos INTEGER NOT NULL DEFAULT 0, em INTEGER, PRIMARY KEY (dia, chave));
-- 22/12 (dono): a cópia do progresso vale para todo mundo com 18 anos ou mais; o código de quem não é sócio, para trocar de celular
CREATE TABLE IF NOT EXISTS progresso_codigos (codigo TEXT PRIMARY KEY, aparelho TEXT NOT NULL UNIQUE, em INTEGER NOT NULL);

-- 23/12 (dono: "somente o social no jogo"): a rede de jogadores (rede.js). rede_gente: quem jogou online (a chave pública e o que o
-- cartão mostra); rede_encontros: quantas partidas cada dois jogaram juntos e um contra o outro (a < b); rede_amigos: os dois
-- tocaram em Adicionar; rede_pedidos: falta o outro; rede_chamados: chamado para a mesa (10 minutos) e recado pronto (3 dias)
CREATE TABLE IF NOT EXISTS rede_gente (aparelho TEXT PRIMARY KEY, k TEXT NOT NULL UNIQUE, nome TEXT, av TEXT, nv INTEGER, em INTEGER NOT NULL, cartao TEXT);
CREATE TABLE IF NOT EXISTS rede_encontros (a TEXT NOT NULL, b TEXT NOT NULL, juntos INTEGER NOT NULL DEFAULT 0, juntos_v INTEGER NOT NULL DEFAULT 0, va INTEGER NOT NULL DEFAULT 0, vb INTEGER NOT NULL DEFAULT 0, em INTEGER NOT NULL, PRIMARY KEY (a, b));
CREATE INDEX IF NOT EXISTS rede_encontros_b ON rede_encontros (b);
CREATE INDEX IF NOT EXISTS rede_encontros_em ON rede_encontros (em);
CREATE TABLE IF NOT EXISTS rede_amigos (a TEXT NOT NULL, b TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (a, b));
CREATE INDEX IF NOT EXISTS rede_amigos_b ON rede_amigos (b);
CREATE TABLE IF NOT EXISTS rede_pedidos (de TEXT NOT NULL, para TEXT NOT NULL, em INTEGER NOT NULL, estado TEXT NOT NULL DEFAULT 'aberto', PRIMARY KEY (de, para));
CREATE INDEX IF NOT EXISTS rede_pedidos_para ON rede_pedidos (para, estado);
CREATE TABLE IF NOT EXISTS rede_chamados (id INTEGER PRIMARY KEY AUTOINCREMENT, de TEXT NOT NULL, para TEXT NOT NULL, tipo TEXT NOT NULL, mesa TEXT, frase INTEGER, em INTEGER NOT NULL, estado TEXT NOT NULL DEFAULT 'aberto');
CREATE INDEX IF NOT EXISTS rede_chamados_para ON rede_chamados (para, estado, em);
CREATE INDEX IF NOT EXISTS rede_chamados_de ON rede_chamados (de, em);
CREATE TABLE IF NOT EXISTS rede_bloq (de TEXT NOT NULL, para TEXT NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (de, para));
CREATE INDEX IF NOT EXISTS rede_bloq_para ON rede_bloq (para);   -- 24/12: quem não pode cair na mesma mesa rápida
CREATE TABLE IF NOT EXISTS rede_off (aparelho TEXT PRIMARY KEY, em INTEGER NOT NULL);

-- 23/12 (dono: "ver essas amizades se formando"): quantas vezes cada coisa da rede aconteceu no dia. Só a conta, sem quem. As linhas de
-- 23/12 nascem do que já estava guardado (a 1ª parte entrou no ar às 14h28)
CREATE TABLE IF NOT EXISTS rede_dia (dia TEXT NOT NULL, tipo TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, tipo));
INSERT OR IGNORE INTO rede_dia (dia, tipo, n) SELECT '2026-12-23', 'pedido', (SELECT COUNT(*) FROM rede_pedidos) + (SELECT COUNT(*) FROM rede_amigos);
INSERT OR IGNORE INTO rede_dia (dia, tipo, n) SELECT '2026-12-23', 'amizade', COUNT(*) FROM rede_amigos;
INSERT OR IGNORE INTO rede_dia (dia, tipo, n) SELECT '2026-12-23', 'chamado', COUNT(*) FROM rede_chamados WHERE tipo = 'mesa';
INSERT OR IGNORE INTO rede_dia (dia, tipo, n) SELECT '2026-12-23', 'entrou', COUNT(*) FROM rede_chamados WHERE tipo = 'mesa' AND estado = 'aceito';
INSERT OR IGNORE INTO rede_dia (dia, tipo, n) SELECT '2026-12-23', 'recado', COUNT(*) FROM rede_chamados WHERE tipo = 'recado';
-- 25/12: falhas do servidor por hora (de Manaus) e pedido, só o caminho e a mensagem do erro; 30 dias (falhas.js)
CREATE TABLE IF NOT EXISTS falhas (hora TEXT NOT NULL, rota TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, erro TEXT, PRIMARY KEY (hora, rota));
-- 30/12: Desafio Carnaval (11/01 a 28/02/2027, carnaval.js). Um sorteio por linha; os confrontos da semana (b vazio = folga; vale = quantas
-- pessoas de cada lado contam; vez = dia do sorteio, 0 = segunda); as vitórias que valeram ponto por dia e pessoa; e a campeã
CREATE TABLE IF NOT EXISTS carnaval_sem (edicao INTEGER NOT NULL, semana INTEGER NOT NULL, vez INTEGER NOT NULL, em INTEGER NOT NULL, PRIMARY KEY (edicao, semana, vez));
CREATE TABLE IF NOT EXISTS carnaval_conf (edicao INTEGER NOT NULL, semana INTEGER NOT NULL, a TEXT NOT NULL, b TEXT, vale INTEGER NOT NULL, vez INTEGER NOT NULL DEFAULT 0, pa INTEGER NOT NULL DEFAULT 0, pb INTEGER NOT NULL DEFAULT 0, venceu TEXT, fechado INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (edicao, semana, a));
CREATE TABLE IF NOT EXISTS carnaval_vit (dia TEXT NOT NULL, aparelho TEXT NOT NULL, turma TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, em INTEGER NOT NULL, PRIMARY KEY (dia, aparelho, turma));
CREATE INDEX IF NOT EXISTS carnaval_vit_turma ON carnaval_vit (turma, dia);
CREATE TABLE IF NOT EXISTS carnaval_campea (edicao INTEGER PRIMARY KEY, turma TEXT, venceu INTEGER, pontos INTEGER, em INTEGER);

-- 30/12 (dono): "Quero um parceiro", na tela Jogar em dupla: quem pediu para aparecer, por até 10 minutos. visto: a última vez que o app dela perguntou
CREATE TABLE IF NOT EXISTS rede_parceiro (aparelho TEXT PRIMARY KEY, em INTEGER NOT NULL, ate INTEGER NOT NULL, visto INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS rede_parceiro_ate ON rede_parceiro (ate);

-- 30/12 (dono): ajuste do fim do presente de Natal de quem tinha passe: até 23h59 do mesmo dia, como todos os outros (só aumenta)
UPDATE planos SET ate = ((CAST(ate AS INTEGER) - 14400000) / 86400000 + 1) * 86400000 + 14399999 WHERE EXISTS (SELECT 1 FROM natal_presente n WHERE n.aparelho = planos.aparelho AND n.via = 'passe' AND n.ate = planos.ate) AND ate > CAST(strftime('%s', 'now') AS INTEGER) * 1000;
UPDATE natal_presente SET ate = ((CAST(ate AS INTEGER) - 14400000) / 86400000 + 1) * 86400000 + 14399999 WHERE via = 'passe' AND EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = natal_presente.aparelho AND p.ate = ((CAST(natal_presente.ate AS INTEGER) - 14400000) / 86400000 + 1) * 86400000 + 14399999);

-- 31/12 (dono): Traga um amigo (amigo.js). O convite de cada pessoa; e quem chegou por ele (via: link ou mesa), quando virou sócio de 1 mês
-- ou mais (pago_em), os dias que os dois ganharam, o que o app já mostrou a cada um e se a compra foi devolvida (desfeito)
CREATE TABLE IF NOT EXISTS amigo_convite (codigo TEXT PRIMARY KEY, aparelho TEXT NOT NULL UNIQUE, nome TEXT, em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS amigo_chegou (aparelho TEXT PRIMARY KEY, padrinho TEXT NOT NULL, via TEXT NOT NULL, em INTEGER NOT NULL, pago_em INTEGER, pedido TEXT,
  dias INTEGER NOT NULL DEFAULT 0, guardado INTEGER NOT NULL DEFAULT 0, visto_amigo INTEGER NOT NULL DEFAULT 0, visto_padrinho INTEGER NOT NULL DEFAULT 0, desfeito INTEGER);
CREATE INDEX IF NOT EXISTS amigo_chegou_pad ON amigo_chegou (padrinho);
CREATE INDEX IF NOT EXISTS amigo_chegou_ped ON amigo_chegou (pedido);
CREATE INDEX IF NOT EXISTS convites_anf ON convites (anfitriao);
