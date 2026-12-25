from setuptools import setup, find_packages

setup(
    name="ticket-classifier",
    version="1.1.0",
    description="Rule-based auto-classifier for incoming support tickets.",
    packages=find_packages(exclude=["tests"]),
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "ticket-classifier=ticket_classifier.cli:main",
        ],
    },
)
