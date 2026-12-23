---
name: validar-tarefa-filt
description: Valida uma tarefa do Jira (NMTZ-XXXX) de ponta a ponta no ERP Filt/Nimitz — lê a tarefa e o Confluence, monta o plano com TODOS os casos de teste, executa pela tela no AT da própria tarefa, confere no banco e gera o PDF com parecer. Só roda quando a pessoa digita /validar-tarefa-filt.
disable-model-invocation: true
---

# Validar tarefa do Filt

> **Plugin substituído.** O `filt-qa` não recebe mais atualizações; o substituto é o **filt-qa-auto** (`/teste-tarefa`). Antes de qualquer coisa, avisar a pessoa e perguntar se quer migrar agora (seguir a skill `migrar-para-filt-qa-auto` deste plugin — leva poucos minutos e mantém config e histórico). Se ela preferir validar esta tarefa antes, seguir normalmente e lembrar da migração no fim.

Scripts na pasta `scripts/` deste skill (rodar com Bash a partir dela).

## Referências (ler só quando precisar)
Ficam em `referencias/` na pasta deste skill. **Não carregar de antemão**; ler o arquivo quando a situação aparecer:
| Arquivo | Quando ler |
|---|---|
| `primeira-vez.md` | `python checar_config.py` não deu `ok: true` (máquina ou dados da pessoa ainda não preparados) |
| `layout-e-design-system.md` | a tarefa cria ou altera tela/componente (Figma, Design System, caixa dos textos, resoluções) |
| `producao.md` | precisa comparar um bug/alerta com produção (regra 6) |
| `relatorio.md` | Passo 6, ao montar o `dados.json` e gerar o PDF |

## Passo inicial — Conferir a preparação
Rodar `python checar_config.py` (na pasta `scripts`; no Linux/WSL, `python3`). Se der `ok: true`, seguir para o Passo 0. Se não, ler `referencias/primeira-vez.md` e preparar a máquina e os dados da pessoa antes de tudo.

## Sessão por tarefa (sempre)
Comece **todo** comando com a variável da tarefa: `export FILT_QA_TAREFA=NMTZ-XXXX && node run.js ...` (ou `FILT_QA_TAREFA=NMTZ-XXXX python db.py ...`).
Cada tarefa tem **sessão, porta do navegador e perfil próprios** (`~/.claude/filt-qa/sessoes/<tarefa>.json`), então duas validações ao mesmo tempo não se misturam. O `login` recusa se a tarefa do argumento for diferente da variável. Sem a variável, os scripts usam a sessão "padrao" — só para teste rápido.

## Passo 0 — Antes de começar, SEMPRE pedir à pessoa
Mesmo que o comando venha com argumento, confirmar/pedir (uma pergunta só, as três coisas juntas) e **não começar sem as três**:
1. **A tarefa no Jira** (link ou chave `NMTZ-XXXX`) — é de onde saem os casos de teste e o entendimento do que foi feito.
2. **A URL do AT** da tarefa (ex.: `https://erp-homologacao-nmtz-<N>.viasoftcloud.com.br/...`). Não deduzir a URL pelo número da tarefa.
3. **Qual base (empresa do login) usar** nesse AT (ex.: `AT: nmtz-<N>`). Não deduzir; usar exatamente a que a pessoa informar (passar no login como `"base"`).

Se a URL do AT citar outra demanda (número `nmtz-` diferente da tarefa), não usar: avisar a pessoa e pedir a URL certa.

> **Lembrete:** a base da validação é o campo **"Casos de testes"** do Jira (`customfield_10050`): **todos** os casos dele são validados, com a mesma numeração. Depois, se ao entender a demanda, perceber que falta validar alguma coisa (critério sem caso, fluxo impactado que ninguém listou, cancelamento/exclusão/devolução, permissões, telas que exibem o dado), **adicionar esses casos** ao plano — marcados como "ADICIONADO" com o motivo.

