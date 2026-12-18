# Повторить работу: make all
PY ?= python3
N  ?= 1000000
# Lean-проект с Mathlib v4.31.0 для локальной проверки: make lean-local LEAN_PROJECT=<папка>
LEAN_PROJECT ?=

all: test run lean paper

test:                         # проверки функций
	$(PY) -m unittest discover src

run:                          # запуск и числа для статьи
	$(PY) experiment/run.py $(N)
	$(PY) experiment/to_tex.py

lean:                         # проверка доказательств на сервере курса
	$(PY) -c "import json; print(json.dumps({'lean_code': open('lean/Polite.lean', encoding='utf-8').read()}))" \
	  | curl -s -X POST https://scilibai.ru/grag/check -H 'Content-Type: application/json' -d @- \
	  | grep -q '"success": *true' && echo "Lean: принято"

lean-local:                   # та же проверка локально: Lean 4.31.0, Mathlib v4.31.0
	cd "$(LEAN_PROJECT)" && lake env lean "$(CURDIR)/lean/Polite.lean"

paper:                        # сборка статьи: tectonic (XeTeX); при pdfLaTeX — latexmk -pdf paper.tex
	cd paper && tectonic -X compile paper.tex

.PHONY: all test run lean lean-local paper
