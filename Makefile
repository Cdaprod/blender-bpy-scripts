.PHONY: tree test

tree:
	@find . -maxdepth 4 -type f | sort

test:
	python -m pytest -q
