# Acervo fotográfico

Os originais ficam no Drive. O repositório guarda só o catálogo (`photo-index.json`) e a origem de cada pasta (`sources.json`).

## Ligar as pastas ao computador
O Google Drive para computador precisa estar instalado e as pastas, visíveis nele. `photos.py link`, sem mais nada, procura as pastas sozinho. Se não achar, vincule à mão:

```bash
.venv/bin/python scripts/photos.py link favoritas "/caminho/FOTOS QUE EU MAI GOSTO"
.venv/bin/python scripts/photos.py link burgers "/caminho/BURGERS"
.venv/bin/python scripts/photos.py link complementar "/caminho/FOTOS"
```

Os caminhos ficam em `photography/local.json`, fora do Git.

## Catalogar
`photos.py index <pasta>` acrescenta fotos novas com ID, dimensões e hash, sem descrição. `--subfolder` limita a busca. O ID do Drive é lido automaticamente no macOS; em outros sistemas a foto recebe um ID pelo conteúdo.

Descreva só o que foi visto. `status` diz a verdade sobre cada foto: `acessível, descrita` ou `acessível, não descrita`.

As descrições não afirmam quem são as pessoas. Fotos de terceiros, de crianças ou com marca de outra empresa em destaque pedem confirmação antes do uso.
