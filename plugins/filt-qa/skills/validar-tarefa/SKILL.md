---
name: validar-tarefa
description: Valida uma tarefa do Jira (NMTZ-XXXX) de ponta a ponta no ERP Filt/Nimitz — lê a tarefa e o Confluence, monta o plano com TODOS os casos de teste, executa pela tela no AT da própria tarefa, confere no banco e gera o PDF com parecer. Só roda quando a pessoa digita /validar-tarefa.
disable-model-invocation: true
---

# Validar tarefa do Filt

Scripts em `~/.claude/skills/validar-tarefa/scripts` (rodar com Bash a partir dessa pasta).

## Passo inicial — Preparar a máquina e os dados da pessoa (primeira vez)
A pessoa só instalou o plugin; **todo o resto é feito aqui, sem pedir que ela rode comando**. Antes de qualquer validação:
1. Rodar `python configurar.py` (na pasta `scripts` do skill; **no Linux/WSL use `python3`** em todos os comandos Python deste skill). Ele instala o que falta (bibliotecas Python, Playwright, navegador, ffmpeg), descobre os caminhos, cria `~/.claude/filt-qa/config.json` e agenda a atualização semanal do plugin. Devolve um JSON com `feito`, `faltando_programas`, `avisos` e `config.faltando`.
2. Se vier `faltando_programas` (Node.js ou Git):
   - **Windows:** avisar em uma frase ("vou instalar o Node.js, que o validador usa") e instalar com o comando `winget` informado.
   - **Linux/WSL:** os comandos vêm em `precisa_sudo` e pedem a senha da pessoa, então **eu não rodo**: mostro o comando pronto e peço que ela cole no Claude Code com `!` na frente (ex.: `! sudo apt-get install -y git`). Uma linha por vez, explicando para que serve.
   Depois rodar `configurar.py` de novo. `precisa_sudo` também pode trazer o `install-deps` do navegador (bibliotecas de sistema que o Chromium precisa no Linux).
3. Se vier `avisos`: resolver (ex.: repetir a instalação do navegador). Se não conseguir, explicar em linguagem simples o que falhou.
4. **Pedir na conversa só os dados pessoais que faltam** (`config.faltando` e, se fizer sentido, `opcionais_faltando`), em uma mensagem só, dizendo para que serve cada um:
   - login do ERP: CPF e senha do usuário **principal** (e do **secundário**, se a pessoa for validar permissões);
   - banco de homologação: host, porta, usuário e senha;
   - opcionais: conta do Figma, **bases de teste dela** em produção (nomes exatos do login) e acesso somente leitura ao banco de produção.
5. Gravar as respostas **somente** em `~/.claude/filt-qa/config.json` e rodar `python checar_config.py` até `ok: true`. Confirmar para a pessoa, em linguagem simples, que está tudo pronto, sem repetir nenhuma senha.

**Regras dos dados pessoais:**
- Cada pessoa usa **as próprias** credenciais. Nunca reaproveitar dados de outra pessoa, nem pegar de outro config, memória ou histórico.
- **Nunca** escrever CPF, senha, host ou usuário de banco no plugin, no repositório, na memória, no relatório ou em mensagem de commit. Na resposta, não repetir a senha informada: confirmar só que foi salva.
- Se a pessoa não tiver algum acesso (ex.: banco de produção), deixar o campo vazio. A parte que depende dele fica NÃO TESTÁVEL, com o motivo.

## Sessão por tarefa (sempre)
Comece **todo** comando com a variável da tarefa: `export FILT_QA_TAREFA=NMTZ-XXXX && node run.js ...` (ou `FILT_QA_TAREFA=NMTZ-XXXX python db.py ...`).
Cada tarefa tem **sessão, porta do navegador e perfil próprios** (`~/.claude/filt-qa/sessoes/<tarefa>.json`), então duas validações ao mesmo tempo não se misturam. O `login` recusa se a tarefa do argumento for diferente da variável. Sem a variável, os scripts usam a sessão "padrao" — só para teste rápido.

