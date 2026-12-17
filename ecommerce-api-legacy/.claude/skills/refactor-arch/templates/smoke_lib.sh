#!/usr/bin/env bash
# Biblioteca mínima de smoke test HTTP (usada pela Fase 3 da skill refactor-arch)
BASE_URL="${BASE_URL:-http://127.0.0.1:5000}"
PASS=0; FAIL=0
call() { # call METHOD PATH EXPECTED_STATUS [JSON_BODY] [EXTRA_HEADER]
  local method="$1" path="$2" expected="$3" body="${4:-}" header="${5:-}"
  local args=(-s -o /tmp/smoke_body -w "%{http_code}" -X "$method" "$BASE_URL$path")
  [ -n "$body" ] && args+=(-H "Content-Type: application/json" -d "$body")
  [ -n "$header" ] && args+=(-H "$header")
  rm -f /tmp/smoke_body; local status; status=$(curl "${args[@]}")
  local excerpt; excerpt=$(tr -d '\n' < /tmp/smoke_body | cut -c1-110)
  if [ "$status" = "$expected" ]; then PASS=$((PASS+1)); echo "PASS  $method $path -> $status | $excerpt";
  else FAIL=$((FAIL+1)); echo "FAIL  $method $path -> $status (esperado $expected) | $excerpt"; fi
}
summary() { echo "----"; echo "Resultado: $PASS passaram, $FAIL falharam"; [ "$FAIL" -eq 0 ]; }
