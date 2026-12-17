# 03 — Template do Relatório de Auditoria (Fase 2)

O relatório é impresso no terminal e, quando pedido, salvo em `reports/audit-project-<n>.md`.
Use **exatamente** esta estrutura. Campos entre `<>` são preenchidos; nada de seções extras no meio.

````markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta do projeto>
Stack:   <Linguagem> + <Framework versão>
Files:   <N> analyzed | ~<L> lines of code
Date:    <AAAA-MM-DD>

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Nome do anti-pattern> (<AP-xx>)
File: <caminho/arquivo.ext>:<linha> | <linha-início>-<linha-fim>[, <outro arquivo>:<linhas>]
Description: <o que foi encontrado, citando o trecho/identificador real>
Impact: <consequência concreta: segurança, manutenção, teste, performance>
Recommendation: <transformação do playbook (T-xx) e o resultado esperado>

### [HIGH] ...

### [MEDIUM] ...

### [LOW] ...

## Deprecated APIs
<lista "API → substituto (arquivo:linha)" ou "Nenhuma API deprecated encontrada para <versões>">

================================
Total: <n> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````

## Regras de preenchimento

1. **Ordem:** todos os CRITICAL, depois HIGH, MEDIUM, LOW. Dentro da severidade, ordem do catálogo (AP-01 → AP-20).
2. **Linhas exatas:** confira cada número de linha no arquivo antes de escrever. Para trechos, use
   início-fim. Várias ocorrências: `models.py:202, 221-224, 231-235`.
3. **Um finding por (anti-pattern × arquivo ou trecho coeso).** Não infle a contagem repetindo o mesmo
   problema linha a linha; também não esconda arquivos diferentes num único finding genérico.
4. **Description** cita o identificador real (função, variável, rota). Nada de "código ruim".
5. **Summary e Total** batem com a quantidade de blocos `### [SEVERIDADE]`.
6. A seção **Deprecated APIs** sempre existe (mesmo vazia, com a frase "Nenhuma...").
7. A última linha é sempre a pergunta de confirmação — e a execução para nela.
