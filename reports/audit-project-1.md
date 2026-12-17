# Audit — Projeto 1: code-smells-project

> Saída das Fases 1 e 2 da skill `refactor-arch` executada em `code-smells-project/` em 2026-12-16.
> Execução: agente Grok Bot seguindo o `SKILL.md` passo a passo (ver README, seção "Como a skill foi executada").

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python (versão não declarada; validado com Python 3.13.5)
Framework:     Flask 3.1.1
Dependencies:  flask-cors 5.0.1, sqlite3 (stdlib)
Domain:        E-commerce API (produtos, usuários, pedidos, itens de pedido, relatório de vendas)
Architecture:  Monolítica — 4 arquivos; rotas no app.py, "controllers" com validação + side effects,
               models.py com SQL cru de 4 domínios, conexão global; sem config, sem camada de erro
Source files:  5 files analyzed (4 .py + requirements.txt) (~782 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite loja.db, schema + seed no boot)
Entry point:   app.py (app.run porta 5000)
Endpoints:     20 endpoints — /, /health, /produtos (GET, POST), /produtos/busca, /produtos/<id> (GET, PUT, DELETE),
               /usuarios (GET, POST), /usuarios/<id>, /login, /pedidos (GET, POST), /pedidos/usuario/<id>,
               /pedidos/<id>/status, /relatorios/vendas, /admin/reset-db, /admin/query
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   5 analyzed | ~782 lines of code
Date:    2026-12-16

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 5 | LOW: 3

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: app.py:7, controllers.py:289
Description: SECRET_KEY fixa como 'minha-chave-super-secreta-123' no app.py e repetida literalmente na resposta do health_check.
Impact: Qualquer pessoa com acesso ao código (ou ao /health) pode forjar sessões/cookies assinados; o segredo não pode ser trocado por ambiente.
Recommendation: T-01 — mover para config/settings.py lendo SECRET_KEY do ambiente; nunca devolver segredos em respostas.

### [CRITICAL] SQL Injection (AP-02)
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 127-128, 140, 149-151, 155-166, 174, 188, 192, 220, 224, 279-281, 289-297; app.py:59-78
Description: Todas as queries são montadas por concatenação de strings com dados do request (login_usuario, criar_usuario, criar_produto, buscar_produtos, atualizar_status_pedido...). Em runtime, POST /login com email "x' OR '1'='1" e a mesma senha retornou 200 e o usuário Admin. /admin/query executa SQL arbitrário enviado no corpo.
Impact: Bypass de autenticação, leitura e destruição de qualquer tabela.
Recommendation: T-03 — placeholders (?) em 100% das queries; filtros dinâmicos com lista de parâmetros; remover execução de SQL livre.

### [CRITICAL] God Class / God File (AP-03)
File: models.py:1-314, app.py:1-88
Description: models.py concentra acesso a dados, regras de estoque, cálculo de desconto e serialização de 4 domínios (produtos, usuários, pedidos, relatórios); app.py mistura registro de rotas, endpoints admin com SQL direto e bootstrap.
Impact: Impossível testar em isolamento; qualquer mudança em um domínio afeta os demais.
Recommendation: T-02, T-05, T-08 — models por entidade, controllers por caso de uso, rotas em Blueprints.

### [CRITICAL] Endpoint administrativo/destrutivo sem autenticação (AP-04)
File: app.py:47-57, 59-78
Description: POST /admin/reset-db apaga todas as tabelas e POST /admin/query executa qualquer SQL, ambos sem autenticação alguma.
Impact: Qualquer cliente anônimo apaga ou altera o banco inteiro.
Recommendation: T-10 — exigir token administrativo vindo do ambiente (403 sem token) e restringir /admin/query a SELECT.

### [CRITICAL] Exposição de dados sensíveis (AP-05)
File: models.py:83, 99; controllers.py:284-289
Description: GET /usuarios e GET /usuarios/<id> devolvem o campo "senha" (em texto puro); GET /health devolve db_path, debug e secret_key.
Impact: Vazamento de credenciais de todos os usuários e do segredo da aplicação por endpoints públicos.
Recommendation: T-10 — serialização sem senha; health apenas com status e contagens.

### [HIGH] Armazenamento de senha inseguro (AP-06)
File: database.py:75-79, models.py:105-131
Description: Senhas gravadas e comparadas em texto puro (seed 'admin123', '123456'; INSERT e SELECT ... AND senha = '...').
Impact: Qualquer vazamento do banco expõe as senhas reais dos usuários.
Recommendation: T-11 — werkzeug generate_password_hash/check_password_hash (já disponível com Flask).

### [HIGH] Regra de negócio na camada errada / fat controller (AP-07)
File: models.py:133-169, 235-273; controllers.py:188-220, 237-255
Description: criar_pedido mistura validação de estoque, cálculo de total e escrita; relatorio_vendas calcula faixas de desconto dentro do acesso a dados; controllers disparam "e-mail/SMS/push" e notificações de status com print dentro do handler.
Impact: Regras de negócio sem lugar próprio, não reutilizáveis nem testáveis; efeitos colaterais acoplados ao HTTP.
Recommendation: T-05, T-06 — controllers orquestram; services para desconto e notificações.

