from setuptools import setup, find_packages

setup(
    name="postlight",
    version="1.0.0",
    description="A privacy-first API testing TUI tool - lightweight alternative to Postman",
    author="Postlight Team",
    packages=find_packages(),
    install_requires=[
        "textual>=0.40.0",
        "requests>=2.31.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "postlight=postlight.gui:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Software Development :: Testing",
    ],
)
