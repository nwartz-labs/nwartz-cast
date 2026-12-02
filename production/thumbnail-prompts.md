# Prompts de thumbnail — Que Parada

Regra: a imagem é só o conteúdo do episódio. Nada de título, nome do podcast, letras, números ou logotipos. O texto entra depois, na edição.

## Template reutilizável

```text
Gere uma ilustração 16:9 para thumbnail de podcast, estilo cartaz editorial e colagem.

Cena: [CENA DO EPISÓDIO].
Objetos: [3 A 5 OBJETOS CONCRETOS].

Estilo: serigrafia, meio-tom (halftone), papel rasgado, contornos pretos grossos, paleta limitada a preto, amarelo quente e vermelho de alarme, luz de recorte dramática, alto contraste, levemente absurdo e engraçado, cinematográfico.

Composição: ação principal à direita e no centro; espaço negativo escuro no terço esquerdo e no topo para receber tipografia; faixa inferior escura.

Não inclua: texto, letras, números, título, nome do podcast, logotipos, marcas, legendas, interface, watermark, pessoas reais.
```

## Episódio 001 — Tudo é GTA

```text
Gere uma ilustração 16:9 para thumbnail de podcast, estilo cartaz editorial e colagem.

Cena: uma avenida neon estilo Miami ao anoitecer, palmeiras, asfalto molhado refletindo as luzes, um controle de videogame gigante flutuando sobre a rua como um monumento, uma cadeira de CEO dourada e vazia sobre um pedestal rachado, uma seta de gráfico de bolsa subindo e atravessando as nuvens, uma etiqueta de preço em branco pendurada no controle, um burrito saindo do bolso de um moletom em primeiro plano, jornais espalhados pelo chão.

Estilo: serigrafia, meio-tom (halftone), papel rasgado, contornos pretos grossos, paleta limitada a preto, amarelo quente e vermelho de alarme, luz de recorte dramática, alto contraste, levemente absurdo e engraçado, cinematográfico.

Composição: ação principal à direita e no centro; espaço negativo escuro no terço esquerdo e no topo para receber tipografia; faixa inferior escura.

Não inclua: texto, letras, números, título, nome do podcast, logotipos, marcas, legendas, interface, watermark, pessoas reais. O controle não tem marca. A etiqueta de preço está em branco. A placa da cadeira de CEO está em branco.
```

## Episódio 002 — Jensen Huang faz terapia

```text
Gere uma ilustração 16:9 para thumbnail de podcast, estilo cartaz editorial e colagem.

Cena: um executivo de tecnologia de jaqueta de couro preta em um pódio, de perfil, com as mãos abertas em gesto de desculpas; um divã de terapia ao lado do pódio; um gráfico de bolsa subindo atrás dele; um alarme de emergência vermelho gigante e um giroflex sobre a mesa; discos de vinil e notas musicais sendo sugados para uma lixeira de metal e se dissolvendo em pixels; um copo d'água tombando; jornais rasgados.

Estilo: serigrafia, meio-tom (halftone), papel rasgado, contornos pretos grossos, paleta limitada a preto, amarelo quente e vermelho de alarme, luz de recorte dramática, alto contraste, levemente absurdo e engraçado, cinematográfico.

Composição: ação principal à direita e no centro; espaço negativo escuro no terço esquerdo e no topo para receber tipografia; faixa inferior escura.

Não inclua: texto, letras, números, título, nome do podcast, logotipos, marcas, legendas, interface, watermark. O executivo é uma figura genérica, não uma pessoa real identificável. O pódio não tem logo. O gráfico não tem números. O alarme não tem texto.
```

## Checklist antes de aprovar

- [ ] É 16:9 (ou pelo menos 3:2, para cortar em 16:9 sem perder o assunto).
- [ ] Não tem nenhuma letra, número, logo ou watermark.
- [ ] O assunto principal está à direita/centro.
- [ ] O terço esquerdo e o topo estão escuros e limpos para o título.
- [ ] A faixa inferior está escura o suficiente para a manchete.
- [ ] Não parece capa de jornal sério nem slide corporativo.

## Dicas para o GPT

- Peça **3 variações** na mesma conversa e escolha a de composição mais limpa.
- Se vier texto, responda: "remova todo o texto e mantenha a mesma cena".
- Se a imagem ficar clara demais no topo, peça: "escureça o terço superior e o canto esquerdo".
- Evite citar marcas (GTA, Outlook, Tidal). Descreva o objeto: "controle gigante", "notebook com tela azul", "discos sendo apagados".
- Para a versão final, peça 1920×1080 ou gere em 16:9 e corte.