## Regras invioláveis
1. **Só o AT da própria tarefa**: ambiente `erp-homologacao-nmtz-<N>`, empresa `AT: nmtz-<N>`, banco `CLIENTE_<id>` capturado no login. **Nunca** logar, abrir tela ou consultar banco de AT de outra demanda — nem para teste do agente. **Exceção:** quando a própria pessoa indicar outro ambiente/base para a validação (ex.: homologação geral com uma base dela, ou o AT do épico pai conferido no Jira), usar exatamente o que ela informou.
2. **Se o AT da tarefa der problema** (ambiente fora do ar, empresa sumiu do login, banco inexistente, login falha): **parar e reportar ao usuário** o problema, dizendo que ele precisa corrigir o AT. Não contornar, não procurar outro AT.
3. **Validar TODOS os casos do campo "Casos de testes" da tarefa** (`customfield_10050`), um a um, com o **mesmo número e título do Jira**, inclusive os "casos de risco" do fim do campo. Os valores do caso (fórmula fixa 100, 10 un × 80,00 etc.) são os do Jira, não substituir por outros. Caso que não dá para executar como está escrito fica com status e motivo (nunca some do relatório); caso cujo esperado diverge da descrição/critério vira ponto para a PO. Depois, conferir descrição, critérios de aceite, plano de testes e decisões da PO nos comentários. Nenhum fica sem status. Campo vazio → avisar a pessoa e montar os casos pelos critérios. **O que estiver faltando validar, adicionar** (seção de casos adicionados, com motivo) — não substitui os da tarefa.
4. **Acesso total dentro do sistema no AT da tarefa** (cadastrar, lançar, emitir, cancelar, excluir) — não precisa pedir a cada ação. **Emitir documento fiscal é permitido**; o único impedimento é a configuração de DF-e estar com ambiente **PRODUÇÃO** (as bases são backups de clientes — emitir em produção gera documento real). Antes de emitir, rodar `python checar_dfe.py` (ou `--producao`): se qualquer NF-e/NFC-e/CT-e/MDF-e estiver `PRODUCAO`, **não emitir** e avisar o usuário. **Nunca alterar** a configuração de DF-e. O `acoes` bloqueia salvar em rotina fiscal sem essa conferência, e o `salvar` alerta se o modal de transmissão mostrar Produção. Escrita direta no banco só em último caso e com o usuário sabendo.
5. **Nunca adicionar nada na tarefa do Jira** (nem comentário, anexo, edição, transição de status ou worklog). O Jira é só leitura. Publicar no Confluence só com confirmação do usuário.
6. **Todo bug encontrado deve ser reportado ao usuário, mesmo que não seja da tarefa testada** (ex.: comportamento errado em outra rotina percebido durante o teste). No relatório, marcar o escopo: "da tarefa" ou "fora da tarefa".
   **Todo alerta/bug e todo ponto para a PO que não dependa do que a tarefa criou deve ser reproduzido em produção** (bases de teste liberadas — ver `referencias/producao.md`; pela tela, nunca escrita direta no banco) e registrado como "Produção: igual" ou "Produção: diferente". Se **acontece em homologação e não em produção**, tratar como **possível regressão da tarefa** (reclassificar para "da tarefa" e apontar para correção). Antes, conferir se a própria tarefa já está publicada em produção (ex.: rótulo novo da tela) — se não estiver, deixar claro que produção mostra o comportamento anterior à tarefa.
7. **Erro grotesco que trava os testes → parar e reportar na hora.** Se a funcionalidade principal nem funciona (tela não abre, erro ao salvar, fluxo básico quebrado, dado totalmente errado), não continuar os demais casos: reportar imediatamente com evidência (passo, mensagem, valores da tela/banco) e parecer NÃO APROVAR. Os casos não executados ficam BLOQUEADO.
8. **Sempre priorizar o que já existe na base** (itens, pessoas, naturezas, notas, pedidos etc.): antes de qualquer cadastro, procurar na base algo que sirva ao cenário. **Criar só em último caso**, quando não houver mesmo como testar com o existente (ex.: item sem histórico para conta exata de custo/médio) — e dizer no plano por que foi preciso.
9. **Front-end segue o protótipo do Figma e o Design System** (ver `referencias/layout-e-design-system.md`). **Só reprovar por front se a tela/componente for da tarefa testada.** Divergência de layout em tela que não é da tarefa → reportar como "fora da tarefa", sem reprovar. Se o próprio protótipo parecer errado (contradiz o Design System, a regra de negócio ou outra tela), não reprovar o dev por seguir o protótipo: apontar a inconsistência do protótipo para o usuário decidir.

