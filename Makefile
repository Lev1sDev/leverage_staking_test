clean:
	rm -rf dist build __pycache__ *.egg-info

format:
	poetry run isort src tests
	poetry run black --line-length=88 src tests

test:
	poetry run pytest --html=reports/report.html --css=static/report-style.css

check-black:
	poetry run black --check --diff --line-length=88 src tests

check-flake8:
	poetry run flake8 src tests

check-doc:
	poetry run pydocstyle src

check-lint:
	poetry run pylint --rcfile=.pylintrc src

check-mypy:
	poetry run mypy --explicit-package-bases src