## Passo 0 — Antes de começar, SEMPRE pedir à pessoa
Mesmo que o comando venha com argumento, confirmar/pedir (uma pergunta só, as três coisas juntas) e **não começar sem as três**:
1. **A tarefa no Jira** (link ou chave `NMTZ-XXXX`) — é de onde saem os casos de teste e o entendimento do que foi feito.
2. **A URL do AT** da tarefa (ex.: `https://erp-homologacao-nmtz-<N>.viasoftcloud.com.br/...`). Não deduzir a URL pelo número da tarefa.
3. **Qual base (empresa do login) usar** nesse AT (ex.: `AT: nmtz-<N>`). Não deduzir; usar exatamente a que a pessoa informar (passar no login como `"base"`).

Se a URL do AT citar outra demanda (número `nmtz-` diferente da tarefa), não usar: avisar a pessoa e pedir a URL certa.

> **Lembrete:** testar **todos** os casos de teste da tarefa. Se, ao entender a demanda, perceber que falta validar alguma coisa (critério sem caso, fluxo impactado que ninguém listou, cancelamento/exclusão/devolução, permissões, telas que exibem o dado), **adicionar esses casos** ao plano — marcados como "ADICIONADO" com o motivo.

## Regras invioláveis
1. **Só o AT da própria tarefa**: ambiente `erp-homologacao-nmtz-<N>`, empresa `AT: nmtz-<N>`, banco `CLIENTE_<id>` capturado no login. **Nunca** logar, abrir tela ou consultar banco de AT de outra demanda — nem para teste do agente. **Exceção:** quando a própria pessoa indicar outro ambiente/base para a validação (ex.: homologação geral com uma base dela, ou o AT do épico pai conferido no Jira), usar exatamente o que ela informou.
2. **Se o AT da tarefa der problema** (ambiente fora do ar, empresa sumiu do login, banco inexistente, login falha): **parar e reportar ao usuário** o problema, dizendo que ele precisa corrigir o AT. Não contornar, não procurar outro AT.
3. **Validar TODOS os casos de teste da tarefa** (descrição, critérios de aceite, plano de testes, decisões da PO nos comentários). Nenhum fica sem status. **O que estiver faltando validar, adicionar** (seção de casos adicionados, com motivo) — não substitui os da tarefa.
4. **Acesso total dentro do sistema no AT da tarefa** (cadastrar, lançar, emitir, cancelar, excluir) — não precisa pedir a cada ação. **Emitir documento fiscal é permitido**; o único impedimento é a configuração de DF-e estar com ambiente **PRODUÇÃO** (as bases são backups de clientes — emitir em produção gera documento real). Antes de emitir, rodar `python checar_dfe.py` (ou `--producao`): se qualquer NF-e/NFC-e/CT-e/MDF-e estiver `PRODUCAO`, **não emitir** e avisar o usuário. **Nunca alterar** a configuração de DF-e. O `acoes` bloqueia salvar em rotina fiscal sem essa conferência, e o `salvar` alerta se o modal de transmissão mostrar Produção. Escrita direta no banco só em último caso e com o usuário sabendo.
5. **Nunca adicionar nada na tarefa do Jira** (nem comentário, anexo, edição, transição de status ou worklog). O Jira é só leitura. Publicar no Confluence só com confirmação do usuário.
6. **Todo bug encontrado deve ser reportado ao usuário, mesmo que não seja da tarefa testada** (ex.: comportamento errado em outra rotina percebido durante o teste). No relatório, marcar o escopo: "da tarefa" ou "fora da tarefa".
   **Todo alerta/bug e todo ponto para a PO que não dependa do que a tarefa criou deve ser reproduzido em produção** (bases de teste liberadas — ver "Comparar com produção"; pela tela, nunca escrita direta no banco) e registrado como "Produção: igual" ou "Produção: diferente". Se **acontece em homologação e não em produção**, tratar como **possível regressão da tarefa** (reclassificar para "da tarefa" e apontar para correção). Antes, conferir se a própria tarefa já está publicada em produção (ex.: rótulo novo da tela) — se não estiver, deixar claro que produção mostra o comportamento anterior à tarefa.
