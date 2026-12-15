from urllib.request import urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
import os
base = 'http://127.0.0.1:' + os.getenv('PORT','8765')
paths = ['/health','/predict?'+urlencode({'text':'Ошибка игры'}),'/predict','/missing']
for path in paths:
    try:
        with urlopen(base+path,timeout=5) as r:
            print(r.status,r.read().decode('utf-8'))
    except HTTPError as e:
        print(e.code,e.read().decode('utf-8'))
