# Audit — Projeto 2: ecommerce-api-legacy

> Saída das Fases 1 e 2 da skill `refactor-arch` (cópia em `ecommerce-api-legacy/.claude/skills/refactor-arch/`) executada em 2026-12-16.
> Execução: agente Grok Bot seguindo o `SKILL.md` passo a passo (ver README, seção "Como a skill foi executada").

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js; engines não declarado; validado com Node v24.22.3)
Framework:     Express ^4.18.2 (resolvido 4.x pelo package-lock)
Dependencies:  sqlite3 ^5.1.6 (driver com callbacks)
Domain:        LMS com fluxo de checkout (usuários, cursos, matrículas, pagamentos, audit log, relatório financeiro)
Architecture:  Monolítica — classe AppManager (God class) cria o banco, schema, seed, registra rotas,
               processa pagamento e monta relatório; utils.js com config hardcoded e estado global
Source files:  4 files analyzed (3 .js + package.json) (~192 lines)
DB tables:     users, courses, enrollments, payments, audit_logs (SQLite :memory:, schema + seed no boot)
Entry point:   src/app.js (app.listen porta 3000)
Endpoints:     3 endpoints — POST /api/checkout, GET /api/admin/financial-report, DELETE /api/users/:id
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.18
Files:   4 analyzed | ~192 lines of code
Date:    2026-12-16

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 5 | LOW: 3

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: src/utils.js:1-7
Description: Objeto config com dbUser 'admin_master', dbPass 'senha_super_secreta_prod_123', paymentGatewayKey 'pk_live_1234567890abcdef' e smtpUser versionados no código.
Impact: Chave "live" do gateway e senha de banco de produção expostas a qualquer pessoa com acesso ao repositório.
Recommendation: T-01 — src/config/index.js lendo process.env; .env.example sem valores.

### [CRITICAL] God Class / God File (AP-03)
File: src/AppManager.js:4-139
Description: AppManager instancia o banco (linha 7), cria schema e seed (10-23), registra as 3 rotas (25-138) e contém pagamento, criação de usuário, matrícula, auditoria e relatório financeiro.
Impact: Nenhuma parte pode ser testada ou trocada isoladamente; toda mudança passa pela mesma classe.
Recommendation: T-02, T-05, T-07, T-08 — models por tabela, controllers, services, router e composition root.

### [CRITICAL] Endpoint administrativo/destrutivo sem autenticação (AP-04)
File: src/AppManager.js:80-129, 131-137
Description: GET /api/admin/financial-report expõe receita e nomes de alunos e DELETE /api/users/:id apaga qualquer usuário, ambos sem nenhuma autenticação.
Impact: Vazamento de dados financeiros/pessoais e exclusão de contas por qualquer cliente anônimo.
Recommendation: T-10 — middleware de token administrativo (X-Admin-Token vindo do ambiente).

