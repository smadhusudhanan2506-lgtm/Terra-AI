from setuptools import setup, find_packages

setup(
    name="terra-ai",
    version="1.0.0",
    description="Official Python SDK for TERRA AI Conversational Intelligence",
    author="TERRA AI Team",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.24.0"
    ],
    python_requires=">=3.9",
)