7. **Erro grotesco que trava os testes → parar e reportar na hora.** Se a funcionalidade principal nem funciona (tela não abre, erro ao salvar, fluxo básico quebrado, dado totalmente errado), não continuar os demais casos: reportar imediatamente com evidência (print, passo, mensagem) e parecer NÃO APROVAR. Os casos não executados ficam BLOQUEADO.
8. **Sempre priorizar o que já existe na base** (itens, pessoas, naturezas, notas, pedidos etc.): antes de qualquer cadastro, procurar na base algo que sirva ao cenário. **Criar só em último caso**, quando não houver mesmo como testar com o existente (ex.: item sem histórico para conta exata de custo/médio) — e dizer no plano por que foi preciso.
9. **Front-end segue o protótipo do Figma e o Design System** (ver seção "Validação de layout"). **Só reprovar por front se a tela/componente for da tarefa testada.** Divergência de layout em tela que não é da tarefa → reportar como "fora da tarefa", sem reprovar. Se o próprio protótipo parecer errado (contradiz o Design System, a regra de negócio ou outra tela), não reprovar o dev por seguir o protótipo: apontar a inconsistência do protótipo para o usuário decidir.

## Critérios de julgamento (o que é e o que não é bug)
- **Leitura sem pedir:** ler arquivos, buscar, consultar banco (homologação ou produção, só leitura) e explorar a tela não precisa de confirmação. Editar código/arquivo fora do fluxo de validação precisa.
- **Estado intermediário não é bug:** se atrás de um aviso/diálogo a tela mostra um estado provisório, mas o resultado final fica certo (Cancelar volta, Continuar aplica), não reportar. Só reportar se causar efeito real (gravar, imprimir, perder dado).
- **Cancelar só limpa a tela:** em tela de processo, Cancelar limpa o que foi preenchido (com confirmação quando há dados) e não navega para outra rotina; com a tela vazia, não fazer nada é correto. Se o critério pedir "voltar para a rotina anterior", registrar como ponto para a PO, não como falha.
- **Permissão se valida pela tela:** sem o botão/menu o usuário não aciona; rota direta caindo em `/401` é o esperado. API aceitar chamada direta sem permissão não é reprovação.
- **Hyperlinks dos campos:** testar sempre **preenchido** (abre o cadastro do registro, `/rota/form?id=<id>`) e **vazio** (abre a listagem). Conferir o `href` e a nova aba.
- **Caixa de texto (Title/Sentence case) reprova mesmo igual ao protótipo:** título de página e menu em Title Case (palavras de ligação minúsculas); todo o resto em Sentence case. Conferir **todos** os textos da tela da tarefa (título, rótulos, placeholders, cabeçalhos de coluna, botões).
- **Campo que não se aplica tem que parecer desabilitado** (fundo cinza do DS), não basta a classe `p-disabled`. Comparar lado a lado registros com e sem o dado.
- **Layout só em resoluções reais de desktop:** 1200, 1440, 1600 e 1920 de largura. Nunca mobile/tablet. Rolagem lateral que permite chegar em tudo não é bug; só reprovar conteúdo inacessível ou quebrado. O `run.js` volta o viewport a cada chamada — redimensionar, recarregar e medir no mesmo passo.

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
- `getJiraIssue` (cloudId `nimitz.atlassian.net`) com `fields: ["summary","description","status","comment","attachment","issuelinks"]`, `expand: "changelog"` (histórico de reprovações/status) e `responseContentFormat: "markdown"`.
- Ler os links de "Como usar"/Confluence da descrição e buscar páginas da rotina (`searchConfluenceUsingCql`, ex.: `text ~ "Formação de Preço"`). Usar como fonte de regra de negócio; em conflito vale o critério de aceite e a PO.
- Ler a skill **regras-sistema-filt** (fluxos de tela já confirmados, tabelas do banco e regras de negócio observadas) — carregar as referências da rotina da tarefa.
- **Tarefa que já foi reprovada antes (reteste):** levantar **todas as reprovações anteriores** — comentários de reprovação, anexos de bug (vídeos/prints), relatórios anteriores em Downloads (`<NMTZ> - Relatorio de Testes.pdf`), histórico de status/transições. Cada reprovação vira um caso no plano ("Reprovação de dd/mm: ...") e precisa ser validada como corrigida, além de todos os casos originais da tarefa (a correção pode ter quebrado o que funcionava).

