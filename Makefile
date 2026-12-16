.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara888 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara888 demo

grafico:
	./bin/ara888 grafico assets/grafico.svg

serve:
	./bin/ara888 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara888 grafico /tmp/ara888-grafico-check.svg
	diff assets/grafico.svg /tmp/ara888-grafico-check.svg
	./bin/ara888 demo > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
