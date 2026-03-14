from setuptools import setup, find_packages

setup(
    name='series-framework',
    version='0.1.0',
    description='Generate and manage series framework documents for a 12-book intellectual historical thriller',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    author='Randy Pellegrini',
    url='https://github.com/rxpelle/series-framework',
    license='MIT',
    packages=find_packages(),
    python_requires='>=3.9',
    install_requires=[
        'click',
        'rich',
        'pyyaml',
        'anthropic',
    ],
    extras_require={
        'dev': [
            'pytest',
            'pytest-cov',
        ],
    },
    entry_points={
        'console_scripts': [
            'series-framework=series_framework.cli:main',
        ],
    },
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Text Processing :: Markup',
    ],
)
