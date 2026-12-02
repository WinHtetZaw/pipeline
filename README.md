# 1. Create the project directory
mkdir pipeline
cd pipeline

# 2. Create the Python file
touch pipeline.py

# 3. Initialize the project
uv init --python=3.13

# 4. Add dependencies
uv add pandas pyarrow

# 5. Check Python
uv run which python
uv run python -V

# 6. Execute the pipeline
uv run python pipeline.py 10

# 7. Create .gitignore
touch .gitignore