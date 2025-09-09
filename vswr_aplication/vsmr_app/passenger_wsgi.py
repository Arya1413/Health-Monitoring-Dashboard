import os
import sys

print(os.path.dirname(__file__))
#sys.path.append(dirname("/home/acvb3qd18pn4/vsmr_app/vswr_aplication"))
#from vsmr_app.app import app

app_dir = (os.path.abspath(os.path.join(os.path.dirname(_file_), ''))
+ '/vswr_aplication/')
sys.path.append(app_dir)

sys.path.insert(0, os.path.dirname(__file__))
print(sys.path)
from app import app as application