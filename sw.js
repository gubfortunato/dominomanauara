// Dominó Manauara: guarda o jogo no celular para abrir rápido e funcionar sem internet.
// Ao publicar uma versão nova, troque o número abaixo para os celulares baixarem tudo de novo.
const CACHE = 'dominomanauara-3.65.15-d5a823a6';
const FILES = [
  './',
  './index.html',
  './manifest.webmanifest',
  './privacidade.html',
  './termos.html',
  './fonts/alfa-slab-one.woff',
  './fonts/figtree.woff',
  './icons/icon-192-v4.png',
  './icons/icon-512-v4.png',
  './icons/apple-touch-icon-v4.png',
  './icons/badge-96.png'
];

// 16/12 (fluidez): as ilustrações (mesas, medalhas, taças, Natal) saíram do index.html e ficam em arte/. O nome do arquivo
// muda quando a imagem muda, então elas ficam guardadas numa caixa própria que passa de uma versão para outra (não baixa de novo)
const ARTE = 'dmz-arte-1';
const ARTE_FILES = [
  './arte/m-ruagastro-25a1842b48.webp',
  './arte/ab-p0-0b6637b4.webp', './arte/ab-p1-9e2f7a3a.webp', './arte/ab-p2-6eb8e001.webp', './arte/ab-p3-8860f042.webp', './arte/ab-p4-5a644bf4.webp', './arte/ab-mesa-74f45022.webp',   // 01/01/2027: a abertura
  './arte/m-floresta-41ed5eb222.webp',
  './arte/m-solimoes-1bd55473d2.webp',
  './arte/m-pontedeferro-8ad8d425c3.webp',
  './arte/m-papagaio-8af3502931.webp',
  './arte/m-jiujitsu-3004eb5817.webp',
  './arte/i-81a9f6c558.webp',
  './arte/i-e053f2dc16.webp', './arte/i-aa9550ea35.webp',
  './arte/i-bc7dda0067.webp',
  './arte/i-4885894f20.webp',
  './arte/i-0d9bb1da13.webp',
  './arte/i-8dbe1c95aa.webp',
  './arte/i-f4250781e9.webp',
  './arte/i-aee1ee1651.webp',
  './arte/i-b78967f9db.webp',
  './arte/i-3830a9ef07.webp',
  './arte/i-c486eb1a1b.webp',
  './arte/i-bba3ab7714.webp',
  './arte/i-90d4d056d0.webp',
  './arte/m-boteco-8dbb12eb39.webp',
  './arte/m-plastico-3e9a4f3f1f.webp',
  './arte/m-mesadebar-16cb5e39cb.webp',
  './arte/m-muiracatiara-26415679a2.webp',
  './arte/m-calcadabairro-a9f0d79a64.webp',
  './arte/m-preguica-6a8e5643be.webp',
  './arte/av-s-palco-cd9763d6.webp',
  './arte/av-s-palafitas-299ef256.webp',
  './arte/av-s-arena-6e38c399.webp',
  './arte/av-s-musa-929fc196.webp',
  './arte/av-s-manaos-89f269cb.webp',
  './arte/av-s-skylinenoite-d2356988.webp',
  './arte/av-s-palacio-4a099e4c.webp',
  './arte/av-s-praca-bc17f566.webp',
  './arte/av-s-barco-72ff0349.webp',
  './arte/av-s-centro-8640f96b.webp',
  './arte/av-s-relogio-22adc37c.webp',
  './arte/av-s-catedral-bbc8506c.webp',
  './arte/av-s-anavilhanas-e790150b.webp',
  './arte/av-s-cachoeira-2db5f65e.webp',
  './arte/av-s-palacete-c45f97fa.webp',
  './arte/m-amazonas-736ca3b1df.webp',
  './arte/cq-galo1-e3958d33.webp',
  './arte/cq-vit5-3eca93bf.webp',
  './arte/cq-jogo3-0f8005d1.webp',
  './arte/cq-jogo5-7b63cbb4.webp',
  './arte/cq-bat10-922ce2df.webp',
  './arte/cq-vit10-e3d2b6bc.webp',
  './arte/cq-galo5-b8d3d98c.webp',
  './arte/cq-par25-993e099e.webp',
  './arte/cq-mis3-c8b31b0d.webp',
  './arte/cq-galo10-884ae060.webp',
  './arte/cq-vit25-68796e5c.webp',
  './arte/cq-jogo10-4292ec40.webp',
  './arte/cq-bat50-233788a8.webp',
  './arte/cq-vit50-dcb24761.webp',
  './arte/cq-par100-0032a610.webp',
  './arte/cq-mao300-fa0b35ac.webp',
  './arte/cq-mis7-401cf7b0.webp',
  './arte/cq-mis15-ed316072.webp',
  './arte/cq-boemio-54a2fa9d.webp',
  './arte/cq-copa357-af17de53.webp',
  './arte/cq-vit100-64c85df5.webp',
  './arte/cq-galo25-563f4d81.webp',
  './arte/cq-mesa15-bd278ed0.webp',
  './arte/cq-sem6-890938ae.webp',
  './arte/cq-dup10-6f13d6da.webp',
  './arte/cq-vit250-901a4de2.webp',
  './arte/cq-par500-1e6ea7cd.webp',
  './arte/cq-bat250-ec1043ee.webp',
  './arte/cq-galo50-2b4813a4.webp',
  './arte/cq-mis30-fbd00b57.webp',
  './arte/taca-pedra1-4cbe6128.webp',
  './arte/taca-pedra2-0f02767a.webp',
  './arte/taca-pedra3-32c2713b.webp',
  './arte/taca-teatro1-b2854613.webp',
  './arte/taca-teatro2-f21aa0e7.webp',
  './arte/taca-teatro3-7c3131bc.webp',
  './arte/taca-batida1-09032cce.webp',
  './arte/taca-batida2-a6427ed1.webp',
  './arte/taca-batida3-1e7c579a.webp',
  './arte/taca-galo1-8508ce6b.webp',
  './arte/taca-galo2-c884cf3a.webp',
  './arte/taca-galo3-09630587.webp',
  './arte/av-tacaca-7ffbe779.webp',
  './arte/av-tapioca-1a453416.webp',
  './arte/av-xcaboquinho-50e3583e.webp',
  './arte/av-cupuacu-71e1b53d.webp',
  './arte/av-tambaqui-646bda61.webp',
  './arte/av-jaraqui-a2787f93.webp',
  './arte/av-kikao-9190b06f.webp',
  './arte/av-pirarucu-4cd42fb7.webp',
  './arte/av-guarana-8fd92047.webp',
  './arte/av-tapereba-9677ce20.webp',
  './arte/av-acaicuia-3d11314e.webp',
  './arte/av-sorvete-1c405360.webp',
  './arte/av-trofeu-4e6be919.webp',
  './arte/av-arara-1b73be96.webp',
  './arte/av-violao-5edbe7c1.webp',
  './arte/av-bolo-f222fdbb.webp',
  './arte/av-bodo-7e75012f.webp',
  './arte/av-ovinha-107d6dec.webp',
  './arte/av-pedra-b9a9d9f9.webp',
  './arte/av-f-floresta-fc716ff9.webp',
  './arte/av-f-teatro-0aa207b4.webp',
  './arte/av-f-ponte-3f68c022.webp',
  './arte/av-f-pontanegra-91fb4d36.webp',
  './arte/av-f-mercado-dcf5ee58.webp',
  './arte/av-f-porto-ac7bf74e.webp',
  './arte/av-f-encontro-68c7611c.webp',
  './arte/av-f-passeio-66f54af4.webp',
  './arte/av-f-regia-79e0c100.webp',
  './arte/av-f-igapo-2d159ef9.webp',
  './arte/av-f-flutuante-567cb13e.webp',
  './arte/av-f-noite-c23aceff.webp',
  './arte/av-araraazul-fb2b729f.webp',
  './arte/av-tucano-14025e5d.webp',
  './arte/av-sauim-ccb780e4.webp',
  './arte/av-paneiro-0fd054d7.webp',
  './arte/av-remo-55828c36.webp',
  './arte/av-leque-8da5371f.webp',
  './arte/av-chapeu-f49959c4.webp',
  './arte/av-brincoE-4bd2fbc2.webp',
  './arte/av-brincoD-989ac181.webp',
  './arte/derrota-pedras.webp',
  './arte/taca-vitoria.webp',
  './arte/pedras-botao-7a88ef7e29.webp',
  './arte/m-sumauma-23501c7a3f.webp',
  './arte/m-manaos-3f5ccec95c.webp',
  './arte/m-palafitas-b9a31609fd.webp',
  './arte/m-anavilhanas-3433dd9954.webp',
  './arte/m-palco-d23d8dbb88.webp',
  './arte/e-coroa.webp',
  './arte/e-festa-ab0cb452.webp',
  './arte/e-trofeu.webp',
  './arte/e-ouro.webp',
  './arte/e-prata.webp',
  './arte/e-bronze.webp',
  './arte/e-espadas.webp',
  './arte/e-presente.webp',
  './arte/e-lampada.webp',
  './arte/e-balao.webp',
  './arte/e-sino.webp',
  './arte/e-sino-off.webp',
  './arte/e-alvo.webp',
  './arte/e-estrela.webp',
  './arte/e-cronometro.webp',
  './arte/e-sinal.webp',
  './arte/e-atualizar.webp',
  './arte/e-cadeira.webp',
  './arte/e-mao.webp',
  './arte/e-pessoas.webp',
  './arte/e-megafone.webp',
  './arte/e-nota.webp',
  './arte/e-microfone.webp',
  './arte/e-vassoura.webp',
  './arte/e-alivio.webp',
  './arte/e-caderno.webp',
  './arte/e-aperto.webp',
  './arte/e-amei.webp',
  './arte/e-sorriso.webp',
  './arte/e-neutro.webp',
  './arte/e-triste.webp',
  './arte/e-tacaca.webp',
  './arte/e-tapioca.webp',
  './arte/e-xcaboquinho.webp',
  './arte/e-cupuacu.webp',
  './arte/e-tambaqui.webp',
  './arte/e-jaraqui.webp',
  './arte/e-pirarucu.webp',
  './arte/e-bodo.webp',
  './arte/e-kikao.webp',
  './arte/e-guarana.webp',
  './arte/e-tapereba.webp',
  './arte/e-acaicuia.webp',
  './arte/e-sorvete.webp',
  './arte/e-arara.webp',
  './arte/e-violao.webp',
  './arte/e-bolo.webp',
  './arte/e-despertador.webp',
  './arte/e-cadeado.webp',
  './arte/e-sabado.webp',
  './arte/e-passeio.webp',
  './arte/i-0f0bcd9741.webp',
  './arte/i-145e8e67c5.webp',
  './arte/i-156e57a5bf.webp',
  './arte/rara-zerou-4f727cbe.webp',
  './arte/i-2a3b95a453.webp',
  './arte/i-2f9b6a777d.webp',
  './arte/rara-virada-f7fe6831.webp',
  './arte/i-6094b6804f.webp',
  './arte/i-7259cc4fde.webp',
  './arte/i-81b88cecd4.webp',
  './arte/i-840d609fd9.webp',
  './arte/i-8700745815.webp',
  './arte/i-8a3559758c.webp',
  './arte/i-8aac7e0c2e.webp',
  './arte/i-8c46f5ebe8.webp',
  './arte/i-8c67bd7eca.webp',
  './arte/rara-invicto-185d04be.webp',
  './arte/rara-tresbat-f44d5d32.webp',
  './arte/i-be80863fbb.webp',
  './arte/i-c1f99cd779.webp',
  './arte/i-cbed67a51f.webp',
  './arte/i-dad1301a93.webp',
  './arte/rara-carroca-b6066902.webp',
  './arte/rara-carroca-bronze-a0df5e99.webp',
  './arte/rara-zerou-bronze-8e7add24.webp',
  './arte/rara-virada-bronze-86d23b98.webp',
  './arte/rara-invicto-bronze-389dbafb.webp',
  './arte/rara-tresbat-bronze-be6947bd.webp',
  './arte/rara-carroca-ouro-8398bf8e.webp',
  './arte/rara-zerou-ouro-9e605b46.webp',
  './arte/rara-virada-ouro-b2eba73b.webp',
  './arte/rara-invicto-ouro-a9a049b6.webp',
  './arte/rara-tresbat-ouro-308f67ac.webp',
  './arte/i-f5a2fe2ce8.webp',
  './arte/i-fa4273ff67.webp',
  './arte/m-alfandega-b1a8065081.webp',
  './arte/m-arara-c33f203b36.webp',
  './arte/m-araraazul-bcd36ff7ed.webp',
  './arte/m-arena-d6f7a8e810.webp',
  './arte/m-aruma-533c7c530c.webp',
  './arte/m-barco-b7d4b7bd47.webp',
  './arte/m-beiradao-13f406dede.webp',
  './arte/m-boto-5d06e5ce2f.webp',
  './arte/m-cachoeira-c2882a1f58.webp',
  './arte/m-calcadao-f64646018e.webp',
  './arte/m-catedral-ac31801b2a.webp',
  './arte/m-centro-7d987cfac1.webp',
  './arte/m-chamine-3c5007e7fe.webp',
  './arte/m-cuias-ee0cf0c34e.webp',
  './arte/m-cupuacu-5cc1c742b5.webp',
  './arte/m-encontro-95611847b3.webp',
  './arte/m-flutuantes-8540438ebe.webp',
  './arte/m-guarana-79110b6713.webp',
  './arte/m-igreja-fbea3fc7d9.webp',
  './arte/m-justica-1e77d290d2.webp',
  './arte/m-mercado-ca88b779c5.webp',
  './arte/m-metropole-b4fdd292bf.webp',
  './arte/m-musa-1a3956f858.webp',
  './arte/m-natal-1e95b39e50.webp',
  './arte/m-onca-780322e197.webp',
  './arte/m-palacete-0cc705616a.webp',
  './arte/m-palacio-fea0890bc3.webp',
  './arte/m-peixeboi-56c8b36ff4.webp',
  './arte/m-pirarucu-b9b8ed4d58.webp',
  './arte/m-pontanegra-accbcf5f72.webp',
  './arte/m-ponte-ddfa685fce.webp',
  './arte/m-pordosol-b2bc244058.webp',
  './arte/m-pupunha-772edbf87f.webp',
  './arte/m-relogio-9c0fad1a86.webp',
  './arte/m-reveillon-ba4ab778eb.webp',
  './arte/m-campeao-e7ad84e95b.webp',
  './arte/m-confraria-e343f5de63.webp',
  './arte/m-rionegro-241ee52abb.webp',
  './arte/m-sauim-fc6382e06f.webp',
  './arte/m-skylinenoite-7bf6251d7b.webp',
  './arte/m-tacaca-0310f9052e.webp',
  './arte/m-tambaqui-7cc21a7661.webp',
  './arte/m-teatro-a3e1e680ae.webp',
  './arte/m-tucano-c69d66c6b8.webp',
  './arte/m-tucuma-bde86a773a.webp',
  './arte/m-tucunare-1a17bab138.webp',
  './arte/m-vitoria-b4ccb96c94.webp'
];
function guardarArte() {
  return caches.open(ARTE).then(async c => {
    const falta = [];
    for (const u of ARTE_FILES) if (!(await c.match(u))) falta.push(u);
    // de 6 em 6, e sem travar a instalação se alguma falhar (ela vem depois, quando aparecer na tela)
    for (let i = 0; i < falta.length; i += 6) await Promise.all(falta.slice(i, i + 6).map(u => c.add(u).catch(() => {})));
  }).catch(() => {});
}