## Passo 2 — Plano de testes (aprovação do usuário)
- Extrair **cada** critério/caso num checklist numerado, com a origem (ex.: "Critério 3.1", "Comentário PO 21/09").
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
node run.js retrato '{"nome":"antes-salvar"}'                           # campos+valores, botões, diálogos, obrigatórios, tabelas, print
node run.js acoes   '{"acoes":[{"ac":["Natureza de Operação","COMPRA DE MERCADORIA"]},{"moeda":["Valor Unitário",100]},{"salvar":true}],"print":"nota1"}'
```
Ações de `acoes`: `ac`, `dd`, `texto`, `moeda` (casas 2; desconto unitário 5), `moedaId`, `clicar`, `clicarXY`, `tecla`, `salvar`, `acerto`, `docRef`, `menu`, `confirmar`, `esperar`, `print` (detalhes no topo de `steps/acoes.js`).
- Tela desconhecida: `retrato` primeiro, depois agir. Para fluxos longos/repetitivos, escrever um passo próprio `.js` (exporta `async (p, args, lib, ctx)`) e rodar `node run.js caminho/passo.js '{...}'`.
- `salvar` devolve `status`: `salvo`, `acerto_financeiro` (→ ação `acerto`), `campos_obrigatorios` (lista do que falta).
- Prints, vídeos e `dados.json` ficam na pasta de trabalho da tarefa: `config.json` → `pastaTrabalho` (padrão `~/.claude/historico-validacoes/<tarefa>/`), **fora do skill**.
- Passos prontos e reutilizáveis em `scripts/passos/` (nota de entrada/saída, nota com documento referenciado, CT-e, editar/excluir CT-e, menu da nota, cadastro de item, consulta estoque, API com token, `v.py` para conferir médio). Rodar com `node run.js passos/js.js '{"file":"<caminho absoluto do passo>", ...}'`. Script específico de uma tarefa vai para a pasta de trabalho dela, não para o skill.

### Vídeo só de bug (padrão)
**Gravar vídeo apenas dos bugs encontrados** — da tarefa **e** fora da tarefa. Casos de teste que passaram **não são gravados**, a menos que a pessoa peça. Ao achar um bug, **reproduzir o passo a passo gravando** (o vídeo é a evidência do bug):
```bash
node gravar.js start bug-da-tarefa-<resumo> NMTZ-XXXX     # ou bug-fora-da-tarefa-<resumo>; com FILT_QA_TAREFA definida
node run.js acoes '{...}'                        # passos que reproduzem o bug
node gravar.js stop                              # gera <pastaTrabalho>/<tarefa>/videos/<nome>.webm + cópia em ~/Videos/<número>/
```
- **Nome do vídeo deixa claro o escopo**: `bug-da-tarefa-<resumo>` ou `bug-fora-da-tarefa-<resumo>` (um vídeo por bug). No relatório, citar o vídeo na descrição do bug e informar a pasta na resposta final. Casos OK usam o valor conferido no banco/tela como evidência (sem print no PDF).
- Se a pessoa pedir vídeo dos casos de teste, voltar ao padrão antigo: um vídeo por cenário, `caso-<n>-<resumo>`.
- **Pasta de vídeos do usuário:** todo vídeo também vai para `~/Videos/<número da tarefa>/` (só o número; criar se não existir). O `gravar.js stop` já faz a cópia (campo `copia`). A pessoa pode ter os próprios vídeos lá — manter os nomes `bug-...` e nunca sobrescrever arquivo existente. Conferir que a pasta é a da tarefa validada (número da chave NMTZ, não o do AT/épico).

### Comparar com produção (quando houver dúvida se é regressão)
Produção: `config.json` → `producao.url`. **Só as bases de teste da própria pessoa**, listadas em `producao.basesTeste` (a principal também em `producao.empresa`, usada pelo `login`), mesmos usuários.
```bash
node run.js login '{"tarefa":"NMTZ-XXXX","ambiente":"producao"}'
node run.js abrir '{"rota":"/..."}'  /  node run.js retrato '{}'
node run.js login '{"tarefa":"NMTZ-XXXX","url":"<URL do AT>","base":"<base informada>"}'   # voltar para o AT
```
- Uso: ver se o comportamento estranho do AT **já acontece em produção** (então "já era assim", não regressão da tarefa) ou não (regressão). Registrar no relatório em cada bug: "Produção: igual/diferente".
- **Bases de teste liberadas em produção** (`producao.basesTeste`): nelas pode tudo **pela tela** (cadastrar, lançar, emitir, cancelar, excluir) sem pedir; **nunca escrita direta no banco de produção**; nunca base de cliente nem base fora da lista.
- Antes de emitir: DF-e não pode estar em `PRODUCAO` — base com banco liberado (`producao.db.banco`): `python checar_dfe.py --producao`; demais bases: `node run.js checar_dfe_tela '{}'`. Sem isso o `salvar` bloqueia.
- Login em produção: `node run.js login '{"tarefa":"NMTZ-XXXX","ambiente":"producao"}'` entra na base de `producao.empresa`; para outra base da lista, passar `"base":"<nome exato de producao.basesTeste>"`. Base fora da lista é recusada.
- Banco de produção somente leitura e só do banco em `producao.db.banco`: `python db.py --producao "select ..."`. O script bloqueia escrita e outros bancos.
- Na tela de nota em produção, digitar quantidade e valor devagar (Ctrl+A e teclas com intervalo) e escolher o local de estoque **antes** da quantidade — senão o botão Adicionar do item fica desabilitado.
- Conferir antes se a tarefa já está publicada em produção; se não estiver, produção mostra o comportamento anterior à tarefa.

### Validação de layout (telas da tarefa)
- Fonte da verdade: **protótipo do Figma** da tarefa (link na descrição/comentários do Jira ou informado pela pessoa) + **Design System do Figma** (regras em "Regras do Design System" abaixo).
- Para cada tela/componente alterado pela tarefa: tirar print na mesma resolução e comparar com o frame do protótipo — textos/rótulos, ordem e agrupamento dos campos, componentes usados, cores, tipografia, espaçamentos, estados (vazio, erro, carregando, desabilitado), responsividade quando o protótipo tiver.
- Sem protótipo para a tela da tarefa → validar só contra o Design System e registrar "sem protótipo".
- Protótipo inconsistente (contra o Design System, a regra de negócio ou outra tela) → registrar em "Pontos para confirmar com a PO", não como falha do dev.
- Cada divergência entra como caso no relatório (evidência: print da tela × print do frame).

### Como abrir o Figma (somente leitura — nunca editar)
- Login: `config.json` → `figma` (conta da equipe Filt). A equipe está em modo **somente visualização**.
- O Figma **bloqueia navegador headless** (erro 403) — abrir no **Google Chrome instalado**, janela visível (Playwright `channel:'chrome'`, `headless:false`, perfil próprio). Avisar a pessoa que vai aparecer uma janela e para não mexer nela.
- Fechar modais iniciais ("Continuar", Esc) antes de clicar; trocar página pelo nome no painel "Páginas" (clique com `force`); `Shift+1` = ver tudo, `Shift+2` = zoom na seleção (selecionar a camada no painel "Camadas").
- Arquivos: **Design System - Filt v1.0.6** `https://www.figma.com/design/iZD8bri5DprcBQ4vAbdESM/`; protótipos por rotina (ex.: Consulta Estoque/Movimentação = `https://www.figma.com/design/NOf0Pv48EN5cCkgKx2ht2Y/`, páginas "Componentes"/"Telas"). O link do protótipo da tarefa costuma estar no Jira.
- Protótipos podem ter **várias versões da mesma tela** (frames antigos e novos lado a lado) — confirmar qual é a vigente (a mais recente / marcada "Ready for Dev") antes de apontar divergência.

