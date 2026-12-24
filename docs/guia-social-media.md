# Guia rápido

Você escreve o tema. O sistema devolve a peça.

## Uma vez só
1. Instale o [Claude Code](https://claude.com/claude-code), o Git, o Python 3.12 ou mais novo e o Google Drive para computador.
2. Peça a Lierson acesso ao repositório e às pastas de fotos.
3. No terminal:

```bash
git clone https://github.com/lierson666/lierson.git ~/lierson
cd ~/lierson
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
```

4. Ligue as pastas de fotos, como em `photography/guidelines.md`.

## Todo dia
Abra o Claude Code na pasta `~/lierson` e escreva:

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
