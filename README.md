# LIERSON

**São Paulo. Sofisticação. Provocação.**

Sistema de marca e produção editorial de Lierson Mattenhauer Jr. Versão 0.8.6.

![Primeiro carrossel](previews/conceito.png)

A identidade permanece. A imagem muda.

## Produzir
Abra o Claude Code nesta pasta e peça:

> /kv-lierson Crie um carrossel sobre por que restaurantes sem conceito competem apenas por preço.

Instalação e uso diário no [guia do social media](docs/guia-social-media.md).

## Cor
| Preto | Papel | Concreto | Cinza quente | Laranja |
|---|---|---|---|---|
| `#080808` | `#F4F3EF` | `#9A9A98` | `#D5D2CB` | `#E4572E` |

O laranja vem do site oficial e só aparece como ruptura.

## Tipografia
| Papel | Fonte |
|---|---|
| Títulos e tarja | Rethink Sans 800, caixa alta |
| Texto | Rethink Sans 500 |
| Assinatura e crédito | Rethink Sans, espacejada |

## Autoria
Toda peça leva `@lierson` no alto à esquerda, `lierson.com.br` ao lado, o tema do post em seguida, o crédito institucional no rodapé esquerdo e a assinatura manuscrita original no rodapé direito. O QA reprova a peça que não tiver a autoria completa.

## Famílias e formatos
![Outras famílias](previews/familias.png)

| Stories | Reels |
|---|---|
| ![Stories](previews/story.png) | ![Reels](previews/reel.png) |

## Comandos
```bash
.venv/bin/python scripts/render.py examples/conceito/brief.json output/conceito            # 1080 px
.venv/bin/python scripts/render.py examples/conceito/brief.json output/conceito --scale 2  # 2160 px
.venv/bin/python scripts/photos.py search fumaça retrato                                   # catálogo
.venv/bin/python -m unittest discover tests                                                # testes
```

## Onde está cada coisa
| Caminho | Conteúdo |
|---|---|
| `brand.json` | fonte única da identidade |
| `brandbook/direction.md` | direção de arte |
| `CLAUDE.md` | regras obrigatórias |
| `.claude/skills/kv-lierson/` | a skill e os campos do briefing |
| `templates/` | tokens, base e famílias |
| `scripts/` | renderização, QA, catálogo e tokens |
| `photography/` | catálogo, origens e licenças |
| `examples/` | briefings; `rendered-v0.2-legacy` é histórico |

## Mudar a marca
Edite `brand.json`, rode `scripts/tokens.py`, atualize os documentos afetados, rode os testes, registre no `CHANGELOG.md` e publique.

## Quando algo falha
- **"imagem indisponível neste computador"**: a pasta não está ligada, ou o Drive não terminou de sincronizar. Veja `photography/guidelines.md`.
- **"parecem recortes ou versões da mesma fotografia"**: troque uma das duas. O detector acerta a grande maioria dos casos, não todos; confira a olho.
- **"contraste X:1"**: escureça a foto com `light`, mude o recorte ou mova o texto.
- **"texto não cabe"**: corte palavras antes de diminuir o corpo.
- **Navegador ausente**: `.venv/bin/playwright install chromium`.

## Direitos
Marca, assinatura e fotografias pertencem a Lierson Mattenhauer Jr e aos respectivos fotógrafos. As fontes têm licença SIL OFL 1.1. As fotos de arquitetura são CC BY 2.0, com créditos em `photography/licensed/credits.json`.

## Motion: carrossel → Reel
Todo motion narrado da marca usa o personagem oficial. [Guia de motion](brandbook/motion.md) · [Catálogo de expressões](motion/character-catalog.json). O gerador local cria projeto editável HyperFrames com voz e sprites. Os originais ficam no Drive.

## Midjourney
[Guia de prompts e integração](brandbook/midjourney.md). Geração no Chrome pelo operador; importação e animação locais.

## Calendário editorial 2027
[Calendário oficial — Motion e Reels](https://docs.google.com/spreadsheets/d/1oES_GEuISScm0G3O9zc3i6PAk2goDGdj/edit) · [Guia de produção e audiência](brandbook/content-production.md). A planilha no Drive é a fila ativa; a anterior é histórica.