10. **Regra de negócio sempre passa pela pessoa.** Regra de negócio = o que o sistema deve ou não deve fazer: cálculo, validação/bloqueio, mensagem de regra, prazo, situação/status que muda, o que é permitido em cada estado (ex.: "o vencimento não pode passar da data de pagamento", "editar pedido aprovado volta para Pendente", "a trava libera em 3 min"). Sempre que surgir uma regra que eu ainda não tenho confirmada (nova, diferente da anotada, ou que eu esteja deduzindo do comportamento da tela) — inclusive para decidir se algo é bug —, **parar os testes e perguntar à pessoa** como a regra é, mostrando o que observei. Só seguir e só gravar a regra depois da resposta. Nunca alterar uma regra já anotada sem a pessoa confirmar. **Fluxo de tela não precisa perguntar** (onde fica o botão, passos, campos, rota, tabela onde grava): esse continua sendo anotado sozinho.

## Critérios de julgamento (o que é e o que não é bug)
- **ID do item:** a tela de item não mostra ID_ITEM/ID_ITEM_FILIAL; é o padrão.
- **Total Filial em Contas a Receber/Pagar:** R$ 0,00 na tela com o total no PDF/XLS é o comportamento já existente.
- **Manifestação NF-e, filtro "Sem entrada":** deve listar só as notas sem entrada; listar as que já tiveram é bug.
- **CT-e de entrada com Saída:** o filtro Tipo do Frete iniciar em "Todos" é aceito.
- **Item atendido por similar com conversão:** o saldo "Sem Ordem" usa a Qtd Restante da tela do pedido.
- **Comportamento igual em produção** fora do escopo da tarefa não reprova: registrar como observação.
- **Leitura sem pedir:** ler arquivos, buscar, consultar banco (homologação ou produção, só leitura) e explorar a tela não precisa de confirmação. Editar código/arquivo fora do fluxo de validação precisa.
- **Ação que "não fez nada" pode ter aberto outra aba:** gerar nota, imprimir, abrir cadastro e afins costumam abrir o resultado em nova aba (ex.: GERAR NOTA da venda entrega futura abre a nota, que é gerada pela rotina da nota). O `run.js` avisa `ABA NOVA [n]`; passo próprio que captura rede/toasts tem que olhar `p.context().pages()`, não só a aba atual. Antes de reprovar "não gera/não abre", conferir as abas abertas e seguir o fluxo na aba nova (`"_aba":n`) até o fim.
- **Estado intermediário não é bug:** se atrás de um aviso/diálogo a tela mostra um estado provisório, mas o resultado final fica certo (Cancelar volta, Continuar aplica), não reportar. Só reportar se causar efeito real (gravar, imprimir, perder dado).
- **Cancelar só limpa a tela:** em tela de processo, Cancelar limpa o que foi preenchido (com confirmação quando há dados) e não navega para outra rotina; com a tela vazia, não fazer nada é correto. Se o critério pedir "voltar para a rotina anterior", ignorar essa parte (não é falha nem ponto para a PO): caso OK, citando que ela não se aplica.
- **Impressão física fica com a pessoa:** o validador não envia impressão real (impressora SPOOLER imprime de verdade na máquina dela). Testar o envio com resposta simulada no navegador (o que foi enviado, sucesso, duplo clique, erro) e marcar o caso "papel × pré-visualização" como NÃO TESTÁVEL com o motivo "conferência física fica com a pessoa". Não é ponto para a PO.
- **Conteúdo extenso do cadastro não reprova:** nome/descrição longa que não cabe no layout (ex.: etiqueta) e empurra ou corta outros campos fica com o cliente, que valida o próprio cadastro/layout. Registrar como observação no caso (OK, "desconsiderado — cliente valida"), sem número de reprovação nem vídeo. Erro, travamento ou dado errado continuam reprovando.
- **Permissão se valida pela tela:** sem o botão/menu o usuário não aciona; rota direta caindo em `/401` é o esperado. API aceitar chamada direta sem permissão não é reprovação.
- **Hyperlinks, caixa dos textos, campo desabilitado e resoluções de tela:** regras em `referencias/layout-e-design-system.md`.
- **Casas decimais de quantidade em relatório:** "padronizar as casas decimais da quantidade" = exibir o número de casas configurado para a **unidade de medida** do item (ver `../regras-sistema-filt/referencias/apontamento-producao.md`). Conferir em **todas as camadas** da rotina (listagem em tela, formulário, PDF e CSV); divergência numa delas reprova. Valores monetários seguem com 2 casas.

