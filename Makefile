# Повторить работу: make all
PY ?= python3
N  ?= 1000000

all: test run lean paper

test:                         # проверки функций
	$(PY) -m unittest discover src

run:                          # запуск и числа для статьи
	$(PY) experiment/run.py $(N)
	$(PY) experiment/to_tex.py

lean:                         # проверка доказательств на сервере курса: печатает ответ, падает при ошибке
	$(PY) -c "import json; print(json.dumps({'lean_code': open('lean/Polite.lean', encoding='utf-8').read()}))" \
	  | curl -s -X POST https://scilibai.ru/grag/check -H 'Content-Type: application/json' -d @- \
	  | tee /dev/stderr | grep -q '"success": *true' && echo && echo "Lean: принято"

lean-local:                   # локально: Lean 4.31.0 и Mathlib v4.31.0 по lean/lake-manifest.json (кэш Mathlib ~5 ГБ)
	cd lean && lake exe cache get
	cd lean && lake env lean Polite.lean > axioms.log; s=$$?; cat axioms.log; exit $$s
	test "$$(grep -c 'depends on axioms' lean/axioms.log)" -eq 4   # четыре строки #print axioms
	! grep -q sorryAx lean/axioms.log
	@echo "Lean: принято локально, sorryAx нет"

paper:                        # сборка статьи: tectonic (XeTeX); проверено на macOS
	cd paper && tectonic -X compile paper.tex

.PHONY: all test run lean lean-local paper
