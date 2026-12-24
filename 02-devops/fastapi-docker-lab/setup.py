"""Build script to compile app/scoring.py into a native C extension via Cython (Task 4)."""

from Cython.Build import cythonize
from setuptools import Extension, setup

extensions = [
    Extension("app.scoring", ["app/scoring.py"]),
]

setup(
    name="fastapi-docker-lab-scoring",
    ext_modules=cythonize(
        extensions,
        compiler_directives={"language_level": "3"},
    ),
)
