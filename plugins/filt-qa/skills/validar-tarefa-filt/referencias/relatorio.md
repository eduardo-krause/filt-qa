# Relatório (Passo 6)

Montar `<pastaTrabalho>/<tarefa>/dados.json` (formato no topo de `relatorio.py`: parecer, como_testado, casos, extras, problemas, pontos_po) e gerar. **O PDF não leva prints** (só gastam tokens e não ajudam): não montar seção de evidências; a evidência de bug é o vídeo, citado na descrição do bug. Prints continuam sendo usados só para eu enxergar a tela durante o teste.
```bash
python relatorio.py ~/.claude/historico-validacoes/NMTZ-XXXX/dados.json      # PDF em Downloads
```
Parecer **APROVAR** só com todos os casos da tarefa em OK (o script rebaixa se não estiver). Status possíveis: OK, FALHOU, BLOQUEADO, NÃO TESTÁVEL. No PDF eles aparecem como "Passou", "Reprovou", "Não executado" e "Não testável".

**Escrever para quem não acompanhou o teste**: linguagem simples, sem jargão de banco quando não for preciso.
- `parecer.texto`: em 2 ou 3 frases, o que funcionou, o que reprovou e o que falta.
- Cada caso: `origem` (de onde vem a regra: critério, comentário da PO, reprovação anterior, ADICIONADO + motivo), `cenario` (o que foi feito), `esperado` (com a conta) e `obtido`.
- **Caso FALHOU** — sempre preencher `passos` (lista para reproduzir), `impacto` (o que isso causa para o usuário), `producao` (igual/diferente/não se aplica) e `video` (nome do vídeo do bug). Isso vira o bloco "Por que reprovou".
- **BLOQUEADO / NÃO TESTÁVEL** — preencher `motivo`.
- **Reprovações da tarefa** — título do problema "Reprovação <nn> - <explicação curta> (caso X)", numeração seguida do "Motivo Reprovação" do Jira, em ordem; vídeo `reprovação <n>.webm`.
- **Problemas** — `escopo` ("da tarefa" / "fora da tarefa"), `gravidade`, `onde`, `passos`, `esperado`, `obtido`, `impacto`, `producao`, `video`.
Responder ao usuário com o resumo: parecer, o que falhou (com número/nota e conta), **todos os bugs encontrados — inclusive os fora da tarefa** —, pontos para a PO e o caminho do PDF.