self.addEventListener('install', e => {
  // cache: 'reload' busca direto no servidor, sem pegar cópia velha guardada pelo navegador
  e.waitUntil(Promise.all([caches.open(CACHE).then(c => c.addAll(FILES.map(u => new Request(u, { cache: 'reload' })))), guardarArte()]).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE && k !== ARTE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function putInCache(req, res) {
  if (res && res.ok && res.type === 'basic') {
    const copy = res.clone();
    caches.open(CACHE).then(c => c.put(req, copy));
  }
  return res;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  // versao.txt: sempre direto do servidor, nunca guardado (é como o app descobre que tem versão nova)
  if (new URL(req.url).pathname.endsWith('/versao.txt')) return;
  if (new URL(req.url).pathname.includes('/videos/')) return;   // 22/12: o iPhone pede o vídeo em pedaços: vai direto, sem guardar

  if (req.mode === 'navigate') {
    // Página: tenta a internet primeiro (pega a versão nova); com internet ruim ou sem internet, usa a guardada.
    e.respondWith((async () => {
      const cached = await caches.match(req, { ignoreSearch: true }) || await caches.match('./index.html');
      // 'no-cache': sempre confere com o servidor se a página mudou (rápido quando não mudou)
      // 23/12: o app pediu esta versão (?v=) e ela já está guardada inteira aqui: abre na hora, sem esperar a internet
      if (CACHE === 'dominomanauara-' + new URL(req.url).searchParams.get('v')) { const nova = await (await caches.open(CACHE)).match('./index.html'); if (nova) return nova; }
      const net = fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' }).then(res => putInCache(req, res));
      if (!cached) return net;
      net.catch(() => {});
      // 3.47.1: quando o app pede a versão nova (?v=), espera a internet bem mais antes de usar a cópia guardada (velha)
      const espera = new URL(req.url).searchParams.has('v') ? 15000 : 3500;
      const slow = new Promise(r => setTimeout(() => r(cached), espera));
      try { return await Promise.race([net, slow]); } catch (err) { return cached; }
    })());
    return;
  }

  // as ilustrações (arte/): da caixa própria, que não é apagada a cada versão
  if (new URL(req.url).pathname.includes('/arte/')) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => { if (res && res.ok && res.type === 'basic') { const copy = res.clone(); caches.open(ARTE).then(c => c.put(req, copy)); } return res; })));
    return;
  }
  // Fontes, ícones e o resto: o que já está guardado abre na hora.
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => putInCache(req, res))));
});

