.PHONY: test quality demo build

quality:
	ruff format --check .
	ruff check .
	mypy src/casecommit

test:
	pytest --cov=casecommit --cov-branch --cov-report=term-missing

demo:
	casecommit demo

build:
	python -m build
