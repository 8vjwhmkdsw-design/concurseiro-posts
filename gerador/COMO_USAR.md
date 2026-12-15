# Gerador de posts – @concurseiroemateriais (modelo "folha de prova", em uso desde 15/12/2026)

Visual: fundo creme liso com dois círculos suaves, selo colorido da categoria no topo, título grande em Bricolage Grotesque com a palavra-chave em cor + marca-texto amarelo, texto em Inter, cartões brancos arredondados, questão em "folha" branca com bolinhas de cartão-resposta (A–E), caixa verde-escura para REGRA/ATALHO e nota de "caneta vermelha" tracejada (Caveat) para pegadinha/macete. Referências: gerador/exemplo_v2_resumo.png, gerador/exemplo_v2_noticia.png e posts20261215c/ (questão do dia em carrossel).
O modelo antigo "caderno" continua em gerador/gerar_caderno.py (referência: gerador/exemplo_caderno_antigo_porques.png), mas não é mais usado.

## Uso
    python3 gerador/gerar.py lote.json pasta_saida/
Saída: Post_01.png, Post_02.png… O script imprime a "escala %" de cada post (o conteúdo é ampliado/reduzido para caber). Ideal: entre 85 e 125. Abaixo de 85 = texto demais, encurte.

Requer: Python 3 e playwright (pip install playwright --break-system-packages; se não houver Chrome em /usr/bin/google-chrome, rode `python3 -m playwright install chromium`). Fontes já estão em gerador/fonts.

## Campos de cada post (lista JSON) — veja exemplo_modelo.json
- `s`: categoria (define a cor) — `PT` Português, `RLM` Raciocínio Lógico, `DIR` Direito, `DICA` Dica de estudo, `NEWS` Notícia, `INFO` Informática
- `topo` (opcional): texto do selo no topo (padrão: nome da categoria). Ex.: "Questão do dia · Matemática"
- `tag` (opcional): texto pequeno no canto superior direito. Ex.: "treino no estilo Cesgranrio"
- `hook`: título (até ~45 caracteres). `{y:palavra}` = palavra colorida com marca-texto
- `ans` (opcional): subtítulo de 1 linha. `{y:palavra}` = palavra na cor da categoria; `**negrito**`
- `stat` (opcional, notícias): ["146","vagas<br>autorizadas"] — número grande
- `cards` (opcional, 1 a 4): [{"lab":"01 · pergunta","w":"por que","d":"descrição curta","e":"exemplo com [[destaque azul]]"}]. `w` curto (até ~14 caracteres)
- `steps` (opcional, até 6): [["rótulo","texto"]] — lista em duas colunas
- `ex` (opcional): exemplos; o errado entre `<s>…</s>` (aparece riscado com ✗), o certo com ✓
- `regra` (opcional): caixa verde-escura "REGRA" (troque o título com `regra_titulo`, ex.: "ATALHO")
- `peg` (opcional): nota tracejada em "caneta vermelha". Título padrão "Pegadinha" (em NEWS: "Fique atento"); troque com `peg_titulo` (ex.: "Macete", "Sua vez"). Aceita `<br>`
- `fonte` (obrigatório em NEWS): linha manuscrita de fonte
- `enun` (opcional): enunciado de questão, numa folha branca (título pequeno "QUESTÃO", troque com `enun_titulo`). `alts`: lista com as 5 alternativas, que viram (A) a (E)
- `rodape` (opcional): texto do canto inferior direito. Padrão: "salve para revisar". Na 1ª lâmina de questão use "arraste para ver a resposta →"
- `slides` (opcional): CARROSSEL. Lista de lâminas; cada lâmina aceita os mesmos campos de um post (hook, ans, enun, alts, cards, steps, regra, peg…) e herda `s` e `topo` do post. Saída: Post_01.png (1ª lâmina), Post_01_2.png, Post_01_3.png…

Categorias extras para o IBGE: `MAT` Matemática, `CT` Conhecimentos Técnicos, `IBGE` (serviço/curiosidade do IBGE Recenseador).

- `cartao` (opcional): letra do gabarito (ex.: "D"); desenha a fileira A–E do cartão-resposta com a letra pintada

Questão do dia (carrossel de 2 lâminas) — veja lote20261215c.json:
- post: s, topo "Questão do dia · Matéria", tag "treino no estilo Cesgranrio"
- lâmina 1: hook curto, ans curto (ex.: "Tente de cabeça antes de arrastar."), enun, alts, peg_titulo "Sua vez", peg "Comenta a letra que você marcou!", rodape "arraste para ver a resposta →"
- lâmina 2: hook "Resposta: letra {y:X}", cartao "X", ans com o resultado, steps com a resolução, regra_titulo "ATALHO" + regra curta, e peg (a pegadinha / o distrator)

Boas combinações: cards (4) + regra + peg · stat + cards (2) + peg + fonte · steps + peg · cards (2) + ex + peg.
Não use cards e steps juntos.
