from pathlib import Path
import os,secrets
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.environ.get('DJANGO_SECRET_KEY') or secrets.token_urlsafe(48)
DEBUG=False
ALLOWED_HOSTS=['127.0.0.1','localhost']
ROOT_URLCONF='wallet.urls'
INSTALLED_APPS=[]
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.middleware.csrf.CsrfViewMiddleware']
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'local_data'/'django.sqlite3'}}
DEFAULT_CHARSET='utf-8'