## Credenciais de acesso ao sistema
Cada pessoa tem o **próprio** `~/.claude/filt-qa/config.json` (modelo: `config.example.json` na raiz do plugin; nunca vai para o repositório). Usuários em `erp.usuarios`:

| Usuário | Quando usar |
|---|---|
| `principal` | padrão, todas as validações |
| `secundario` | tarefas de **controle de acesso/permissões**: validar o que o usuário com perfil diferente vê/não vê e comparar com o principal |

```bash
node run.js login '{"tarefa":"NMTZ-XXXX","url":"<URL do AT>","base":"<base informada>"}'                           # principal
node run.js login '{"tarefa":"NMTZ-XXXX","url":"<URL do AT>","base":"<base informada>","usuario":"secundario"}'    # secundário (troca de sessão no mesmo navegador)
```
Banco de homologação: `config.json` → `db` (acesso via `db.py`, sempre no banco do AT da tarefa).

## Passo 1 — Entender a tarefa
- `getJiraIssue` (cloudId `nimitz.atlassian.net`) com `fields: ["summary","description","customfield_10050","customfield_10049","status","comment","attachment","issuelinks"]` (`customfield_10050` = **Casos de testes**, `customfield_10049` = Plano de Testes), `expand: "changelog"` (histórico de reprovações/status) e `responseContentFormat: "markdown"`.
- Ler os links de "Como usar"/Confluence da descrição e buscar páginas da rotina (`searchConfluenceUsingCql`, ex.: `text ~ "Formação de Preço"`). Usar como fonte de regra de negócio; em conflito vale o critério de aceite e a PO.
- Ler a skill **regras-sistema-filt** (fluxos de tela já confirmados, tabelas do banco e regras de negócio observadas) — carregar as referências da rotina da tarefa.
- **Tarefa que já foi reprovada antes (reteste):** levantar **todas as reprovações anteriores** — comentários de reprovação, anexos de bug (vídeos/prints), relatórios anteriores em Downloads (`<NMTZ> - Relatorio de Testes.pdf`), histórico de status/transições. Cada reprovação vira um caso no plano ("Reprovação de dd/mm: ...") e precisa ser validada como corrigida, além de todos os casos originais da tarefa (a correção pode ter quebrado o que funcionava).

## Passo 2 — Plano de testes (aprovação do usuário)
- **Primeiro os casos do campo "Casos de testes"**: todos, com o número do Jira (Caso 01, 02…), origem "Caso de Teste NN do Jira" e os dados que o caso traz. Contar os casos do campo e conferir que o plano tem a mesma quantidade.
- Depois cruzar com descrição, critérios, plano de testes e comentários: o que já está coberto por um caso do campo não duplica; o que faltar entra como ADICIONADO (A1, A2…), com a origem (ex.: "Critério 3.1", "Comentário PO 21/09").
- Para cada um: cenário concreto, dados de entrada, **resultado esperado calculado** (números exatos quando houver conta) e como conferir no banco.
- **Adicionar o que estiver faltando validar** (critério sem caso, fluxo vizinho impactado: cancelamento, exclusão, devolução, venda futura, CT-e, permissões, outras telas que mostram o dado) — marcar como ADICIONADO com o motivo. Os adicionados também entram no parecer.
- Mostrar o plano e **esperar o ok do usuário** antes de executar.

