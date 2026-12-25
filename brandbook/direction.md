# Direção de arte

São Paulo. Sofisticação. Provocação.

## Essência
Lierson é um designer experiente que também atua na gastronomia, nos negócios e na cultura. A identidade precisa demonstrar esse repertório. Sofisticação é precisão, não ostentação. Provocação é argumento, não agressão.

São Paulo aparece na arquitetura, na matéria, na mesa e nas pessoas. Não aparece em cartão-postal, grafite gratuito ou estética streetwear.

## Cor
| Nome | HEX | Papel |
|---|---|---|
| Preto | `#080808` | fundo e texto |
| Papel | `#F4F3EF` | fundo e texto |
| Concreto | `#9A9A98` | apoio |
| Cinza quente | `#D5D2CB` | apoio, fundo das prévias |
| Laranja | `#E4572E` · RGB 228, 87, 46 | ruptura |

O laranja é o token `--accent` de mattenhauer.com. A evidência completa está em `brand.json`. Ele entra em uma palavra, uma frase, um número ou um filete, e o limite técnico é 12% da área. Sobre papel, só em corpo grande: o contraste é 3,3:1. Sobre foto, a imagem precisa ser escura o bastante; o QA mede.

## Tipografia
Uma família só: **Rethink Sans**. Definida por Lierson: bold, sem serifa.

- **800, caixa alta**: títulos. A tarja usa o itálico verdadeiro da mesma família.
- **500**: texto de apoio, em caixa alta e baixa.
- **800 e 500, com espacejamento aberto**: assinatura, tema, paginação e crédito.

A hierarquia vem de peso, escala e caixa, nunca de trocar de fonte. Serifadas, slabs e monoespaçadas foram testadas e recusadas. Licença SIL OFL 1.1; os estudos estão em `docs/typography/`.

## A tarja
É o gesto da marca. O título constrói a frase em bloco; a última ideia vira, em itálico vazado, dentro de uma tarja. Preta por padrão, papel no slide escuro, laranja só quando o slide é o ponto de ruptura. Uma tarja por slide, sempre no fim da frase.

## Matéria
O papel é concreto de verdade: uma parede fotografada, no tom oficial. As fotos de Lierson convivem com a arquitetura de São Paulo de três maneiras:

1. **Fusão**: o céu ou o fundo claro some e a imagem nasce do papel (`"mode": "sky"`).
2. **Corte diagonal**: a foto é cortada na linha ascendente dos prédios (`"cut"`).
3. **Corte seco**: um plano retangular encosta em outro, como em colagem (`"box"`).

A base escurece até o preto para receber crédito e assinatura. É o único degradê permitido, porque tem função.

A colagem é assumida: não montamos pessoas dentro de lugares como se fosse uma foto real.

## Grade
Doze colunas por doze linhas, margem de 56 px, calha de 20 px. Cabeçalho e rodapé são fixos; o miolo é livre. No topo: `@lierson`, `lierson.com.br`, tema do post, paginação. A foto pode escapar pela margem, o texto nunca. Cada slide pode redesenhar a própria grade no briefing.

Em Stories e Reels, 270 px no topo e 340 px na base ficam livres para a interface do aplicativo. É uma margem de projeto conservadora: confira na plataforma antes de publicar.

## Famílias compositivas
| Layout | Família | Quando usar |
|---|---|---|
| `monument` | Monumento: título em bloco, tarja e imagem que sobe da base | **padrão do carrossel** |
| `cover` | Fotografia com intervenção tipográfica | gancho |
| `essay` | Ensaio editorial | contexto, explicação |
| `statement` | Manifesto tipográfico | tese curta |
| `photo` | Fotografia protagonista | contemplação, conclusão |
| `provocation` | Provocação | confronto, frase dura |
| `reflection` | Reflexão | pausa, texto poético |
| `data` | Dados e argumentos | um número com fonte |
| `case` | Estudo de caso | ficha de projeto |
| `collage` | Colagem editorial | três fotos em diálogo |
| `cta` | Encerramento | pedido de compartilhamento |

Não repita o mesmo layout em sequência sem motivo. Alterne claro e escuro, escala e silêncio.

## Fotografia
Preto e branco, com contraste ajustado por foto. Comida pode aparecer em cor, alternando com o preto e branco para dar ritmo: a cor é o momento de fome da sequência. A galeria de Lierson vem primeiro. Comida que o acervo não tem vem de banco de imagens, sempre a comida certa e sempre foto real. Arquitetura paulistana entra quando o acervo não tem, só com licença aberta verificada na origem e crédito na legenda (`photography/licensed/credits.json`). A sequência é um ensaio: varie plano, assunto, luz e lugar. A imagem conversa com o texto, não o ilustra. Ao escolher, escreva em uma frase por que aquela foto está ali. Se a frase for "porque fala de comida", escolha outra.

## O que não fazemos
Cards de SaaS, degradês decorativos, sombras, emojis, ícones sem função, formas aleatórias, 3D, cantos arredondados, texturas falsas, foto artificial e aparência de template.

## Revisão
O gancho interrompe? O argumento avança a cada slide? As fotos são todas diferentes? Há respiro? O laranja tem motivo? Lê bem no celular? O português está correto? O último slide pede compartilhamento a alguém específico? Cada slide se sustenta sozinho?

## Motion e personagem
As diretrizes obrigatórias de animação, personagem e conversão carrossel → Reel estão em [motion.md](motion.md). A cor do personagem original é exceção autorizada à base monocromática.
