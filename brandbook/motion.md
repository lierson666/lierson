# Motion Lierson — narrador oficial

**Toda narração em off em vídeo de motion da marca Lierson exige o personagem Lierson em cena, falando em sincronia com a voz.** Não vale só aparecer na abertura ou assinatura. Não se aplica a vídeos sem narração ou de outras marcas.

## Biblioteca
[CHARACTER SHEET — Drive oficial](https://drive.google.com/drive/folders/165bgirvsAEsOfqUJACFwfn6mzAAd_BvS).
Três originais RGB de 4928 × 3712, cada um com 9 × 5 rostos. Total 135 posições (algumas semelhantes). A pasta SPRITES PNG contém recortes RGBA individuais 640 × 640 com contorno branco, nomes em português e catalog.json. Os nomes descrevem visualmente poses, não certificam fonemas. A aparência colorida do personagem é uma exceção autorizada à paleta monocromática, sem mudar a paleta gráfica #E4572E.

- Usar os originais aprovados, nunca gerar outro rosto.
- Cabeça flutuante, sem corpo, sem acessórios, com recorte intencionalmente tosco. Sem morphing, realismo ou suavização exagerada.
- Âncora superior central comum; preservar escala e validar olhos/mandíbula em sequência. Não deformar.
- Poses fechadas em silêncio e M/B/P; abertura pequena/média/grande conforme a fala; O/U arredondados; E/I mais horizontais; F/V, L, S/Z, CH/J usar a aproximação visual mais adequada. Se não houver uma pose fiel, indicar a limitação.
- Reações pontuais (ironia, surpresa, riso, irritação, dúvida) orientadas pelo sentido; jamais sortear expressões a cada frame.
- Trocas secas em cadência de aproximadamente 12 poses/s; manter expressões por tempo suficiente; fechar boca nas pausas.
- Voz original gravada por Lierson é o padrão. A voz gerada dele, aprovada por ele em 26/12/2026, só entra quando ele disser que não consegue gravar, e ele ouve e aprova cada narração antes da montagem. Nunca gerar a voz de outra pessoa nem publicar o áudio neste repositório.
- Personagem permanece visível durante toda a narração, com pequenas mudanças de posição, sem cobrir texto, comida, créditos ou legendas. Reservar área segura. Não exportar como aprovado sem revisão humana.

## Carrossel + Reel
Um argumento, duas peças. Gancho, contexto, desenvolvimento, argumento, conclusão e CTA de compartilhar. O Reel é adaptado a 1080 × 1920, não um vídeo estático de seis PNGs. Animar texto e fotografia separadamente, cortes com propósito, alternar fotos reais de origens diferentes por cena, ritmo poético/editorial, preservar assinatura, @lierson, site e crédito. Usar Rethink Sans e laranja oficial. Narração pode expandir a ideia; não precisa ler cada slide. Legendas curtas em português, sincronizadas, legíveis; sem áudio, entregar roteiro para Lierson gravar, nunca simular entrega final.

### Profundidade
O Reel que nasce de carrossel entrega o assunto inteiro, em 60 a 90 segundos. Frase bonita sem conteúdo não passa. Ele precisa ter:

1. a tese e o porquê dela;
2. a definição em palavras simples;
3. dois exemplos reais, ou a receita com pesos;
4. uma prova conferida na publicação original, com a fonte escrita na tela (`source`);
5. um teste ou passo que a pessoa aplica hoje.

Não achou prova confiável? Corte a afirmação. Ilustração que explica um estudo é identificada como ilustração e segue o estilo brutalismo + Bauhaus de brandbook/midjourney.md, nunca desenho em código.

### Cadência
O conteúdo é o protagonista; o personagem apresenta. Fora do gancho e do fechamento, ele fica pequeno, no canto de baixo, e a tela é de molduras, pontos e diagramas. A cada 2 a 4 segundos entra uma informação nova.

A boca acompanha a sílaba, não a letra: cada pose dura pelo menos um quarto de segundo, e só M, B e P fecham no meio (`calm` em `scripts/lipsync.py`).

## Todo vídeo com fala termina com legenda
A legenda na tela é a última etapa da edição, depois da voz e dos cortes. Vídeo com fala e sem legenda não vai para aprovação. Vídeo só com música e som ambiente não precisa.

- Transcreva a voz gravada, não o roteiro: vale o que Lierson disse. Revise o português e os nomes antes de renderizar.
- Trechos curtos, de até 26 caracteres quando der, quebrados na pontuação. Cada um entra e sai com a fala (`captions` em `scripts/lipsync.py`).
- Rethink Sans, alinhada à esquerda, com a base em torno de 1430 px. Nunca sobre rosto, comida, assinatura ou a coluna de botões do Instagram.
- **Motion:** a tarja pequena de `templates/reel.css`.
- **Imagem filmada:** sem tarja. Peso 800, 64 px, cor papel, com sombra preta suave para ler sobre fundo claro.
- Fala de meme também ganha legenda quando a piada depende das palavras.

## Ritmo em camadas
O vídeo nunca para para a piada passar. Voz, som, imagem e texto acontecem juntos, um por cima do outro. Se a fala acaba, entra o som, aparece a imagem e só depois a fala volta, abriu um buraco e o vídeo perdeu o fluxo.

- **Som em cima da fala:** a vírgula sonora dispara na palavra que ela comenta, com `on`, e segue por baixo da frase seguinte. Volume bem abaixo da voz; a voz sempre se entende.
- **Tudo no mesmo gatilho:** som, imagem e palavra na tela entram na mesma batida. A camada seguinte chega antes de a anterior terminar.
- **Sem buraco:** no máximo 0,35 s entre frases. Encurte o silêncio entre elas, nunca dentro. Uma pausa dramática por vídeo, no máximo, e com algo se mexendo na tela.
- **Meme falado:** entra no fim da frase e passa por baixo do começo da próxima. Se as palavras brigam com a voz, use só o pedaço curto que se reconhece, até 0,8 s.
- **Sempre algo novo:** a cada segundo, mais ou menos, muda uma camada: corte, zoom, insert, palavra, reação do personagem ou som.
- Não repita o mesmo som no mesmo vídeo.
- Teste: some os silêncios de 0,6 s ou mais. Passou de 5% da duração, refaça. As sobras de Natal tinham 47%.

## Capa de vídeo
Todo vídeo tem uma capa feita para ele. Ela precisa parar o dedo de quem não segue Lierson, no Explorar. Quadro qualquer do vídeo não serve.

**O que nunca muda:** Rethink Sans 800, preto, papel, concreto, uma única ruptura em laranja, `@lierson`, site e tema no alto, nome e assinatura embaixo.

**O que sempre muda:** a composição e a escala. Nenhuma capa repete a composição das 5 anteriores.

| Composição | Ideia |
|---|---|
| `rosto-gigante` | Personagem ou Lierson enorme, com objetos em volta |
| `comida-inteira` | A comida ocupa tudo, muito de perto; a letra corta por cima |
| `letra-gigante` | Uma palavra ocupa quase a página; a imagem aparece pequena ou dentro dela |
| `diagonal` | A página rasgada em dois lados que se enfrentam |
| `objeto-no-vazio` | Um objeto pequeno e muito vazio em volta |
| `colagem` | Recortes sobrepostos, como lambe-lambe |
| `grade` | A mesma coisa repetida, com uma diferente |
| `corte-seco` | Foto cortada em faixas deslocadas |

**A mensagem vem antes da arte.** Quem nunca viu Lierson entende em um segundo, só pela capa:

1. **Assunto:** do que se trata, dito com o nome da coisa e mostrado na imagem.
2. **Provocação:** uma opinião, um erro ou uma acusação que mexe com a pessoa.
3. **Recompensa:** o que ela ganha ao assistir, em uma linha menor. Número só se o vídeo cumprir.

Teste: tire a legenda, o tema do alto e o contexto. Se sobrar a pergunta "não requenta o quê?", refaça. Exemplo reprovado: "Não requenta.", com o rosto do personagem. Exemplo certo: "Requentar peru é crime.", com o peru fichado e "6 receitas pra salvar a sobra".

- Título de 2 a 5 palavras. Não repetir o título do primeiro segundo do vídeo.
- Tem que ler com 130 px de largura. Confira nesse tamanho.
- 1080 × 1920, com tudo que importa entre y 240 e 1680, que é o recorte do feed.
- A comida da capa é a comida do vídeo, em cor. A capa não promete o que o vídeo não entrega.
- Rosto de Lierson: foto real ou personagem oficial. Nunca gerado por IA.
- A capa entra nos dois primeiros quadros do vídeo, que é de onde o Instagram a tira.

## Texto para gravar
Todo vídeo enviado para aprovação sem a voz leva junto a narração escrita, com o começo e o fim de cada frase. Lierson grava vendo o vídeo. No máximo 3,2 palavras por segundo, e nunca em cima de um meme falado.

## Ficha de receita
Vídeo que promete receita entrega a receita. Para cada prato falado, uma `ficha` na tela, feita para pausar e tirar print: nome, foto do prato, o que precisa e como faz. A fala continua curta e com humor; a ficha carrega o conteúdo.

- `{"type": "ficha", "after": "videogame", "mark": "2/6", "title": "Taco de pernil", "id": "...", "path": "...", "needs": [...], "steps": [...], "focus": [50, 62]}`. Entra quando a palavra de `after` termina e cobre a cena até o corte.
- Fica inteira na tela por 1,4 segundo ou mais; o motor recusa menos. Meme e reação podem entrar por cima da área vazia. A ficha entra enquanto Lierson ainda fala do prato e continua na tela, em camada, enquanto ele já segue adiante. Não abra pausa na narração: quem quer ler pausa o vídeo.
- Até 6 ingredientes e 4 passos, os mesmos do carrossel e da legenda. Medida que não estiver confirmada fica de fora.
- O personagem encolhe para o canto de baixo, sem cobrir texto: `"moves": [{"after": "videogame", "spot": [715, 1172, 370]}]`.

## Toda fala tem imagem
Tudo que é dito ou escrito na tela ganha um insert ou b-roll que ilustra a ideia. `scripts/reel.py` recusa o vídeo com voz quando:

- uma cena não tem imagem, demora mais de 2,5 segundos para mostrar a primeira, ou a mesma imagem segura a fala por mais de 6 segundos;
- as imagens em cor e em preto e branco não se equilibram (meta: metade e metade);
- falta vídeo de verdade: pelo menos um b-roll a cada 20 segundos completos.

Nenhuma foto fica parada: ela aproxima e desliza. No Reel, gente e lugar também podem aparecer em cor, para manter o equilíbrio.

A imagem comenta, não decora. Se a fala diz “conceito”, a imagem mostra o conceito errado, o exagero ou a consequência.

### Humor
Sarcasmo, malandragem e cultura pop brasileira dos anos 90, com a sabedoria de quem já viu a moda passar. Meme, novela, televisão de auditório e videolocadora valem quando ajudam a entender. A piada ilustra a lição, nunca a substitui. Não inventar história pessoal para parecer vivido.

Meme e trecho de programa são de terceiros: ficam na biblioteca particular, nunca neste repositório, e Lierson decide caso a caso se vão ao ar. Banco gratuito só com licença comercial conferida na página do arquivo.

## Storyboard
`python scripts/reel.py storyboard.json output/<tema>-reel --audio narracao.wav --render` monta o Reel narrado. Sem `--audio`, sai a prévia muda, com tempos supostos, que nunca é entrega final.

Na raiz: `topic`, `scenes` e, opcional, `audio` (sons e trilha). Cada cena leva `id`, `theme` (`paper`, `ink`, `warm`), `say` (a fala), `emotion`, `host` (lugar do personagem: `spot`, `enter`, `moves`, `beats`), `reactions` e `elements`. Todo elemento entra na palavra falada: `"on": "preço"`; `"on": "preço#2"` é a segunda vez.

| Elemento | Para quê |
|---|---|
| `title`, `text`, `tag`, `strike`, `echo`, `number`, `diagram`, `rule`, `signature` | Texto e desenho em movimento. `number` exige `source` |
| `photo` | Foto do acervo pelo `id`, com `box`, `focus`, `zoom`, `mode` e `color` |
| `insert` | Recorte ou meme, com `path`, `source`, `x`, `y`, `w`, `rot`, `cut` e `color` |
| `frame` | **Moldura do KV, o padrão para foto, meme e vídeo.** `id` ou `path` com `source`, `box`, `label`, `hot`, `enter` (`baixo`, `cima`, `lado`, `direita`), `focus`, `zoom`, `color` |
| `points` | Lista numerada; cada item entra na palavra em que é dito |
| `source` | Fonte do dado, sempre legível |
| `broll` | Vídeo mudo, com `path`, `source`, `box`, `from`, `cut`, `mode`, `light` e `color` |

### Molduras
Imagem não flutua solta: entra em moldura com passe-partout papel sobre fundo escuro, ou tinta sobre fundo claro, e etiqueta em itálico na borda de cima. Laranja só na etiqueta que importa. A moldura abre como cortina em 0,6 s, a imagem assenta por dentro e continua deslizando devagar. Molduras, pontos e textos são fluidos; só o personagem anda em degraus.

**Cartaz é o padrão da foto grande.** Com `full: true` e `box: [0, 330, 1080, 1180]`, a imagem vai de ponta a ponta, do cabeçalho ao rodapé, e a etiqueta vira letra grande por cima (`\n` quebra a linha, `size` muda o corpo). Cada palavra forte troca a foto inteira. A moldura pequena serve só para comparar imagens lado a lado. A letra e o personagem não cobrem rosto nem o texto do meme; se cobrirem, desça o título com `x: 370, y: 1190` ou mova o personagem com `moves`. Fonte de estudo sobre foto leva `bar: true`.

Alinhe à grade: margem de 56 px, 24 px entre molduras. A moldura nova que cobre a antiga usa a mesma `box`. Não corte rosto, prato inteiro nem texto da imagem.

`scripts/lipsync.py` tira da voz real a hora de cada palavra. Os sons dentro da palavra são estimados pela escrita em português; por isso a sincronia sempre passa pelo olho e pelo ouvido de Lierson. `scripts/inserts.py` procura na biblioteca antes de pedir algo novo ao Midjourney.

## Uso local
1. Sincronizar Git. Produzir carrossel aprovado via scripts/render.py.
2. Gravar áudio original. Marcar os intervalos das cenas e legendas a partir do áudio; mapear visemas por escuta/alinhamento e escolher IDs no motion/character-catalog.json. Usar HyperFrames local para transcrição quando disponível (verificar suporte pt-BR; revisar). Não chamar serviços pagos ou externos sem autorização.
3. Localizar SPRITES PNG no Drive sincronizado. Se não existir, executar: `python scripts/character.py "/pasta/CHARACTER SHEET" "/pasta/CHARACTER SHEET/SPRITES PNG"`.
4. Executar `python scripts/motion.py output/tema narracao.wav "/pasta/SPRITES PNG" output/tema-motion --timing timing.json`. GSAP local do RAIZ-STUDIO por padrão, ou --gsap /caminho/gsap.min.js. FFmpeg deve estar no PATH.
5. Executar `hyperframes lint output/tema-motion`, `hyperframes validate output/tema-motion` e `hyperframes render output/tema-motion --fps 30 -o output/tema-motion/reel.mp4` (ou usar o binário local do RAIZ-STUDIO). Revisar cortes, autoria, áudio, legendas, personagem, área segura. Entregar MP4, HTML editável, timing.json, relatório e carrossel. Nunca publicar na rede social.
6. O gerador oferece um protótipo de animação por amplitude RMS quando não recebe visemas; isso NÃO é lip-sync fonético. Ajustar antes de entregar como final. A duração por cena sem timing é provisória. O relatório começa sempre com finalApproved=false.

### timing.json
```json
{"scenes":[{"start":0,"end":3},{"start":3,"end":6}],"visemes":[{"start":0.2,"end":0.35,"id":"f1_r01_c08"}],"captions":[{"start":0,"end":1.4,"text":"Conceito não é decoração."}]}
```
Exemplo de duas cenas para 6 segundos; adaptar ao número de slides e duração real. IDs correspondem ao catálogo.

## Git
O repositório é público no momento: não fazer commit dos arquivos de imagem, gravações, conteúdo licenciado ou caminhos pessoais. Somente regras, catálogo de nomes/IDs e scripts. Originais e sprites permanecem no Drive autorizado. O editor necessita acesso à pasta. Não repetir cópias do KV no RAIZ-STUDIO.