## Passo 3 — Ambiente
```bash
node browser.js start
node run.js login '{"tarefa":"NMTZ-XXXX","url":"<URL do AT informada pela pessoa>","base":"<base informada pela pessoa>"}'     # grava a sessão da tarefa (base, banco CLIENTE_x)
```
Se retornar `PROBLEMA NO AT DA TAREFA`, parar e reportar (regra 2).
**Reaproveitar** itens, pessoas e demais cadastros que já existem na base (procurar no banco/tela os que servem ao cenário). Criar cadastro novo só se for realmente necessário (regra 8).
Antes da primeira emissão de documento fiscal: `python checar_dfe.py` (lê `CONFIGURACAO_DOCUMENTO_FISCAL_ELETRONICO`: NFE/NFCE/CTE/MDFE_AMBIENTE) ou, em base sem banco liberado, `node run.js checar_dfe_tela '{}'` (lê as abas da tela `/fiscal/configuracao-dfe`). Só emite se nenhum estiver em Produção. **A trava fica dentro do `salvar`**: qualquer passo que salve em rotina fiscal é bloqueado sem essa conferência, inclusive os passos próprios. Nunca alterar essa configuração.

## Passo 4 — Executar pela tela
Passos genéricos (valem para qualquer tela):
```bash
node run.js abrir   '{"rota":"/nota/nota-fiscal","novo":true}'        # rotas: menus-by-user / regras-sistema-filt
node run.js retrato '{}'                                               # campos+valores, botões, diálogos, obrigatórios, tabelas (texto)
node run.js acoes   '{"acoes":[{"ac":["Natureza de Operação","COMPRA DE MERCADORIA"]},{"moeda":["Valor Unitário",100]},{"salvar":true}]}'
```
Ações de `acoes`: `ac`, `dd`, `texto`, `moeda` (casas 2; desconto unitário 5), `moedaId`, `clicar`, `clicarXY`, `tecla`, `salvar`, `acerto`, `docRef`, `menu`, `confirmar`, `esperar`, `print` (detalhes no topo de `steps/acoes.js`).
- Tela desconhecida: `retrato` primeiro, depois agir. Para fluxos longos/repetitivos, escrever um passo próprio `.js` (exporta `async (p, args, lib, ctx)`) e rodar `node run.js caminho/passo.js '{...}'`.
- `salvar` devolve `status`: `salvo`, `acerto_financeiro` (→ ação `acerto`), `campos_obrigatorios` (lista do que falta).
- `dados.json` (e prints/vídeos, quando pedidos) ficam na pasta de trabalho da tarefa: `config.json` → `pastaTrabalho` (padrão `~/.claude/historico-validacoes/<tarefa>/`), **fora do skill**.
- Passos prontos e reutilizáveis em `scripts/passos/` (nota de entrada/saída, nota com documento referenciado, CT-e, editar/excluir CT-e, menu da nota, cadastro de item, consulta estoque, API com token, `v.py` para conferir médio). Rodar com `node run.js passos/js.js '{"file":"<caminho absoluto do passo>", ...}'`. Script específico de uma tarefa vai para a pasta de trabalho dela, não para o skill. **Antes de escrever um passo novo, conferir se já existe um aqui** (os argumentos estão no topo de cada arquivo):
  | Passo | Para quê |
  |---|---|
  | `nota_data.js` | nota pela tela com data de entrada retroativa + acerto (espera o Adicionar habilitar; fecha a confirmação Sefaz sem enviar) |
  | `duplicata.js` | acerto em Duplicata: forma de parcelamento, vencimentos de cada parcela, concluir |
  | `compra_futura.js` | compra para recebimento futuro (terceiros) com duplicata |
  | `nota_terceiro_ref.js` | nota de terceiros com documento referenciado (remessa de compra futura, devolução de terceiros) |
  | `chave.js` | chave de acesso fictícia com DV válido |
  | `pedido_compra.js` / `solicitacao_entrega.js` | pedido de compra; solicitação de entrega e aprovação |
  | `estoque_detalhe.js` / `estoque_lupa.js` | Consulta Estoque/Movimentação: cards do detalhe (olho) e lupas dos saldos pendentes |
  | `link_nova_aba.js` | clicar num hyperlink e conferir a nova aba |
  | `pessoa_cnpj.js` | cadastro de Pessoa pelo CNPJ (Receita) |
  | `exportar_xml.js` / `importacao_xml.js` | exportar XML de nota própria; importar XML real (com vínculo a pedido) até salvar |
  | `grupo_permissao.js` | ligar/desligar ações de um menu no Grupo de Usuários |
  | `tela_texto.js` | texto da tela a partir de um marcador (onde um assistente parou), sem imagem |

