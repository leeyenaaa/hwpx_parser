from setuptools import setup, find_packages

setup(
    name='hwpx_parser', 
    version='1.0',
    description='A tool to parse and handle hwpx files',  
    packages=find_packages(),  
    install_requires=[  
        'lxml==5.3.0',
        'requests', 
        'beautifulsoup4==4.12.3',
        'numpy==2.0.2',
        'soupsieve==2.6',
        'xmltodict==0.14.2'
    ],
    python_requires='>=3.9',
)
