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

Boas combinações: cards (4) + regra + peg · stat + cards (2) + peg + fonte · steps + peg · cards (2) + ex + peg.
Não use cards e steps juntos.
