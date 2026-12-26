---
name: que-fonte
description: "Descobre qual fonte gratuita mais parece com a de um print, arte, logo ou foto de texto, comparando o desenho das letras. Use quando a pessoa perguntar que fonte é essa, quiser uma letra igual à de uma imagem ou precisar recriar uma arte."
license: MIT
---

# Que fonte é essa

1. Recorte **uma linha** de texto, de preferência com 6 letras ou mais, o mais reta e nítida possível e sem ícones ao redor. Se houver várias fontes, faça um recorte para cada.
2. Escreva o texto exatamente como aparece, com maiúsculas e acentos.
3. Rode:
   ```bash
   python scripts/identificar.py recorte.png "Texto do recorte" --saida comparacao.png
   ```
4. Mostre `comparacao.png` e olhe você também: compare a, g, R, t e os números. A nota ordena, o olho confirma.
5. Diga o nome, o peso e onde baixar (Google Fonts), e lembre de conferir a licença em `licencas/`.

## Limites

- Compara só com as famílias de `fontes/`, em peso 400 e 700. Fonte paga ou fora da lista nunca será "achada": quando `resultado` disser "apenas parecidas", diga exatamente isso.
- Itálico, texto curvo, inclinado, com contorno, sombra ou fundo cheio de detalhes atrapalham.
- Nunca afirme que é a fonte exata. Diga "a mais parecida".
