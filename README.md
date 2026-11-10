> **Este plugin foi substituído pelo [filt-qa-auto](https://github.com/eduardo-krause/filt-qa-auto)** (`/teste-automatizado-filt`). Para migrar, mande o link dele ao Claude Code e peça para instalar — a skill `migrar-para-filt-qa-auto` cuida do resto.

# Validador de tarefas do Filt

Plugin do Claude Code que valida tarefas do Jira (NMTZ) no ERP Filt: lê a tarefa, monta o plano de testes, testa pela tela, confere no banco e entrega um PDF com o parecer.

## Como instalar (só uma vez)

**1. Aceite o convite do GitHub**
Você vai receber um e-mail do GitHub convidando para o repositório `filt-qa`. Clique em **Aceitar convite**.

**2. No Claude Code, cole estes dois comandos (um de cada vez) e aperte Enter**

```
/plugin marketplace add https://github.com/eduardo-krause/filt-qa.git
```
```
/plugin install filt-qa@filt-qa
```

Se abrir uma janela do GitHub pedindo login, entre com a conta que recebeu o convite.

> **Deu "HTTPS authentication failed"?** O computador ainda não tem login no GitHub. Faça uma vez, fora do Claude Code, e depois repita o passo 2:
> - **Windows:** instale o GitHub CLI (`winget install GitHub.cli`), abra um terminal novo e rode `gh auth login` e depois `gh auth setup-git`.
> - **Linux/WSL:** `sudo apt install gh`, depois `gh auth login` e `gh auth setup-git`.
>
> No `gh auth login`, escolha: GitHub.com → HTTPS → Yes → Login with a web browser, e cole o código no navegador.

Pronto. Não precisa instalar mais nada. Funciona no **Windows**, no **Linux** e no **WSL**.

## Como usar

No Claude Code, digite **`/validar-tarefa-filt`** e aperte Enter. O validador pergunta qual é a tarefa, o endereço do ambiente de teste (AT) e a base, e começa a partir daí.

O validador só entra em ação quando você digita `/validar-tarefa-filt`. Se escrever só "valida a tarefa...", ele não é acionado.

**Na primeira vez**, o validador prepara o seu computador sozinho (instala o que falta e deixa a atualização automática agendada) e pergunta os **seus** dados de acesso: login do ERP e acesso ao banco. Esses dados ficam guardados só no seu computador e nunca são compartilhados.

Depois disso é só pedir as validações. As atualizações do validador chegam sozinhas toda semana.

## Compartilhar o que você aprendeu

Confirmou uma regra do sistema ou corrigiu o validador numa validação? Digite **`/compartilhar-regras`**. Ele junta o que você confirmou e abre um Pull Request para o mantenedor revisar (as revisões são às sextas). Detalhes em [CONTRIBUINDO.md](CONTRIBUINDO.md).

## Dúvidas ou sugestões

Fale com o responsável pelo validador.
