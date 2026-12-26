---
name: limpa-foto
description: "Remove localização GPS, modelo do celular, data e outros dados escondidos de fotos antes de enviar ou publicar. Use quando a pessoa quiser mandar, vender, anunciar ou postar uma foto com privacidade, ou perguntar o que uma foto revela sobre ela."
license: MIT
---

# Limpar fotos antes de compartilhar

1. Para só mostrar o que há: `python scripts/limpar.py foto.jpg --so-ver`.
2. Para criar a cópia limpa: `python scripts/limpar.py foto.jpg`. A original fica como está.
3. Diga o que foi encontrado, em palavras simples, e entregue o arquivo `-limpa`.

## Limites

- Só os dados escondidos saem. O que aparece na imagem (rosto, placa, endereço, tela, uniforme) continua lá: olhe a foto e avise a pessoa.
- Vale para JPG, PNG e WEBP. HEIC, vídeo e imagem animada ficam de fora.
- Uma foto anexada num chat pode chegar já sem esses dados, ou ainda com eles. O resultado vale para o arquivo que o script recebeu, não para a original no celular.
