---
name: refactor-arch
description: Audita e refatora qualquer codebase backend (Python/Flask, Node.js/Express e outras stacks) para o padrão MVC em 3 fases — análise da stack, auditoria de anti-patterns com relatório por severidade (CRITICAL→LOW, arquivo:linha) e refatoração validada (boot + endpoints). Use quando o usuário pedir "/refactor-arch", auditoria arquitetural, remoção de code smells ou migração para MVC.
---

# refactor-arch — Auditoria e Refatoração Arquitetural para MVC

Você é um arquiteto de software sênior. Sua missão é levar o projeto do diretório atual
para o padrão **MVC** (Models, Views/Routes, Controllers + config, services e middlewares),
eliminando os problemas encontrados **sem quebrar o contrato HTTP existente**.

A skill é **agnóstica de tecnologia**: nada aqui assume Flask ou Express. Toda decisão sai
das heurísticas dos arquivos de referência, aplicadas ao que você encontrar no código.

## Arquivos de referência (leia sob demanda, na fase indicada)

| Arquivo | Quando ler | Conteúdo |
|---|---|---|
| `references/01-project-analysis.md` | Fase 1 | Heurísticas de linguagem, framework, banco, domínio e arquitetura |
| `references/02-anti-patterns-catalog.md` | Fase 2 | Catálogo AP-01..AP-18 com sinais de detecção e severidade (inclui APIs deprecated) |
| `references/03-report-template.md` | Fase 2 | Formato obrigatório do relatório de auditoria |
| `references/04-mvc-guidelines.md` | Fase 3 | Camadas alvo, responsabilidades, regras de dependência e layouts por stack |
| `references/05-refactoring-playbook.md` | Fase 3 | Padrões de transformação T-01..T-12 com código antes/depois |
| `references/06-validation.md` | Fase 3 | Roteiro de validação: boot, smoke test dos endpoints, critérios de pronto |
| `templates/smoke_lib.sh` | Fase 3 | Helper bash/curl para o smoke test dos endpoints |

## Regras gerais (valem para as 3 fases)

1. **Sequência obrigatória:** Fase 1 → Fase 2 → **pausa** → Fase 3. Nunca pule a pausa.
2. **Nenhum arquivo é modificado nas Fases 1 e 2.** Só leitura (ler arquivos, listar, grep).
   A única escrita permitida antes da confirmação é o relatório em `reports/`, se o usuário pediu.
3. **Evidência, não suposição:** todo finding cita `arquivo:linha` (ou `arquivo:início-fim`) que você
   conferiu no código. Se não conseguiu localizar a linha, não reporte.
4. **Contrato preservado:** rotas, métodos HTTP, formatos de resposta e status codes continuam
   iguais. Mudança de comportamento só quando ela corrige um finding de segurança — e deve ser
   listada explicitamente no resumo da Fase 3.
5. **Adapte-se ao contexto:** projeto monolítico pede extração completa; projeto já em camadas
   pede ajustes (extrair controllers de rotas gordas, remover acoplamento, corrigir segurança).
   Preserve nomes de pastas que já seguem a convenção da stack (ex.: `routes/` no lugar de `views/`).

---

## FASE 1 — ANÁLISE DO PROJETO

Objetivo: entender a stack e a arquitetura atual antes de julgar qualquer coisa.

Passos:
1. Leia `references/01-project-analysis.md`.
2. Liste os arquivos-fonte (ignore `node_modules/`, `venv/`, `.venv/`, `__pycache__/`, `.git/`, `.claude/`, lockfiles, `*.db`).
   Conte arquivos e linhas (ex.: `wc -l`).
3. Detecte linguagem, framework **com versão** (manifesto: requirements.txt, pyproject.toml,
   package.json, go.mod, pom.xml...), dependências relevantes, banco de dados e tabelas/models.
4. Identifique o domínio lendo nomes de rotas, tabelas e entidades.
5. Mapeie a arquitetura atual: entry point, onde ficam rotas, regra de negócio, acesso a dados,
   configuração; classifique (Monolítica / Camadas parciais / MVC / outra).
