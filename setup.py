"""
KERI Honey Producer POC - Setup Configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="keri-honey-producer-poc",
    version="0.1.0",
    author="KERI POC Team",
    author_email="poc@example.com",
    description="Proof of Concept for KERI-based honey producer identity and credentials",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/jminango20/KERI-POC",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=[
        "keri>=1.1.10",
        "pysodium>=0.7.12",
        "blake3>=0.3.3",
        "msgpack>=1.0.5",
        "cbor2>=5.4.6",
        "python-dateutil>=2.8.2",
        "jsonschema>=4.17.3",
        "click>=8.1.3",
        "rich>=13.4.2",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.3.0",
            "flake8>=6.0.0",
            "mypy>=1.4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "keri-honey=honey_producer.cli:main",
        ],
    },
)
