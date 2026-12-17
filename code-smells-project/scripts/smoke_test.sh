#!/usr/bin/env bash
# Smoke test dos endpoints ORIGINAIS do code-smells-project
# Uso: BASE_URL=http://127.0.0.1:5000 ADMIN_TOKEN=... bash scripts/smoke_test.sh
source "$(dirname "$0")/smoke_lib.sh"
call GET  /                       200
call GET  /health                 200
call GET  /produtos               200
call GET  "/produtos/busca?q=Mouse&preco_max=100" 200
call GET  /produtos/1             200
call GET  /produtos/9999          404
call POST /produtos               201 '{"nome":"Livro Clean Code","descricao":"Livro","preco":99.9,"estoque":5,"categoria":"livros"}'
call POST /produtos               400 '{"nome":"X"}'
call PUT  /produtos/11            200 '{"nome":"Livro Clean Code 2ed","preco":109.9,"estoque":4,"categoria":"livros"}'
call DELETE /produtos/11          200
call DELETE /produtos/11          404
call GET  /usuarios               200
call GET  /usuarios/1             200
call GET  /usuarios/9999          404
call POST /usuarios               201 '{"nome":"Ana Teste","email":"ana@teste.com","senha":"segredo1"}'
call POST /usuarios               400 '{"nome":"Sem email"}'
call POST /login                  200 '{"email":"joao@email.com","senha":"123456"}'
call POST /login                  401 '{"email":"joao@email.com","senha":"errada"}'
call POST /login                  401 '{"email":"x'"'"' OR '"'"'1'"'"'='"'"'1","senha":"x'"'"' OR '"'"'1'"'"'='"'"'1"}'
call POST /pedidos                201 '{"usuario_id":2,"itens":[{"produto_id":2,"quantidade":2},{"produto_id":3,"quantidade":1}]}'
call POST /pedidos                400 '{"usuario_id":2,"itens":[{"produto_id":9999,"quantidade":1}]}'
call POST /pedidos                400 '{"usuario_id":2,"itens":[]}'
call GET  /pedidos                200
call GET  /pedidos/usuario/2      200
call PUT  /pedidos/1/status       200 '{"status":"aprovado"}'
call PUT  /pedidos/1/status       400 '{"status":"voando"}'
call GET  /relatorios/vendas      200
# Endpoints administrativos (destrutivos) — sempre por último
if [ -n "${ADMIN_TOKEN:-}" ]; then
  call POST /admin/query          403 '{"sql":"SELECT COUNT(*) AS n FROM produtos"}'
  call POST /admin/query          200 '{"sql":"SELECT COUNT(*) AS n FROM produtos"}' "X-Admin-Token: $ADMIN_TOKEN"
  call POST /admin/query          400 '{"sql":"DELETE FROM produtos"}' "X-Admin-Token: $ADMIN_TOKEN"
  call POST /admin/reset-db       403
  call POST /admin/reset-db       200 '' "X-Admin-Token: $ADMIN_TOKEN"
else
  call POST /admin/query          200 '{"sql":"SELECT COUNT(*) AS n FROM produtos"}'
  call POST /admin/reset-db       200
fi
summary