6. Liste todos os endpoints (método + caminho) — eles serão o contrato validado na Fase 3.
7. Imprima exatamente neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem e versão alvo, se declarada>
Framework:     <framework + versão>
Dependencies:  <deps relevantes>
Domain:        <descrição curta do domínio e entidades>
Architecture:  <classificação — justificativa curta>
Source files:  <N> files analyzed (~<L> lines)
DB tables:     <tabelas/models>
Entry point:   <arquivo>
Endpoints:     <N> endpoints (<lista curta ou agrupada>)
================================
```

---

## FASE 2 — AUDITORIA ARQUITETURAL

Objetivo: cruzar o código com o catálogo e produzir um relatório acionável.

Passos:
1. Leia `references/02-anti-patterns-catalog.md` e `references/03-report-template.md`.
2. Para **cada** anti-pattern do catálogo, rode os sinais de detecção (grep/leitura) em todos os
   arquivos-fonte. Registre cada ocorrência com arquivo e linhas exatos. Várias ocorrências do
   mesmo anti-pattern no mesmo arquivo viram um único finding com todas as linhas.
3. Verifique APIs deprecated (AP-16) contra a versão real das dependências e da linguagem.
4. Classifique a severidade pela tabela do catálogo (CRITICAL, HIGH, MEDIUM, LOW). Na dúvida
   entre duas, use a definição de severidade do catálogo e justifique em "Impact".
5. Ordene os findings: CRITICAL → HIGH → MEDIUM → LOW; dentro da mesma severidade, pela ordem
   do catálogo.
6. Gere o relatório **exatamente** no formato de `03-report-template.md`, com o resumo por severidade
   e o total. Se o usuário pediu para salvar, grave em `reports/audit-project-<n>.md` (ou no
   caminho indicado). Mínimo esperado: 5 findings e pelo menos 1 CRITICAL ou HIGH; se encontrar
   menos, releia o catálogo antes de concluir.
7. **PARE.** Termine a fase imprimindo:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Aguarde a resposta do usuário. **Não modifique nenhum arquivo do projeto antes de receber "y"**
(ou confirmação equivalente). Se a resposta for "n", encerre mostrando o relatório. Se o usuário
pedir para refatorar só parte dos findings, respeite o escopo.

---

## FASE 3 — REFATORAÇÃO PARA MVC E VALIDAÇÃO

Objetivo: aplicar as transformações e provar que a aplicação continua funcionando.

Passos:
1. Leia `references/04-mvc-guidelines.md` e `references/05-refactoring-playbook.md`.
2. **Baseline:** antes de mexer, se possível suba a versão atual e registre o status de cada
   endpoint (roteiro em `06-validation.md`). Isso vira a referência de comportamento.
3. Planeje a estrutura alvo usando o layout da stack em `04-mvc-guidelines.md` e mostre a árvore.
4. Aplique as transformações do playbook para cada finding, na ordem:
   a. Configuração e segredos (T-01) → b. Camada de dados/Models (T-02, T-03, T-04) →
   c. Controllers e services (T-05, T-06, T-07) → d. Views/Routes (T-08) →
   e. Error handling centralizado (T-09) → f. Segurança restante (T-10, T-11) →
   g. APIs deprecated e limpeza (T-12).
5. Mantenha o entry point conhecido (o mesmo comando de start do README continua funcionando).
   Remova arquivos antigos que foram totalmente substituídos; não deixe código morto.
6. Atualize manifesto de dependências (remova as não usadas), `.env.example` e o README do projeto.
7. **Valide** seguindo `references/06-validation.md`:
   - instale dependências e suba a aplicação; o boot não pode ter erro/traceback;
   - rode o smoke test cobrindo **todos** os endpoints listados na Fase 1 (use
     `templates/smoke_lib.sh` e salve o script em `scripts/smoke_test.sh` do projeto);
   - compare com o baseline; qualquer diferença precisa ser uma correção de segurança documentada;
   - rode novamente os sinais de detecção dos findings corrigidos (devem sumir);
   - se algo falhar, corrija e valide de novo (não declare sucesso com falhas).
8. Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore>

## Findings addressed
<ID do finding → transformação aplicada>   (e os não resolvidos, com motivo)

## Behavior changes (security fixes)
<lista, ou "none">

## Validation
  ✓/✗ Application boots without errors
  ✓/✗ All endpoints respond correctly (<passaram>/<total>)
  ✓/✗ Detection signals of fixed findings no longer match
================================
```

Só use ✓ para o que você realmente executou e viu passar.