// Lembretes para jogar: mostra a notificação que o servidor mandou.
self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (err) { d = { texto: e.data ? e.data.text() : '' }; }
  // 3.41: no Android, uma notificação com a mesma etiqueta trocava a anterior sem tocar nem vibrar (parecia que não chegou):
  // agora cada uma toca de novo (renotify), vibra e usa o ícone branco da barra de status. E fica guardada no celular para a
  // área de notificações do app (caixa), com o número para não repetir a mesma mensagem.
  const titulo = d.titulo || 'Dominó Manauara', texto = d.texto || 'A mesa tá montada e a turma tá te esperando.';
  const guardar = caches.open('dmz-caixa').then(c => c.put('./__caixa/' + (d.id || Date.now()), new Response(JSON.stringify({ id: d.id || null, titulo, texto, url: d.url || './', em: Date.now() }), { headers: { 'content-type': 'application/json' } }))).catch(() => {});
  e.waitUntil(Promise.all([guardar, self.registration.showNotification(titulo, {
    body: texto,
    icon: './icons/icon-192-v4.png',
    badge: './icons/badge-96.png',
    tag: d.tag || 'dominomanauara',
    renotify: true,
    vibrate: [120, 60, 120],
    data: { url: d.url || './' }
  }), self.clients.matchAll({ type: 'window' }).then(l => l.forEach(c => { try { c.postMessage({ tipo: 'caixa' }); } catch (err) {} }))]));
});
// Tocou na notificação: abre o jogo (ou traz para a frente se já estiver aberto).
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const alvo = new URL((e.notification.data && e.notification.data.url) || './', self.registration.scope);
  alvo.searchParams.set('origem', 'lembrete');
  e.waitUntil((async () => {
    const abertas = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    // 3.37.2: com o app aberto, traz para a frente e manda ir ao lugar do aviso (Rei da Calçada, Turma, renovar o apoio)
    for (const c of abertas) { if ('focus' in c) { await c.focus(); try { c.postMessage({ tipo: 'abrir', url: alvo.href }); } catch (err) {} return; } }
    await self.clients.openWindow(alvo.href);
  })());
});
