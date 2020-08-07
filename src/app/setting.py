import os
APP_NAME="PRASN PATRA"
APP_DESCRIPTION="API for managing Question Papers"
APP_VERSION="0.0.1"
API_PREFIX=os.environ.get('API_PREFIX', "")
MONGO_CONNECTION_STRING=os.environ['MONGO_CONN_STR']
#MONGO_CONNECTION_STRING="mongodb://root:example_pwd@localhost:27017/prasnpatra?authSource=admin"