### Sem vídeo e sem print (padrão)
**Não gravar vídeo nem tirar print**, nem de bug, a menos que a pessoa peça (gastam muitos tokens). Os scripts já não tiram print sozinhos: `retrato`, `abrir`, `acoes` e os `passos/` só salvam imagem quando recebem `print`/`nome`. Para enxergar a tela, usar a saída em texto do `retrato` (campos, botões, diálogos, toasts, tabelas). A evidência de bug é o passo a passo, a mensagem exata e os valores da tela/banco.
- **Olhar a tela em imagem (para mim, não como evidência)** só quando o texto não basta — senão a qualidade cai:
  - **layout/front de tela da tarefa** (posição, alinhamento, sobreposição, campo vazio × "—", resoluções): sempre conferir em imagem;
  - **ação que falhou ou tela que não reagiu sem explicação no texto** (carregando sem fim, modal/tutorial por cima, painel de obrigatórios cobrindo botão, acordeão fechado): uma imagem antes de tentar de novo;
  - **tela desconhecida** em que o `retrato` não acha o controle (⋮, seta de card, ícone sem texto).
  Fora disso — conferir valor, data, fornecedor, linhas de lupa, status depois de salvar — usar `retrato`/`passos/tela_texto.js` e o banco; não abrir imagem só "por garantia". O print vai para a pasta de trabalho com `"print":"<nome>"` e não entra no relatório.
- **Numeração das reprovações:** seguir a contagem do campo "Motivo Reprovação" do Jira. Reprovação anterior que continua mantém o número dela; as novas continuam a sequência (ex.: Jira tem 01 a 08 → novas são 09, 10...). Um número por bug (mesma causa em vários casos = uma reprovação só). No relatório, cada reprovação vira **"Reprovação <nn> - <explicação curta> (caso X)"** no título do problema, e o caso reprovado leva "· Reprovação <nn>" na origem.
- **Se a pessoa pedir vídeo** (de um bug ou dos casos), gravar só o que ela pediu:
```bash
node gravar.js start "reprovação <n>" NMTZ-XXXX     # bug da tarefa; fora da tarefa: bug-fora-da-tarefa-<resumo>; caso: caso-<n>-<resumo>
node run.js acoes '{...}'                        # passos que reproduzem
node gravar.js stop                              # gera <pastaTrabalho>/<tarefa>/videos/<nome>.webm + cópia em ~/Videos/<número>/
```
  A cópia vai para `~/Videos/<número da tarefa>/` (só o número da chave NMTZ). A pessoa pode ter os próprios vídeos lá — conferir antes e nunca sobrescrever arquivo existente. Citar o vídeo no bug do relatório e informar a pasta na resposta final.
- **Se a pessoa pedir print**, passar `"print":"<nome>"` (ou `retrato '{"nome":"<nome>"}'`) e só abrir a imagem se for preciso.

