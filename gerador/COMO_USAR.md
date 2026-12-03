# Gerador de posts – @concurseiroemateriais

Gera posts 1080×1350 no visual da página (fundo creme pontilhado, título em Kalam, caixas "Pegadinha da banca" e "Regra de ouro").

## Uso
    python3 gerador/gerar.py lote.json pasta_saida/
Saída: Post_01.png, Post_02.png… na ordem do JSON. O script imprime a "folga" de cada post (px livres acima do rodapé): precisa ser ≥ 10. Se der negativa, encurte o texto e gere de novo.

Requer: Python 3, playwright (pip install playwright --break-system-packages; se não houver Chrome em /usr/bin/google-chrome, rode `python3 -m playwright install chromium`), fonte Poppins instalada no sistema (se faltar, o texto cai para sans-serif; aceitável).

## Formato de cada post (lista JSON)
- `s`: categoria — `NEWS` (Notícia de concurso), `DICA` (Dica de estudo), `PT` (Língua Portuguesa), `RLM` (Raciocínio Lógico), `DIR` (Direito Administrativo; outras áreas do Direito também podem usar)
- `ic`: ícone (nomes em icons.py: badge, building, list, porque, clock, opposite, signpost, magnifier, balance, calendar, book, brain, lightbulb, target, warning, people, megaphone, trophy…)
- `hook`: título (até ~45 caracteres)
- `ans`: resposta/resumo. `**negrito**`, `{y:destaque amarelo}`
- `steps` (opcional): lista de pares [rótulo, texto] — no máximo 5
- `ex` (opcional): lista de exemplos; o errado vai entre `<s>…</s>`
- `peg` (opcional): caixa vermelha "Pegadinha da banca"
- `regra` (opcional): caixa verde "Regra de ouro"
- `fonte` (opcional, obrigatório em NEWS): linha de fonte

Use `peg` ou `regra` (um dos dois) por post. Veja exemplo_lote1.json.
