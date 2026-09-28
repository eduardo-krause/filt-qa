# Validador de tarefas do Filt

Plugin do Claude Code que valida tarefas do Jira (NMTZ) no ERP Filt: lê a tarefa, monta o plano de testes, testa pela tela, confere no banco e entrega um PDF com o parecer.

## Como instalar (só uma vez)

**1. Aceite o convite do GitHub**
Você vai receber um e-mail do GitHub convidando para o repositório `filt-qa`. Clique em **Aceitar convite**.

**2. No Claude Code, cole estes dois comandos (um de cada vez) e aperte Enter**

```
/plugin marketplace add eduardo-krause/filt-qa
```
```
/plugin install filt-qa@filt-qa
```

Se abrir uma janela do GitHub pedindo login, entre com a conta que recebeu o convite.

Pronto. Não precisa instalar mais nada.

## Como usar

No Claude Code, digite **`/validar-tarefa`** e aperte Enter. O validador pergunta qual é a tarefa, o endereço do ambiente de teste (AT) e a base, e começa a partir daí.

O validador só entra em ação quando você digita `/validar-tarefa`. Se escrever só "valida a tarefa...", ele não é acionado.

**Na primeira vez**, o validador prepara o seu computador sozinho (instala o que falta e deixa a atualização automática agendada) e pergunta os **seus** dados de acesso: login do ERP e acesso ao banco. Esses dados ficam guardados só no seu computador e nunca são compartilhados.

Depois disso é só pedir as validações. As atualizações do validador chegam sozinhas toda semana.

## Dúvidas ou sugestões

Fale com o responsável pelo validador.
