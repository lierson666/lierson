---
name: kv-lierson
description: Cria carrosséis, posts, Stories, Reels animados e capas de Reels da marca pessoal Lierson a partir de um tema ou texto bruto. Use sempre que pedirem uma peça de Lierson ou do KV Lierson.
---
# KV Lierson

O pedido pode ser uma frase. Não peça ao social media que repita regras da marca. Trabalhe na raiz do repositório, com o Python de `.venv` (`.venv/bin/python`; no Windows, `.venv\Scripts\python.exe`).

## Onde está o KV
A fonte oficial é https://github.com/lierson666/lierson. O repositório é a pasta atual, se ela tiver o `brand.json` de Lierson, ou `~/lierson`.

Se não existir neste computador, instale:

```bash
git clone https://github.com/lierson666/lierson.git ~/lierson
python3 ~/lierson/scripts/setup.py
```

O instalador prepara o Python, o navegador de renderização e procura as fotos no Google Drive para computador. Se faltar Git, Python ou o acesso às fotos, diga exatamente o que falta e como resolver. Sem as fotos de Lierson, não troque por imagens geradas: use as de `photography/licensed` ou peça o acesso.

Depois de sincronizar, siga o `.claude/skills/kv-lierson/SKILL.md` do repositório se ele for diferente deste texto. Rode o instalador de novo quando `requirements.txt` mudar.

## Produção

1. **Sincronize.** `git pull --ff-only`. Se falhar, avise e pare: não produza com um KV desatualizado.
2. **Leia** `CLAUDE.md`, `brandbook/direction.md` e `examples/conceito/brief.json`.
3. **Escreva.** Defina a tese em uma frase. Carrossel tem seis slides, salvo pedido contrário: gancho, contexto, desenvolvimento, argumento, conclusão, compartilhamento. Texto marcado como literal entra sem alteração.
4. **Escolha as fotos.** `python scripts/photos.py search <termos>` pesquisa o catálogo. Prefira `favoritas`. Abra cada foto candidata antes de decidir. Uma por slide, todas de cenas diferentes. A comida da foto é a comida do texto: se o acervo não tiver, siga `photography/guidelines.md`.
5. **Dirija.** Escolha layout, tema, recorte (`focus`) e luz de cada slide. Componha cada slide em `monument`, misturando a galeria de Lierson com concreto paulistano, e quebre as linhas do título à mão. Varie corte, escala e lado: seis versões do mesmo cartaz é erro. Decida onde o laranja entra e onde fica de fora.
6. **Renderize.** Salve em `output/<assunto>/brief.json` e rode `python scripts/render.py output/<assunto>/brief.json output/<assunto>`.
7. **Revise.** Corrija tudo que o QA reprovar. Depois abra `preview.png` e cada PNG e passe pela revisão de `brandbook/direction.md`. Refaça até passar.
8. **Entregue** a prévia, os PNGs, os HTMLs editáveis, a legenda sugerida (com os créditos de `photography/licensed/credits.json` quando houver) e uma linha por slide explicando a foto. Diga o que não conseguiu fazer. Não publique em redes.

## Campos do briefing
Na raiz: `topic` (obrigatório: o tema do post em até 30 caracteres, fica no topo de todos os slides), `format` (`feed`, `story`, `reel`) e `slides`.

Em cada slide:
- `layout`: `monument` (padrão), `cover`, `essay`, `statement`, `photo`, `provocation`, `reflection`, `data`, `case`, `collage`, `cta`
- `theme`: `dark` ou `light`
- `title`, `body`: `[[trecho]]` vira tarja, `*trecho*` fica laranja e `\n` quebra a linha
- `accentBar`: `true` deixa a tarja laranja. No máximo dois slides por carrossel
- `photoSourceId`: ID do catálogo. Para foto fora dele, some `photo` com o caminho do arquivo
- `focus`: `[x, y]` em porcentagem, o ponto da foto que não pode ser cortado
- `color`: `true` mantém a foto em cor. Só para comida, alternando com preto e branco, nunca em dois slides seguidos
- `cta`: `{"text": "O rub do brisket está aqui:", "name": "BBQ Americano"}`, só em `story` e `reel`. Chama para a aula do portal; a direita fica livre para a figurinha de link
- `zoom`, `light`, `contrast`: ajustes da foto (1, 1 e 1.06 por padrão)
- `size`: corpo do título em px, quando o padrão do layout não servir
- `rule`: `true` acrescenta o filete entre título e texto; `"accent"` o deixa laranja
- `accentPagination`: `true` leva o laranja à numeração
- `grid`: `{"photo": "1/1/8/13", "text": "8/1/13/9"}` redesenha a grade do slide
- `figure` e `source`: número e fonte, em `data`
- `items`: pares `["rótulo", "texto"]`, em `case`
- `photos`: três objetos `{"id", "focus", "light"}`, em `collage`; de um a três, em `monument`

Em `monument`, cada foto aceita também:
- `box`: `[esquerda, topo, largura, altura]` em porcentagem da tela
- `mode`: `"sky"` funde o céu ao papel; `"fade"` suaviza a borda de cima; sem modo, corte seco
- `levels`: `[preto, branco]` de 0 a 255. Baixe o branco até o céu desaparecer
- `channel`: canal usado na fusão, `blue` por padrão
- `cut`: polígono de corte, em porcentagem da caixa

`--scale 2` exporta em 2160 px de largura.

## Reels animados e narrador oficial
Reel narrado: escreva `storyboard.json` e rode `scripts/reel.py`. Toda fala leva insert ou b-roll, cor e preto e branco em equilíbrio, vídeo de verdade e humor sarcástico (formato e regras em brandbook/motion.md). Antes de pedir imagem nova, `scripts/inserts.py buscar`.

Ao pedir vídeo, motion, ou converter carrossel em Reel, leia brandbook/motion.md. Todo motion com off de Lierson exige o rosto oficial falando. Gere roteiro da voz, marque as cenas e legendas e use scripts/motion.py com o áudio real, sprites e timing.json. Sem voz, não invente: entregue roteiro e marque vídeo pendente. RMS é prévia, não lip-sync fonético. Se pedir carrossel, entregue também roteiro de adaptação para Reel, salvo instrução contrária. Use HyperFrames local e FFmpeg, revise o MP4.

## Inserts conceituais
Leia brandbook/midjourney.md. Prepare prompts via scripts/midjourney.py, gere manualmente no Chrome ou via conector oficialmente autorizado, importe e anime no HyperFrames.

## Máquina de conteúdo 2027
Para lotes de gravação, roteiros, carrosséis, motions e testes, ler brandbook/content-production.md e consultar contentProduction.calendar em brand.json. Trabalhar na fila oficial do Drive, preservar fontes e status, usar a narração original e registrar resultados reais; nenhum post automático.
