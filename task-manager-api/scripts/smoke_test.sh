#!/usr/bin/env bash
# Smoke test dos endpoints ORIGINAIS do task-manager-api (rodar depois do seed)
# Uso: BASE_URL=http://127.0.0.1:5000 bash scripts/smoke_test.sh
source "$(dirname "$0")/smoke_lib.sh"
call GET  /                    200
call GET  /health              200
call GET  /tasks               200
call GET  /tasks/1             200
call GET  /tasks/9999          404
call POST /tasks               201 '{"title":"Nova task smoke","description":"teste","priority":2,"user_id":1,"category_id":1,"due_date":"2030-01-31","tags":["smoke","teste"]}'
call POST /tasks               400 '{"title":"ab"}'
call POST /tasks               400 '{"title":"Prioridade ruim","priority":9}'
call POST /tasks               404 '{"title":"Usuario inexistente","user_id":9999}'
call PUT  /tasks/11            200 '{"status":"in_progress","priority":1}'
call PUT  /tasks/11            400 '{"status":"voando"}'
call GET  "/tasks/search?q=login" 200
call GET  "/tasks/search?status=pending&priority=1" 200
call GET  /tasks/stats         200
call DELETE /tasks/11          200
call DELETE /tasks/11          404
call GET  /users               200
call GET  /users/1             200
call GET  /users/9999          404
call POST /users               201 '{"name":"Ana Teste","email":"ana@teste.com","password":"segredo1","role":"user"}'
call POST /users               409 '{"name":"Ana Dup","email":"ana@teste.com","password":"segredo1"}'
call POST /users               400 '{"name":"Email ruim","email":"nao-e-email","password":"segredo1"}'
call PUT  /users/4             200 '{"name":"Ana Atualizada"}'
call GET  /users/1/tasks       200
call POST /login               200 '{"email":"joao@email.com","password":"1234"}'
call POST /login               401 '{"email":"joao@email.com","password":"errada"}'
call DELETE /users/4           200
call GET  /reports/summary     200
call GET  /reports/user/1      200
call GET  /reports/user/9999   404
call GET  /categories          200
call POST /categories          201 '{"name":"QA","description":"Qualidade","color":"#123456"}'
call PUT  /categories/5        200 '{"name":"QA e Testes"}'
call DELETE /categories/5      200
call DELETE /categories/5      404
summary
