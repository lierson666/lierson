# Guia rápido

Você escreve o tema. O sistema devolve a peça.

## Uma vez só
1. Instale o [Claude Code](https://claude.com/claude-code), o Git, o Python 3.10 ou mais novo e o [Google Drive para computador](https://www.google.com/drive/download/).
2. Peça a Lierson acesso às pastas de fotos. No Drive, clique com o botão direito em cada uma e escolha **Organizar > Adicionar atalho > Meu Drive**.
3. Cole no Claude Code o [prompt de instalação](prompt-designer.md). Ou rode você mesmo:

```bash
git clone https://github.com/lierson666/lierson.git ~/lierson
python3 ~/lierson/scripts/setup.py
```

## Todo dia
Abra o Claude Code e escreva:

> /kv-lierson Crie um carrossel sobre por que restaurantes sem conceito competem apenas por preço.

Outros pedidos que funcionam:

> /kv-lierson Transforme este texto em carrossel. O texto é literal, não mude nada: …

> /kv-lierson Faça uma capa de Reels com a frase “Cardápio não é lista de compras.”

> /kv-lierson No carrossel de ontem, troque a foto do slide 3 e deixe o slide 5 mais silencioso.

## Antes de postar
- Leia no celular, em tamanho real.
- Confira nomes, números e fontes.
- Se a legenda trouxer créditos de foto, mantenha. É exigência da licença.
- Quem aprova é Lierson.

As peças ficam em `output/`: um PNG e um HTML por slide, a prévia e o relatório de QA.

## Transformar carrossel em Reel
> /kv-lierson Transforme o carrossel em Reel animado e use minha narração anexada.

O personagem oficial fala sempre que existe voz em off. O roteiro e o áudio seguem [o guia de motion](../brandbook/motion.md). Solicite acesso à pasta CHARACTER SHEET no Drive. Sem áudio, o sistema entrega roteiro para gravação.

## Inserts conceituais
Peça /kv-lierson Prepare os prompts Midjourney para os inserts deste Reel. Gere no Chrome e entregue os arquivos baixados ao Claude. Veja [o guia](../brandbook/midjourney.md).

## Produção e testes em escala
Use /kv-lierson Organize meu próximo lote de gravações. Consulte o [guia de produção](../brandbook/content-production.md) e a planilha oficial referenciada em brand.json.
