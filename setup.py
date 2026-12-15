from setuptools import setup, find_packages

setup(
    name="analytics-sdk",
    version="1.0.0",
    description="Python SDK for the Analytics Platform",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="Logan Ning",
    author_email="loganning@example.com",
    url="https://github.com/your-org/analytics-sdk-python",
    license="MIT",
    packages=find_packages(),
    py_modules=["analytics_sdk"],
    python_requires=">=3.8",
    install_requires=[],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
