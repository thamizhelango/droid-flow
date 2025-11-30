#!/usr/bin/env python3
"""
DroidFlow AI Setup Script

Agentic AI platform combining GELab-Zero, n8n, and AI agents
for intelligent Android automation.

For development installation:
    pip install -e .

For production installation:
    pip install .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements
requirements = (this_directory / "requirements.txt").read_text(encoding="utf-8")
install_requires = [
    line.strip() 
    for line in requirements.split("\n") 
    if line.strip() and not line.startswith("#") and not line.startswith("-")
]

setup(
    name="droidflow-ai",
    version="1.0.0",
    author="DroidFlow AI Contributors",
    author_email="droidflow@example.com",
    description="Agentic AI platform for Android automation with GELab-Zero and n8n",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/droidflow-ai",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/droidflow-ai/issues",
        "Documentation": "https://github.com/yourusername/droidflow-ai#readme",
        "Source Code": "https://github.com/yourusername/droidflow-ai",
    },
    license="MIT",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: System :: Emulators",
    ],
    keywords=[
        "android", "automation", "ai", "agent", "agentic-ai",
        "gelab-zero", "n8n", "gui", "testing", "adb", "rpa",
        "mobile", "langchain", "workflow",
    ],
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.10",
    install_requires=install_requires,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "ruff>=0.1.0",
            "mypy>=1.6.0",
            "black>=23.10.0",
            "isort>=5.12.0",
            "pre-commit>=3.5.0",
        ],
        "langchain": [
            "langchain>=0.0.340",
            "langchain-core>=0.1.0",
            "langchain-openai>=0.0.2",
        ],
        "docs": [
            "mkdocs>=1.5.0",
            "mkdocs-material>=9.4.0",
            "mkdocstrings[python]>=0.24.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "droidflow=src.api.server:run_server",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