### [CRITICAL] Exposição de dados sensíveis em log (AP-05)
File: src/AppManager.js:45
Description: console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`) grava o número completo do cartão e a chave do gateway no log a cada checkout.
Impact: Violação de PCI-DSS; qualquer acesso aos logs expõe cartões e a credencial do gateway.
Recommendation: T-06/T-10 — PaymentService sem log de dados de cartão (no máximo os 4 últimos dígitos).

### [HIGH] Armazenamento de senha inseguro (AP-06)
File: src/utils.js:17-23, src/AppManager.js:18, 68
Description: badCrypto repete os 2 primeiros caracteres do base64 da senha e trunca em 10 caracteres (sem salt, reversível na prática); o seed grava a senha '123' em texto puro; sem pwd o checkout usa a senha padrão "123456".
Impact: Senhas triviais de recuperar e colisões entre senhas com o mesmo prefixo.
Recommendation: T-11 — crypto.scrypt com salt aleatório (módulo nativo do Node).

### [HIGH] Regra de negócio na rota (AP-07)
File: src/AppManager.js:28-78
Description: O handler de POST /api/checkout valida a entrada, busca o curso, cria usuário, decide a aprovação do pagamento (cc.startsWith("4"), linha 46), cria a matrícula, o pagamento e o audit log.
Impact: Regra de pagamento e de matrícula presa ao HTTP; impossível reutilizar ou testar sem subir o Express.
Recommendation: T-05, T-06 — CheckoutController + PaymentService + models.

### [HIGH] Estado global mutável (AP-08)
File: src/utils.js:9-15, 25
Description: globalCache e totalRevenue são variáveis de módulo mutáveis exportadas; logAndCache escreve no cache global a partir das rotas.
Impact: Estado compartilhado invisível entre requisições; totalRevenue exportado por valor nunca reflete nada (bug latente).
Recommendation: T-07 — CacheService injetado (Map encapsulado) e remoção de totalRevenue.

### [HIGH] Acoplamento forte sem injeção de dependência (AP-09)
File: src/AppManager.js:5-8, 44-46
Description: O construtor cria new sqlite3.Database(':memory:') e o "gateway" de pagamento é uma condição inline no handler.
Impact: Impossível trocar banco ou gateway (por exemplo em teste) sem editar a classe.
Recommendation: T-07 — composition root em src/app.js injetando db e serviços.

### [HIGH] Escrita multi-etapa sem transação / integridade (AP-10)
File: src/AppManager.js:50-62, 131-137
Description: Matrícula, pagamento e audit log são gravados em callbacks independentes sem transação; DELETE /api/users/:id remove o usuário e deixa matrículas e pagamentos órfãos (a própria resposta admite isso).
Impact: Falha no meio do checkout deixa matrícula sem pagamento; relatório passa a mostrar "Unknown".
Recommendation: T-04 — transaction() com BEGIN/COMMIT/ROLLBACK e exclusão em cascata dentro da transação.

### [MEDIUM] Queries N+1 (AP-11)
File: src/AppManager.js:83-127
Description: O relatório faz 1 query de cursos, 1 de matrículas por curso e 2 por matrícula (usuário e pagamento).
Impact: Com C cursos e M matrículas são 1 + C + 2M queries por requisição.
Recommendation: T-04 — uma query com LEFT JOIN courses/enrollments/users/payments.

### [MEDIUM] Validação de entrada ausente (AP-13)
File: src/AppManager.js:35
Description: Só checa presença de usr/eml/c_id/card; não valida formato de e-mail, tipo de c_id nem formato do cartão; pwd é opcional.
Impact: Dados inválidos gravados; um card não-string derruba o handler (cc.startsWith).
Recommendation: T-06 — validação no controller lançando AppError(400).

### [MEDIUM] Error handling descentralizado (AP-14)
File: src/AppManager.js:57, 92-93, 104-106, 133-135
Description: Vários callbacks ignoram err (audit log, matrículas, usuário, pagamento, delete); se a query de matrículas falhar, enrollments é undefined e o processo quebra. Não existe middleware de erro.
Impact: Erros silenciosos ou crash do processo inteiro.
Recommendation: T-09 — AppError + asyncHandler + middleware (err, req, res, next).

### [MEDIUM] Callback hell (AP-15)
File: src/AppManager.js:37-77, 83-127
Description: Checkout com 6 níveis de callbacks aninhados; relatório com contadores manuais (coursesPending/enrPending) para saber quando terminar.
Impact: Fluxo difícil de seguir, propenso a respostas duplicadas ou nunca enviadas.
Recommendation: T-04 — helpers promisificados e async/await.

### [LOW] console.log como log (AP-18)
File: src/utils.js:12-15
Description: logAndCache mistura log ("[LOG] Salvando no cache") com escrita de cache.
Impact: Função com dois motivos para mudar; log sem nível.
Recommendation: T-12 — logger simples e cache separado.

### [LOW] Código e imports sem uso (AP-19)
File: src/AppManager.js:2, src/utils.js:10
Description: totalRevenue é importado no AppManager e nunca usado; em utils.js nunca é atualizado. config.dbUser/dbPass/smtpUser não são usados por nenhum código.
Impact: Código morto que confunde (sugere um controle de receita que não existe).
Recommendation: T-12 — remover.

### [LOW] Nomes pouco descritivos e magic strings (AP-20)
File: src/AppManager.js:29-33, 46
Description: Variáveis u, e, p, cid, cc; regra de aprovação "cartão começa com 4" e status 'PAID'/'DENIED' como literais.
Impact: Leitura difícil e regra de negócio escondida.
Recommendation: T-12 — nomes descritivos e constantes (PAYMENT_STATUS).

## Deprecated APIs
Nenhuma API deprecated encontrada para Node.js 24 + Express 4.18 + sqlite3 5.1 (greps de AP-16 sem ocorrências).

================================
Total: 17 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

> Confirmação: a execução parou aqui; a Fase 3 só começou depois do "y", dado pela instrução de execução completa do desafio. Nenhum arquivo do projeto foi alterado antes disso.
