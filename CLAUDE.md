# LIERSON: regras obrigatórias

Este repositório é a única fonte oficial da marca. Antes de criar qualquer peça, rode `git pull --ff-only` e leia `brand.json` e `brandbook/direction.md`. Para produzir, use a skill `/kv-lierson`.

**A identidade permanece. A imagem muda.**

## Autoria, em toda peça e em cada slide
1. `@lierson`, em caixa baixa, no canto superior esquerdo. Ao lado, `lierson.com.br`. Depois, o tema do post (`topic`), igual em todos os slides.
2. `LIERSON MATTENHAUER JR` / `CHEF, DIREÇÃO CRIATIVA E INOVAÇÃO PARA RESTAURANTES` no rodapé esquerdo. Pode quebrar linha, nunca mudar as palavras.
3. Assinatura manuscrita original no rodapé direito, de `assets/signature/`. Nunca redesenhar, distorcer, colorir, aplicar efeito ou trocar por fonte. Nunca usar ® sem confirmação de registro.

## Fotografia
- Uma foto diferente por slide, da capa ao encerramento. Recorte, espelhamento ou tratamento da mesma foto não conta como foto nova.
- A galeria de Lierson vem primeiro. Só fotos autorizadas, com o ID de origem no briefing. Foto licenciada leva crédito na legenda. Faltou foto, a peça não é finalizada: peça outra.
- **A comida da foto é a comida do texto.** Se o post fala de brisket e o acervo não tem brisket, busque uma foto real de brisket em banco de imagens. Nunca passe uma comida por outra. Veja `photography/guidelines.md`.
- **Foto de comida pode ser em cor** (`color: true`), alternando com preto e branco: nunca em dois slides seguidos. Gente, lugar e arquitetura ficam sempre em preto e branco.
- Nunca gerar por IA a imagem de Lierson nem fotos que finjam ser documentais.
- Não descrever no catálogo uma imagem que não foi vista. Não afirmar a identidade de alguém só pelo rosto.

## Cor
Base em preto, papel, concreto e cinza quente. O laranja `#E4572E` é a única ruptura: uma tarja, um número ou um filete. Slides sem laranja são desejáveis. Proibidos fundo laranja, degradê decorativo e outros tons. A única exceção de cor é a foto de comida.

## Forma
Uma família só, Rethink Sans: título em 800 e caixa alta, com a última ideia na tarja em itálico; texto em 500. Família padrão: `monument`. Nunca usar serifa, slab ou monoespaçada: Lierson recusou.

## Texto
Português brasileiro, adulto, autoral e direto. Sem linguagem de coach, sem emoji, sem clickbait enganoso. Não inventar dados, histórias ou resultados; todo dado leva fonte. Texto indicado como literal não se altera. O último slide pede compartilhamento de forma contextual.

## Entrega
- Renderize com `scripts/render.py`. Reprovado no QA não se entrega.
- O QA automático não julga gosto: abra `preview.png` e cada PNG e revise narrativa, recorte, ritmo e português.
- Todo vídeo tem capa própria, de parar o dedo, sempre no KV e nunca com a mesma composição das últimas. Regras em brandbook/motion.md.
- Todo vídeo com fala termina com legenda na tela. Sem ela, não está pronto. Regras em brandbook/motion.md.
- Não declare teste ou renderização que não aconteceu. Não publique em redes sociais.

## Mudanças na marca
Só com aprovação de Lierson. Edite `brand.json`, rode `scripts/tokens.py`, atualize brandbook, este arquivo, a skill e os templates afetados, rode os testes, registre no `CHANGELOG.md`, suba a versão, faça commit e publique. Nunca force push. Nunca criar uma versão paralela do KV.

## Ilustração
Nunca desenhar cena, comida, objeto ou ícone em SVG, CSS ou formas em código: Lierson recusa arte genérica. Ilustração é foto real ou arte do Midjourney em brutalismo + Bauhaus, recortada com `scripts/recorte.py` e montada na grade. Ver brandbook/midjourney.md.

## Motion — obrigatório
Tudo que é dito ou escrito no vídeo tem insert ou b-roll que ilustra. Metade das imagens em cor, metade em preto e branco, e sempre com movimento e vídeo de verdade. O humor é sarcástico, malandro e sábio. Regras e storyboard em brandbook/motion.md; o gerador é `scripts/reel.py`.

Todo vídeo de motion da marca Lierson com narração em off tem o personagem oficial falando durante a narração. Ler brandbook/motion.md; usar os sprites do Drive, não inventar outro rosto. Exceção de cor: personagem oficial colorido. Para cada carrossel, oferecer roteiro e versão Reel 1080 × 1920 a partir do mesmo briefing; sem voz gravada, entregar roteiro e marcar vídeo pendente. Lip-sync RMS é só prévia; revisar visemas, legendas e áreas seguras antes de entregar.

## Inserts gerados
Para inserts opcionais, siga brandbook/midjourney.md. Priorize acervo real/licenciado; não gerar assinatura ou personagem. Use scripts/midjourney.py para preparar prompts, geração no Chrome pelo operador, importação local. Não burlar controles nem gastar sem aprovação.

## Calendário e produção de audiência
Antes de planejar, ler contentProduction em brand.json e brandbook/content-production.md. Consultar o calendário oficial de 2027 no Drive e usar seus IDs e status. Não duplicar fila; registrar gravações, produção e métricas reais. Promoção de Reels de teste exige aprovação.
