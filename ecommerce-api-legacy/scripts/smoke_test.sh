#!/usr/bin/env bash
# Smoke test dos endpoints ORIGINAIS do ecommerce-api-legacy (mesmos casos do api.http)
# Uso: BASE_URL=http://127.0.0.1:3000 ADMIN_TOKEN=... bash scripts/smoke_test.sh
BASE_URL="${BASE_URL:-http://127.0.0.1:3000}"
source "$(dirname "$0")/smoke_lib.sh"
ADMIN="X-Admin-Token: ${ADMIN_TOKEN:-}"
call POST /api/checkout 200 '{"usr":"Guilherme","eml":"gui@fullcycle.com.br","pwd":"senhaforte","c_id":2,"card":"4111222233334444"}'
call POST /api/checkout 400 '{"usr":"João","eml":"joao@teste.com","pwd":"123","c_id":1,"card":"5111222233334444"}'
call POST /api/checkout 400 '{"usr":"Sem curso","eml":"x@teste.com"}'
call POST /api/checkout 404 '{"usr":"Curso X","eml":"y@teste.com","pwd":"abc","c_id":999,"card":"4111222233334444"}'
call POST /api/checkout 200 '{"usr":"Leonan","eml":"leonan@fullcycle.com.br","pwd":"123","c_id":2,"card":"4999000011112222"}'
call GET  /api/admin/financial-report 403
call GET  /api/admin/financial-report 200 '' "$ADMIN"
call DELETE /api/users/1 403
call DELETE /api/users/1 200 '' "$ADMIN"
call DELETE /api/users/9999 404 '' "$ADMIN"
call GET  /api/admin/financial-report 200 '' "$ADMIN"
summary