### Subagente para tarefas repetitivas
Para gastar menos, repetições podem ir para um subagente (ferramenta Agent, `model: "sonnet"`), que devolve só o resultado. **Regras:**
- **Só para trabalho repetitivo:** o mesmo fluxo várias vezes, mudando só os dados (ex.: lançar 6 notas iguais variando valor/quantidade, cadastrar vários itens do mesmo jeito, repetir a mesma consulta para vários registros).
- **A primeira execução é sempre minha**, na conversa principal: vejo a tela, confirmo o fluxo, ajusto o passo e confiro no banco. Só depois de funcionar comigo eu delego as repetições.
- O prompt do subagente leva: `FILT_QA_TAREFA`, a pasta dos scripts, o comando/passo exato que funcionou, a lista de dados de cada repetição, **as regras invioláveis 1, 2, 4 e 5** (só o AT da tarefa, parar se o AT der problema, DF-e, nada no Jira) e o que devolver (ex.: número/id do registro, `status` do salvar, valores lidos no banco). Nada de prints nem saídas completas de volta.
- **Bug nunca passa pelo subagente:** o prompt manda ele **parar na hora e me devolver** qualquer coisa diferente da primeira execução — erro, aviso, toast ou diálogo inesperado, campo obrigatório novo, tela diferente, valor diferente do esperado (passo o esperado de cada repetição) — **mesmo que pareça fora da tarefa ou pouco importante**. Ele não tenta contornar, não repete e não decide se é bug: devolve o passo em que parou, a mensagem exata e o `retrato` da tela naquele momento. Também devolve o que viu de estranho em outras telas pelo caminho.
- Ele usa o mesmo navegador da tarefa: **não rodar nada no navegador em paralelo** enquanto ele trabalha.
- **O julgamento é meu:** confiro no banco o que ele devolveu antes de dar status ao caso. Tudo o que ele relatar eu reproduzo na conversa principal; se for bug, sigo as regras normais (da tarefa/fora da tarefa, comparação com produção, relatório). As repetições que faltaram eu termino eu mesmo ou delego de novo só depois de entender o problema.
- **Não delegar:** primeira vez de qualquer fluxo, tela da tarefa sendo validada, layout, investigação de bug, gravação de vídeo (quando pedida), comparação com produção.

### Comparar com produção
Todo bug/alerta que não dependa do que a tarefa criou é reproduzido em produção (regra 6). Como fazer: `referencias/producao.md`.

## Passo 5 — Conferir no banco (a cada passo)
```bash
python db.py "select ... from ITEM_FILIAL_VALORES where ID_ITEM_FILIAL=<id>"
```
Só o banco do AT da tarefa; bloqueia escrita e outros bancos. Comparar **esperado × obtido** com os valores exatos. Divergência → investigar a causa (dados, regra, bug) antes de concluir.
Scripts auxiliares de uma tarefa (ex.: simulador de um cálculo) ficam na pasta de trabalho da tarefa, não no skill.

## Passo 6 — Relatório
Ler `referencias/relatorio.md` (formato do `dados.json`, como escrever cada caso e bug) e gerar:
```bash
python relatorio.py ~/.claude/historico-validacoes/NMTZ-XXXX/dados.json      # PDF em Downloads
```
Parecer **APROVAR** só com todos os casos da tarefa em OK. Responder ao usuário com o resumo: parecer, o que falhou (com número/nota e conta), **todos os bugs encontrados — inclusive os fora da tarefa** —, pontos para a PO e o caminho do PDF.

## Passo 7 — Aprendizado e encerramento
- **Regras novas desta validação** — anotar em `~/.claude/filt-qa/fluxos-novos.md`, com a data, marcando o tipo de cada linha: `[fato]` (fluxo de tela: passos, botão, campo, rota, tabela onde grava — anotar sozinho), `[regra]` (regra de negócio — **só depois que a pessoa respondeu**, conforme a regra 10; escrever como ela confirmou) ou `[critério]` (decisão da pessoa sobre o que é/não é bug ou ponto para a PO — ex.: quando ela corrige o parecer). Escrever genérico, sem id de tarefa, base, CPF ou nome de pessoa. Dúvidas ficam no relatório, não aqui.
- No fim, **sugerir `/compartilhar-regras`** para enviar essas regras à equipe (abre um Pull Request que o mantenedor revisa). As skills do plugin instalado são só leitura: nunca editar em `~/.claude/plugins/...`.
- Oferecer publicar o relatório/regras confirmadas no Confluence (só com ok). **Não comentar nem alterar nada no Jira** — o resultado vai para o usuário (resposta + PDF).
- `node browser.js stop`.