### Regras do Design System (Figma "Design System - Filt v1.0.6")
**Escrita (Tipografia):**
- **Title Case** (Cada Palavra Maiúscula) **só nos nomes das rotinas** — no cabeçalho/título da página e no menu (nav bar). Ex.: "Consulta Estoque/Movimentação". **Palavras de ligação ficam minúsculas** (de, da, do, das, dos, e, em, para, com, a, o...): "Configuração de Etiquetas". O critério do Jira às vezes vem em sentence case — para título de página vale esta regra.
- **Hyperlinks dos campos** (ícone de link ao lado do rótulo / `app-cadastrorapido`): sempre testar **preenchido** → abre o **cadastro do registro selecionado** (`/rota/form?id=<id>`, padrão do sistema, ex.: Matriz/Filial › Grupo Empresarial) e **vazio** → abre a listagem (`/rota?`). Conferir o `href` e a nova aba — "abrir a rotina certa" não basta.
- **Permissões**: validar pela tela (botão/ícone/menu some; rota direta cai em `/401`). API aceitar chamada direta sem permissão não é reprovação — sem botão o usuário não aciona.
- **Sentence case** (só a 1ª letra maiúscula) em **todo o resto**: títulos de modais e cards, subtítulos, rótulos, parágrafos, legendas, botões.
- Fonte **Inter**. Escala: Header 1 Bold 36/44 · Header 2 Bold 24/29 · Header 3 Bold 20/24 · Header 4 Bold 16/19 · Header 5 Bold 14/17 · Header 6 Bold 12/15 · paragraph Regular 14/150% · subtitle Regular 11/120%.

