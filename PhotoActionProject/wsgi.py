# Fichier WSGI (à vérifier sur PythonAnywhere)

import os
import sys

# Le chemin vers le dossier racine de ton projet (celui qui contient manage.py)
path = '/home/makhtardev/PhotoActionProject' # <-- VÉRIFIE CE CHEMIN !
if path not in sys.path:
    sys.path.append(path)

# Le nom de ton dossier de settings.py
os.environ['DJANGO_SETTINGS_MODULE'] = 'PhotoActionProject.settings' 

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()