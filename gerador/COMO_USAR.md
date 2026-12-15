# Gerador de posts – @concurseiroemateriais (modelo "caderno", em uso desde 03/12/2026)

Visual: folha pautada com margem vermelha, levemente torta sobre a mesa, presa com fita; título arredondado com marca-texto; quadros com borda desenhada à mão; faixa amarela "REGRA"; post-it rosa; doodles (lâmpada, livro, estrelas). Veja gerador/exemplo_modelo_porques.png.

## Uso
    python3 gerador/gerar.py lote.json pasta_saida/
Saída: Post_01.png, Post_02.png… O script imprime a "escala %" de cada post (o conteúdo é ampliado/reduzido para caber). Ideal: entre 85 e 125. Abaixo de 85 = texto demais, encurte.

Requer: Python 3 e playwright (pip install playwright --break-system-packages; se não houver Chrome em /usr/bin/google-chrome, rode `python3 -m playwright install chromium`). Fontes já estão em gerador/fonts.

## Campos de cada post (lista JSON) — veja exemplo_modelo.json
- `s`: categoria (define a cor) — `PT` Português, `RLM` Raciocínio Lógico, `DIR` Direito, `DICA` Dica de estudo, `NEWS` Notícia, `INFO` Informática
- `topo` (opcional): texto manuscrito no canto superior (padrão: nome da categoria). Ex.: "Português · resumo"
- `hook`: título (até ~45 caracteres). `{y:palavra}` = palavra colorida com marca-texto
- `ans` (opcional): subtítulo de 1 linha. `{y:palavra}` = círculo vermelho à mão; `**negrito**`
- `stat` (opcional, notícias): ["146","vagas<br>autorizadas"] — número grande
- `cards` (opcional, 1 a 4): [{"lab":"01 · pergunta","w":"por que","d":"descrição curta","e":"exemplo com [[destaque azul]]"}]. `w` curto (até ~14 caracteres)
- `steps` (opcional, até 6): [["rótulo","texto"]] — lista em duas colunas
- `ex` (opcional): exemplos; o errado entre `<s>…</s>` (aparece riscado com ✗), o certo com ✓
- `regra` (opcional): faixa amarela "REGRA:"
- `peg` (opcional): post-it rosa. Título padrão "Pegadinha!" (em NEWS: "Fique atento!"); troque com `peg_titulo` (ex.: "Macete :)"). Aceita `<br>`
- `fonte` (obrigatório em NEWS): linha manuscrita de fonte
- `enun` (opcional): enunciado de questão, num quadro. `alts`: lista com as 5 alternativas, que viram (A) a (E)
- `rodape` (opcional): texto do canto inferior direito. Padrão: "salve para revisar ✎". Na 1ª lâmina de questão use "arraste para ver a resposta →"
- `slides` (opcional): CARROSSEL. Lista de lâminas; cada lâmina aceita os mesmos campos de um post (hook, ans, enun, alts, cards, steps, regra, peg…) e herda `s` e `topo` do post. Saída: Post_01.png (1ª lâmina), Post_01_2.png, Post_01_3.png…

Categorias extras para o IBGE: `MAT` Matemática, `CT` Conhecimentos Técnicos, `IBGE` (serviço/curiosidade do IBGE Recenseador).

Questão do dia (carrossel de 2 lâminas) — veja lote20261215b.json:
- lâmina 1: hook curto, ans "Treino no estilo Cesgranrio. Responda antes de arrastar.", enun, alts, peg_titulo "Sua vez :)", peg "Comenta a letra<br>que você marcou!", rodape "arraste para ver a resposta →"
- lâmina 2: hook "Resposta: letra {y:X}", ans com o resultado, steps com a resolução, regra (atalho, curto) e peg (a pegadinha / o distrator)

Boas combinações: cards (4) + regra + peg · stat + cards (2) + peg + fonte · steps + peg · cards (2) + ex + peg.
Não use cards e steps juntos.