**Cores (tokens):**
- Marca (verde-limão): brand-100 `#C4F206` · brand-200 `#9DD600` · brand-300 `#8EC200` · brand-400 `#78A300`.
- Cinzas: gray-300 `#92A9B9` · 400 `#607C90` · 500 `#475C6B` · 600 `#3D4E5C` · 700 `#33414D` · 750 `#2D3943` · 800 `#29343D` · 850 `#252F37` · 900 `#1F272E` · 950 `#181E23` · 1000 `#121619`. Fundo claro das telas `#F4F8FB`.
- Cores de apoio/feedback por família (red, yellow, mint/verde-água, blue, purple, pink) com escalas 100–1000; feedback: sucesso (mint), erro (red), info (blue), alerta (yellow). Há tokens semânticos (fundo, texto, botão, borda, feedback, gráficos) e tema **claro e escuro**.
- Estilos globais: texto `heading`/`body`; cores `color-fade-brand`, `color-fade-ia` (roxo, exclusivo do Filt IA+); efeito `elevation`; grades `Filt - Large`/`Filt - Small`.

**Componentes (usar os do DS, com seus estados):**
- **Botões**: primário (verde marca, texto escuro), secundário (contorno), terciário/texto (sem borda) e perigo (vermelho); estados padrão / hover (tom mais escuro) / pressionado / **desabilitado (esmaecido)**; 3 tamanhos; botões só-ícone nos mesmos estilos.
- **Cabeçalho da tela (header)**: ícone da rotina + **nome da rotina** (Title Case) à esquerda; à direita botão primário "Novo", botão ícone de **filtro** e menu **⋮**. Na tela de cadastro: seta **←** voltar + nome + badge do código + botão "Salvar" + ⋮.
- **Accordion** para seções (título em negrito, seta › fechado / ⌄ aberto).
- **Campos/Inputs**: rótulo acima (com `*` se obrigatório), placeholder; estados padrão / **erro (borda vermelha + mensagem abaixo)** / foco (borda verde) / desabilitado (fundo cinza); tipos texto/número, text-area com contador, dropdown (simples, múltiplo com chips, com busca, com ícone), checkbox, radio, switch, calendário.
- **Tabelas**: cabeçalho cinza com títulos em negrito e ícone de ordenação ⇅; linhas zebradas; coluna **"Ações"** à direita com ⋮, editar ✎ e excluir 🗑; rodapé com "1 - 9 de 9", paginação ‹‹ ‹ 1 › ›› e "Linhas por página"; legenda de status opcional no rodapé.
- **Filtro**: painel lateral "Filtro" com ✕, campos empilhados, grupos com subtítulo (ex.: "Período de inclusão"), botões **Limpar** (secundário) e **Filtrar** (primário) no fim.
- **Feedback**: toast (sucesso verde-água, erro vermelho, info azul, alerta amarelo, com ✕); tooltip escuro; dialog (título + texto + Cancelar/Confirmar); dialog-status (legenda de status); status-fixed (faixa fixa com ícone, texto e "Detalhes"); modal (cabeçalho, corpo, rodapé com Cancelar + ação primária).
- **Badge**: pílula colorida com texto ("status") ou ponto colorido + texto, nas cores de apoio.
- **Empty state**: ilustração cinza-azulada + mensagem (ex.: "Realize uma pesquisa para visualizar os itens.").
- **Menus**: menu lateral só com ícones + top menu (empresa/filial à esquerda; sino de notificações, ajuda e usuário à direita); notificações em painel com "Marcar todas como lidas".
- Também existem páginas de Ícones, Abas, Etapas (stepper), Upload e Gráficos — consultar quando a tela da tarefa usar.

