# 06 — Validação (Fase 3)

A refatoração só está pronta quando a aplicação **sobe** e **todos os endpoints originais respondem**.

## 1. Baseline (antes de modificar)
1. Instale dependências no ambiente isolado (Python: `python -m venv .venv && .venv/bin/pip install -r requirements.txt`;
   Node: `npm ci` ou `npm install`).
2. Rode seeds documentados (ex.: `python seed.py`) e suba com o comando do README.
3. Rode o smoke test (passo 3) e guarde a saída como baseline.

## 2. Boot pós-refatoração
- Suba com o **mesmo comando** do README original. Redirecione stdout/stderr para um log.
- Critério: processo vivo após alguns segundos, porta respondendo, nenhum `Traceback`, `Error`,
  `UnhandledPromiseRejection` no log. Confira com `grep -nE "Traceback|Error|Unhandled" boot.log`.

## 3. Smoke test dos endpoints
- Copie `templates/smoke_lib.sh` para `scripts/smoke_lib.sh` e crie `scripts/smoke_test.sh` com uma linha
  `call MÉTODO caminho STATUS_ESPERADO [json] [header]` para **cada** endpoint do inventário da Fase 1,
  incluindo pelo menos um caso de erro por recurso (404/400) e os endpoints admin por último.
- Use dados do seed para ids. Rode: `BASE_URL=http://127.0.0.1:<porta> bash scripts/smoke_test.sh`.
- O script termina com `Resultado: X passaram, Y falharam` e exit code != 0 se houver falha.

## 4. Comparação com o baseline
- Status codes e chaves JSON devem ser iguais. Diferenças aceitas **somente** quando corrigem um finding de
  segurança (ex.: login com SQL injection que antes dava 200 agora dá 401; endpoint admin sem token agora
  dá 403; senha removida da resposta). Liste cada uma em "Behavior changes".

## 5. Re-auditoria rápida
Rode de novo os greps dos anti-patterns corrigidos (catálogo, seção "Sinais"). Os que foram tratados não
podem mais aparecer; os que ficaram devem ser listados como "não resolvidos" com motivo.

## 6. Encerramento
Derrube o servidor (`kill <pid>`), apague bancos gerados no teste se não fazem parte do projeto e imprima o
bloco "PHASE 3: REFACTORING COMPLETE" com ✓ apenas no que foi executado e passou.
