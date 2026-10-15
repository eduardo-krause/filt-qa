# Como compartilhar regras do sistema

O validador fica melhor a cada regra que alguém da equipe confirma. Qualquer pessoa pode mandar regras; o mantenedor revisa e publica.

## Como mandar
**Não precisa fazer nada:** toda **sexta às 09:00** (ou no próximo login, se o computador estiver desligado) o envio automático abre um Pull Request com as anotações novas do seu `fluxos-novos.md`. O agendamento é instalado sozinho na primeira validação com o plugin atualizado. Log em `~/.claude/filt-qa/envio-auto.log`.

Para mandar antes, ou escolher o que vai, use o envio manual:
1. Durante as validações, o validador anota o que você confirmou em `~/.claude/filt-qa/fluxos-novos.md`. Quando você corrige o validador ("isso não é bug", "deve aparecer sim"), isso também é uma regra.
2. Quando quiser (sugestão: no fim da validação), digite **`/compartilhar-regras`** no Claude Code.
3. O validador mostra a lista do que vai mandar. Confira e dê o ok.
4. Ele abre um **Pull Request** no GitHub com as regras e devolve o link. Não precisa saber git.

Se você ainda não tem o GitHub CLI com login (`gh auth login` e `gh auth setup-git`, veja o README), o validador devolve um link de *issue* já preenchida: é só abrir e clicar em enviar.

## O que é uma boa regra
- **Confirmada**: você viu funcionando na tela e, se for o caso, no banco. Dúvida não é regra; fica no relatório.
- **Genérica**: vale para qualquer base. Escreva "item sem controle de lote", não "o item 30 da base do fulano".
- **Curta e exata**: rota, id do campo, mensagem copiada da tela, tabela/coluna.

Três tipos:

| Tipo | Exemplo | Vai para |
|---|---|---|
| **Fato do sistema** | "Cadastro de item: o campo GTIN recusa dígito verificador inválido; o Diverso aceita qualquer texto." | `regras-sistema-filt` |
| **Regra de negócio** (só depois que a pessoa confirmou) | "O vencimento das parcelas não pode passar da Data de Pagamento do pedido." | `regras-sistema-filt` |
| **Critério de julgamento** | "Lote vencido com saldo deve aparecer na seleção; usar ou não é decisão do cliente — não reprovar." | `validar-tarefa-filt` (Critérios de julgamento) |

## O que nunca vai
Id de tarefa (NMTZ), nome ou número de base/banco, CPF, CNPJ, e-mail, senha, endereço de servidor, nome de pessoa ou de empresa cliente. O `/compartilhar-regras` e o envio automático conferem isso antes de enviar: o manual bloqueia; o automático segura só a linha com o dado (ela fica "retida" no log até você corrigir a anotação).

## O que acontece depois
- **Sexta:** o mantenedor revisa os PRs (aprova, ajusta ou recusa) e junta tudo na `master`.
- **PR do envio automático** (`Regras (envio automático): ...`): traz as anotações cruas em `contribuicoes/<pessoa>-<data>.md`. Antes do merge, o mantenedor pede ao Claude para integrar: cada linha vai para a referência certa (`[fato]` → `regras-sistema-filt/referencias`, `[critério]` → Critérios de julgamento, `[regra]` só se veio confirmada pela pessoa), o que já existe é descartado e o arquivo de `contribuicoes/` é apagado no mesmo PR.
- A publicação semanal sobe a nova versão; **na segunda** todos recebem pela atualização automática.
- Se a sua regra contradiz uma que já existe, ela vai marcada como **CONFLITO** e o mantenedor decide qual fica.