## Passo 5 — Conferir no banco (a cada passo)
```bash
python db.py "select ... from ITEM_FILIAL_VALORES where ID_ITEM_FILIAL=<id>"
```
Só o banco do AT da tarefa; bloqueia escrita e outros bancos. Comparar **esperado × obtido** com os valores exatos. Divergência → investigar a causa (dados, regra, bug) antes de concluir.
Scripts auxiliares de uma tarefa (ex.: simulador de um cálculo) ficam na pasta de trabalho da tarefa, não no skill.

## Passo 6 — Relatório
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
- **Problemas** — `escopo` ("da tarefa" / "fora da tarefa"), `gravidade`, `onde`, `passos`, `esperado`, `obtido`, `impacto`, `producao`, `video`.
Responder ao usuário com o resumo: parecer, o que falhou (com número/nota e conta), **todos os bugs encontrados — inclusive os fora da tarefa** —, pontos para a PO e o caminho do PDF.

## Passo 7 — Aprendizado e encerramento
- **Fluxos novos confirmados** nesta validação (telas, campos obrigatórios, passos, tabelas): anotar em `~/.claude/filt-qa/fluxos-novos.md` e avisar a pessoa para repassar ao **mantenedor do plugin**, que inclui na skill regras-sistema-filt (as skills do plugin são só leitura para quem usa). Só fluxo **confirmado funcionando**; dúvidas ficam no relatório.
- Oferecer publicar o relatório/regras confirmadas no Confluence (só com ok). **Não comentar nem alterar nada no Jira** — o resultado vai para o usuário (resposta + PDF).
- `node browser.js stop`.
