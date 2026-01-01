import os
import ast
import pkg_resources

# Mapping of PyPI package names to actual import names
PACKAGE_TO_IMPORT_MAP = {
    "beautifulsoup4": "bs4",
    "djangorestframework": "rest_framework",
    "djangorestframework-simplejwt": "rest_framework_simplejwt",
    "Pillow": "PIL",
    "PyYAML": "yaml",
    "pyOpenSSL": "OpenSSL",
    "python-dateutil": "dateutil",
    "python-dotenv": "dotenv",
    "python-decouple": "decouple",
    "dj-database-url": "dj_database_url",
    "django-cors-headers": "corsheaders",
    "django-crispy-forms": "crispy_forms",
    "django-extensions": "django_extensions",
    "django-filter": "django_filters",
    "django-storages": "storages",
    "django-widget-tweaks": "widget_tweaks",
    "django-redis": "django_redis",
    "django-q": "django_q",
    "django-ipware": "ipware",
    "django-allauth": "allauth",
    "django-ckeditor": "ckeditor",
    "django-simple-history": "simple_history",
    "channels-redis": "channels_redis",
    "twilio": "twilio",
    "stripe": "stripe",
    "psycopg2-binary": "psycopg2",
    "psycopg2": "psycopg2",
    "redis": "redis",
    "sentry-sdk": "sentry_sdk",
    "Markdown": "markdown",
    "reportlab": "reportlab",
    "xhtml2pdf": "xhtml2pdf",
    "weasyprint": "weasyprint",
    "xlwt": "xlwt",
    "openpyxl": "openpyxl",
    "pandas": "pandas",
    "numpy": "numpy",
    "matplotlib": "matplotlib",
    "scipy": "scipy",
    "nltk": "nltk",
    "scikit-learn": "sklearn",
    "torch": "torch",
    "transformers": "transformers",
    "openai": "openai",
    "langchain": "langchain",
    # Add more mappings as needed
}

# Packages known to be used as runners, drivers, or standard library backports that might not be imported directly
KNOWN_RUNNERS_OR_DRIVERS = {
    "uvicorn", "daphne", "gunicorn", "whitenoise", "psycopg2-binary", "psycopg2",
    "django-debug-toolbar", "pytest", "pytest-django", "coverage", "flake8", "black",
    "pip", "setuptools", "wheel", "flower", "celery", "ipython", "dj-database-url", 
    "python-dotenv", "python-decouple", "django-extensions", "django-cors-headers",
    "django-storages", "django_cleanup", "django-widget-tweaks", "django-crispy-forms",
    "django-allauth", "django-ckeditor", "django-filter", "django-import-export",
    "django-ranged-response"
}

def get_installed_packages():
    """Parses requirements.txt to get a list of installed packages."""
    if not os.path.exists('requirements.txt'):
        print("requirements.txt not found.")
        return []
    
    with open('requirements.txt', 'r') as f:
        requirements = [line.strip().split('==')[0].split('>=')[0].split('<')[0] for line in f if line.strip() and not line.startswith('#')]
    return requirements

def get_codebase_imports(root_dir):
    """Scans all .py files in the root_dir and extracts top-level imports."""
    imports = set()
    for subdir, _, files in os.walk(root_dir):
        if 'venv' in subdir or '.git' in subdir or '__pycache__' in subdir or 'node_modules' in subdir:
            continue
        
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(subdir, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        tree = ast.parse(f.read())
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    imports.add(alias.name.split('.')[0])
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    imports.add(node.module.split('.')[0])
                except Exception as e:
                    pass # Ignore parse errors for now
    return imports

def audit_dependencies():
    requirements = get_installed_packages()
    codebase_imports = get_codebase_imports('.')
    
    unused_packages = []
    
    import_map_reverse = {v: k for k, v in PACKAGE_TO_IMPORT_MAP.items()}

    print(f"Total Requirements Listed: {len(requirements)}")
    print(f"Total Unique Imports Found: {len(codebase_imports)}")
    print("-" * 30)

    for req in requirements:
        req_lower = req.lower()
        possible_import_name = PACKAGE_TO_IMPORT_MAP.get(req, req).lower()
        possible_import_name_alt = req.replace('-', '_').lower() # Common pattern: django-filter -> django_filters
        
        found = False
        
        # Check direct match (case-insensitive)
        for imp in codebase_imports:
            imp_lower = imp.lower()
            if imp_lower == req_lower or imp_lower == possible_import_name or imp_lower == possible_import_name_alt:
                found = True
                break
        
        # Check if mapped name is found
        if not found:
             # Heuristic: check if any import starts with the package name (e.g. 'google.cloud' from 'google-cloud')
             if any(imp.lower().startswith(req_lower.replace('-', '_')) for imp in codebase_imports):
                 found = True

        if not found:
            if req in KNOWN_RUNNERS_OR_DRIVERS:
                print(f"[INFO] {req} not directly imported, but is a known runner/driver/tool.")
            else:
                unused_packages.append(req)

    print("-" * 30)
    print(f"Found {len(unused_packages)} potentially unused packages:")
    for pkg in unused_packages:
        print(f"  - {pkg}")

if __name__ == "__main__":
    audit_dependencies()
