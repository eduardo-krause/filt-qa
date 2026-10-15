---
name: compartilhar-regras
description: Envia para a equipe as regras do sistema Filt e os critérios de validação que a pessoa confirmou (anotações de fluxos-novos.md e decisões da conversa), abrindo um Pull Request no repositório do plugin para o mantenedor revisar. Só roda quando a pessoa digita /compartilhar-regras.
disable-model-invocation: true
---

# Compartilhar regras com a equipe

Cada pessoa aprende regras do sistema durante as validações. Esta skill junta o que a pessoa confirmou e abre um **Pull Request** no repositório do plugin. O **mantenedor revisa os PRs na sexta** e publica; na segunda todos recebem. Ninguém edita a `master` direto.

**Envio automático:** toda sexta 09:00 o `scripts/envio_automatico.py` (agendado pelo `checar_config.py` do validar-tarefa-filt) abre sozinho um PR com as linhas novas do `fluxos-novos.md` (em `contribuicoes/`), sem Claude. As linhas já enviadas ficam em `~/.claude/filt-qa/envio-auto-estado.json`; `python scripts/envio_automatico.py pendentes` mostra o que ainda falta. Esta skill é o envio manual: para mandar antes ou escolher o que vai — no Passo 1, pular o que o `pendentes` não lista mais (já foi no automático).

Script: `scripts/compartilhar.py` (na pasta desta skill). Leia `CONTRIBUINDO.md` na raiz do repositório se precisar de exemplos.

## O que pode entrar
- **Fato do sistema confirmado funcionando**: passo de tela, campo obrigatório, mensagem exata, id de campo, rota, tabela/coluna onde o dado grava, cálculo conferido no banco. → `regras-sistema-filt/referencias/<rotina>.md` (ou `fluxos-de-tela.md`).
- **Regra de negócio confirmada pela pessoa** (`[regra]`: cálculo, validação/bloqueio, prazo, mudança de situação, o que é permitido em cada estado): só entra se a pessoa respondeu como a regra é. Regra de negócio anotada como `[fato]` ou deduzida da tela sem essa resposta **não entra**: perguntar à pessoa antes. → `regras-sistema-filt/referencias/<rotina>.md`.
- **Critério de julgamento decidido pela pessoa**: o que é ou não é bug, o que não vira ponto para a PO, como registrar no relatório (ex.: "lote vencido com saldo deve aparecer"). → `validar-tarefa-filt/SKILL.md`, seção **Critérios de julgamento** (ou `referencias/layout-e-design-system.md` / `relatorio.md` quando for sobre isso).
- **Não entra**: hipótese ou dúvida (fica no relatório), qualquer coisa só daquela tarefa, e **nenhum dado pessoal ou de cliente**: id de tarefa (NMTZ), nome/número de base ou banco, CPF, CNPJ, e-mail, senha, host, nome de pessoa, nome de empresa cliente. Escrever a regra de forma genérica ("item sem controle de lote", não "item 30 da base X").

## Passo 1 — Levantar o que compartilhar
1. Ler `~/.claude/filt-qa/fluxos-novos.md` (blocos ainda sem a marca "enviado no PR").
2. Somar as regras que a pessoa ensinou **nesta conversa** (correções do tipo "isso não é bug", "deve aparecer sim", "ignora essa regra").
3. Para cada uma: classificar (**fato**, **regra** ou **critério**), escrever em uma ou duas frases genéricas e indicar o arquivo de destino.
4. Mostrar a lista numerada à pessoa e **esperar o ok** (ela pode tirar ou corrigir itens).

## Passo 2 — Preparar a cópia de contribuição
```bash
python compartilhar.py preparar
```
Devolve a `pasta` (cópia do repositório só para contribuição, em `~/.claude/filt-qa/contrib-filt-qa`) e o `branch` novo, criado a partir da `master` atual. **Editar só dentro dessa pasta** — nunca no plugin instalado (`~/.claude/plugins/...`).

## Passo 3 — Escrever as regras nos arquivos
- Ler o arquivo de destino antes e encaixar a regra na seção da rotina, no mesmo estilo (listas curtas, ids entre crases).
- **Já existe igual** → não repetir. **Já existe parecida** → completar a existente em vez de criar outra.
- **Contradiz uma regra que já está lá** → **não apagar a antiga**: acrescentar a nova logo abaixo marcada com `> CONFLITO:` e explicar no PR. O mantenedor decide.
- Rotina nova sem arquivo → criar `regras-sistema-filt/referencias/<rotina>.md` e acrescentar a linha na tabela do `regras-sistema-filt/SKILL.md`.
- Não mexer em `plugin.json`/`marketplace.json` (versão é do mantenedor) nem em scripts, a não ser que a pessoa peça e entenda que o mantenedor vai revisar.

## Passo 4 — Conferir e enviar
```bash
python compartilhar.py varrer            # dados proibidos + sintaxe; corrigir o que aparecer
python compartilhar.py enviar --titulo "Regras: <resumo curto>" --corpo <arquivo.md>
```
O corpo do PR (arquivo `.md` na pasta de rascunho) segue este modelo, uma entrada por regra:
```
## Regras enviadas
### 1. <título curto> — fato | regra | critério
- **Regra:** <texto como ficou no arquivo>
- **Arquivo:** <caminho>
- **Como foi confirmada:** <rotina e o que foi visto, com data; sem id de tarefa nem base>
- **Quem decidiu:** a própria pessoa | PO | observado no sistema

## Conflitos
<regra antiga × nova, ou "nenhum">
```
O `enviar` repete a varredura, faz commit e push do branch e abre o PR (`gh`). Se a pessoa não tiver `gh`/permissão, ele devolve um **link de issue já preenchida** (plano B) e salva o texto em `~/.claude/filt-qa/`; passar o link para a pessoa abrir no navegador.

## Passo 5 — Fechar
- Marcar no `fluxos-novos.md`, acima de cada bloco enviado: `> enviado no PR <link> em <dd/mm/aaaa>`.
- Responder com o link do PR e lembrar que ele entra na publicação depois da revisão de sexta.

## Regras invioláveis
1. Nunca enviar para a `master`, nunca fazer merge, nunca publicar versão — isso é do mantenedor.
2. Nunca enviar dado pessoal ou de cliente (a varredura bloqueia, mas escrever genérico desde o início).
3. Só regra confirmada funcionando ou decisão explícita da pessoa. Na dúvida, perguntar.
