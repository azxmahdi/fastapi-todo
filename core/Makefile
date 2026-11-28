format:
	black .
	isort . --profile black --settings-path . --filter-files

lint:
	ruff check .
	
fix:
	autoflake --in-place --recursive .
	ruff check . --fix
	black .
	isort . --profile black --settings-path . --filter-files

check:
	black --check .
	isort --check-only . --profile black --settings-path . --filter-files
	ruff check .



clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".ruff_cache" -exec rm -rf {} +