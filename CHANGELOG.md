# Histórico da marca

## 0.8.9 — 2026-12-26
- Voz reserva: a gravação de Lierson continua sendo o padrão; a voz gerada dele só entra quando ele não puder gravar, com aprovação em cada vídeo.

## 0.8.8 — 2026-12-25
- Cartaz (`full` em `frame`): foto de ponta a ponta com letra grande por cima. Vira o padrão; a moldura pequena fica para comparar imagens.
- `bar` em `source`: fonte de estudo legível sobre foto.

## 0.8.7 — 2026-12-25
- Ritmo em camadas: voz, som, imagem e texto ao mesmo tempo, sem buraco entre as frases. Substitui a regra da vírgula sonora só no silêncio.
- A ficha de receita não abre mais pausa na narração e pode ficar 1,4 segundo na tela.

## 0.8.6 — 2026-12-25
- Vírgula sonora: som ou meme curto na pausa entre as frases, em todo vídeo com fala.

## 0.8.5 — 2026-12-25
- Ficha de receita (`ficha`): nome, foto, ingredientes e passos, parada na tela para pausar e tirar print.
- `after`: o elemento entra quando a palavra termina.

## 0.8.4 — 2026-12-25
- A capa de vídeo precisa se explicar sozinha: assunto, provocação e recompensa, com teste de um segundo.

## 0.8.3 — 2026-12-25
- Todo vídeo ganha uma capa própria, de impacto, dentro do KV.
- A composição e a escala mudam a cada capa, para o feed não ficar igual.

## 0.8.2 — 2026-12-25
- Midjourney, recorte e montagem viram o caminho padrão para assets, inserts e montagens. O agente opera o Chrome.
- Montagem em stop motion para peças recortadas.

## 0.8.1 — 2026-12-25
- Ilustração em brutalismo + Bauhaus, gerada no Midjourney (`bauhaus` e `pecas`), recortada e montada aqui (`scripts/recorte.py`).
- Proibido desenhar ilustração em código.

## 0.8.0 — 2026-12-25
- Molduras do KV (`frame`) para foto, meme e vídeo: passe-partout, etiqueta e entrada fluida.
- Pontos numerados (`points`) e fonte na tela (`source`).
- Reel que nasce de carrossel fica completo: tese, definição, exemplos reais, prova conferida e teste prático.
- Boca mais calma e personagem menor durante o conteúdo.

## 0.7.1 — 2026-12-25
- Todo vídeo com fala termina com legenda na tela. É a última etapa da edição e virou padrão.
- Em imagem filmada, a legenda não leva tarja. Em motion, continua a tarja do template.
- Todo vídeo enviado para aprovação leva junto o texto da narração, com a hora de cada frase, para Lierson gravar.

## 0.7.0 — 2026-12-25
- Motor de Reel narrado (`scripts/reel.py`): storyboard por palavra falada, personagem com emoções e reações, legendas, inserts e b-roll em vídeo.
- Fala em português (`scripts/lipsync.py`) com a voz real de Lierson, sem serviço pago.
- Toda fala tem imagem que a ilustra. Cor e preto e branco se equilibram e todo vídeo tem movimento de verdade. O gerador recusa o que fugir disso.
- Humor da marca: sarcástico, malandro, anos 90 e sábio.
- Busca, fila e ficha de inserts (`scripts/inserts.py`).

## 0.6.1 — 2026-12-25
- Calendário 2027 com motions, fila de gravação, roteiros de janeiro e testes A/B referenciado no KV.
- Fluxo editorial, métricas reais e promoção aprovada de Reels de teste.

## 0.6.0 — 2026-12-25
- Midjourney: presets de prompts, fluxo manual pelo Chrome e conexão autorizada opcional.
- Personagem Lierson obrigatório em motion com off; 135 sprites do acervo oficial, catálogo e extrator.
- Fluxo carrossel → Reel com voz original, HyperFrames e FFmpeg; RMS apenas prévia, visemas revisados para final.
- Exceção cromática para o personagem oficial colorido.

## 0.5.5 — 2026-12-24
- Stories e Reels aceitam `cta`: a chamada da aula, à esquerda, com a direita livre para a figurinha de link do Instagram.

## 0.5.4 — 2026-12-24
- A comida da foto é a comida do texto. Sem ela no acervo, busca-se foto real em banco de imagens. Foto de banco pago não entra no repositório.
- Foto de comida pode ser em cor (`color`), alternando com preto e branco. O QA reprova duas seguidas.

## 0.5.3 — 2026-12-24
- O topo de toda peça leva `lierson.com.br` ao lado do `@lierson`. O QA reprova a peça sem o endereço.

## 0.5.2 — 2026-12-24
- Instalação em um passo: `scripts/setup.py` prepara o computador, instala a skill e encontra as fotos no Drive.
- A skill funciona de qualquer pasta e baixa o KV do GitHub quando ele não está no computador.
- Prompt de instalação para o designer em `docs/prompt-designer.md`.

## 0.5.1 — 2026-12-24
- Crédito oficial: `CHEF, DIREÇÃO CRIATIVA E INOVAÇÃO PARA RESTAURANTES`.
- O topo leva só `@lierson`, o tema do post e a paginação. No briefing, `topic` substitui `series` e é obrigatório.

## 0.5.0 — 2026-12-24
Direção de arte definida por Lierson a partir de seis referências enviadas.

- Laranja oficial verificado: `#E4572E`, token `--accent` de mattenhauer.com.
- Família `monument`: título em bloco, tarja em itálico, papel de concreto e imagem que sobe da base.
- Tipografia: uma família só, Rethink Sans. Serifadas, slab e monoespaçada foram testadas e recusadas.
- Assinatura manuscrita em SVG, extraída do arquivo Illustrator original.
- Dez outras famílias compositivas, com feed, Stories e Reels.
- QA automático de texto, autoria, composição, contraste, paleta e fotos repetidas.
- Catálogo de 733 fotos, 603 com descrição.
- Fotos de arquitetura com licença CC BY 2.0 e créditos registrados.
- `templates/feed.css` deu lugar a `base.css` e `layouts.css`. Os layouts da v0.4 continuam válidos.

## 0.4.0
Pacote inicial: regras de autoria, uma imagem por slide e laranja pendente de verificação.