### [HIGH] Estado global mutável / conexão global (AP-08)
File: database.py:4-10
Description: db_connection global única, aberta com check_same_thread=False e compartilhada por todas as requisições e threads.
Impact: Condições de corrida, transações de uma requisição misturadas com as de outra, impossível isolar em teste.
Recommendation: T-04 — conexão por requisição (flask.g + teardown_appcontext) e caminho do banco via config.

### [HIGH] Escrita multi-etapa sem transação (AP-10)
File: models.py:133-169
Description: criar_pedido insere o pedido, os itens e baixa o estoque em vários comandos sem transação explícita; a verificação de estoque é feita antes e a baixa depois, na conexão compartilhada.
Impact: Falha no meio deixa pedido sem itens ou estoque inconsistente; vendas concorrentes podem estourar o estoque.
Recommendation: T-04 — unidade de trabalho (with db:) e baixa condicional de estoque.

### [MEDIUM] Queries N+1 (AP-11)
File: models.py:171-201, 203-233, 235-254
Description: get_pedidos_usuario e get_todos_pedidos fazem 1 query por pedido para itens e 1 por item para o nome do produto; relatorio_vendas faz 5 queries separadas que cabem em uma agregação.
Impact: Número de queries cresce com pedidos × itens; latência degrada com o volume.
Recommendation: T-04 — JOIN itens_pedido × produtos com IN, e agregação única com SUM/CASE.

### [MEDIUM] Lógica duplicada (AP-12)
File: models.py:4-22, 24-41, 285-314, 171-201, 203-233; controllers.py:24-62, 64-96
Description: Mapeamento linha→dict de produto repetido 3 vezes; get_pedidos_usuario e get_todos_pedidos quase idênticos; validação de produto copiada entre criar_produto e atualizar_produto.
Impact: Correções precisam ser replicadas em vários pontos e já divergem (update não valida nome/categoria).
Recommendation: T-02 (serialização única no model) e T-06 (validador único).

### [MEDIUM] Validação de entrada ausente ou inconsistente (AP-13)
File: controllers.py:43-50, 169-170, 195-201, 239-240
Description: preco/estoque não são checados como número (string → TypeError → 500); login e atualizar_status chamam dados.get sem checar corpo nulo; pedido não valida quantidade positiva.
Impact: Erros 500 para entradas inválidas e dados inconsistentes gravados.
Recommendation: T-06/T-09 — validadores no controller lançando erro 400.

### [MEDIUM] Error handling descentralizado (AP-14)
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292; app.py:77-78
Description: Cada handler tem try/except Exception devolvendo str(e) ao cliente.
Impact: Mensagens internas (SQL, stack) vazam para o cliente; código repetitivo e inconsistente.
Recommendation: T-09 — AppError + @app.errorhandler central com 500 genérico.

### [MEDIUM] Debug/configuração insegura de runtime (AP-17)
File: app.py:8-9, 88
Description: DEBUG=True fixo, app.run(host="0.0.0.0", debug=True) e CORS(app) aberto para qualquer origem.
Impact: Debugger interativo do Werkzeug exposto na rede permite execução remota de código.
Recommendation: T-01 — FLASK_DEBUG/HOST/PORT/CORS_ORIGINS via ambiente, debug desligado por padrão.

### [LOW] print como mecanismo de log (AP-18)
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250; app.py:56, 83-86
Description: print() usado para log, erros e para simular envio de e-mail/SMS/push.
Impact: Sem níveis, sem destino configurável; mistura log com integração fake.
Recommendation: T-12 — logging padrão e NotificationService.

### [LOW] Imports sem uso (AP-19)
File: models.py:2, database.py:2
Description: import sqlite3 em models.py e import os em database.py nunca são usados.
Impact: Ruído e falsa dependência entre módulos.
Recommendation: T-12 — remover.

### [LOW] Magic numbers/strings (AP-20)
File: models.py:256-262; controllers.py:52, 242
Description: Faixas de desconto (10000/0.1, 5000/0.05, 1000/0.02), lista de categorias válidas e lista de status de pedido como literais soltos.
Impact: Regras de negócio escondidas no meio do código e difíceis de alterar com segurança.
Recommendation: T-12 — constantes nomeadas em um módulo de domínio.

## Deprecated APIs
Nenhuma API deprecated encontrada para Python 3.13 + Flask 3.1.1 + flask-cors 5.0.1 (greps de AP-16 sem ocorrências).

================================
Total: 17 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

> Confirmação: a execução parou aqui; a Fase 3 só começou depois do "y", dado pela instrução de execução completa do desafio. Nenhum arquivo do projeto foi alterado antes disso.
