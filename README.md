## Basic CRUD operations on Mongo DB using Motor API.
This package is created to learn mongodb concepts 
### Manage repository using poerty
- Install poetry as system-wide application to make it independent of python virtual enviroments 
- To create repo using poetry 
    - poetry new mongo_intro  
- To use virtual envs from project  
    - poetry config virtualenvs.in-project true  
- To add group Dependencies and Add Extras
    - poetry add --group dev black flake8 isort mypy pylint  
    - poetry add --group test pytest faker  

- Start Development
    - In the project directory, perceieve_py
        - poetry install
        - poetry run python mongo_intro/check_mongo.py
    - To run unittests
        - poetry run pytest tests
    - To run particular unittest
        - poetry run pytest tests/unit/\<filename\>.py 

### Atlas Vector Search & Tabular Output Features
This project incorporates advanced functionalities to connect with MongoDB Atlas:
- **Vector Index Management (`create_vector_index.py`)**: Programmatically creates, deletes, and manages vector indexes on your MongoDB collections for efficient similarity mapping.
- **Vector Search Execution (`atlas_vector_search.py`)**: Queries indexed datasets with multidimensional vectors alongside standard MongoDB filters (like years and genres).
- **Tabular Formatted Results**: Dynamically outputs the queried embedded documents directly to the terminal securely through a beautifully formatted grid powered by the `tabulate` library.

### Dependencies
While this project natively uses Poetry for package management, a standard `requirements.txt` has also been exported.
To install using Pip instead of Poetry:
```bash
pip install -r requirements.txt
```

### Usage
Execute the search client:
```bash
python mongo_intro/atlas_vector_search.py
# or with poetry
poetry run python mongo_intro/atlas_vector_search.py
```