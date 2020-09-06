import os
APP_NAME="PRASN PATRA"
APP_DESCRIPTION="API for managing Question Papers"
APP_VERSION="0.0.1"
API_PREFIX=os.environ.get('API_PREFIX', "")
MONGO_CONNECTION_STRING=os.environ['MONGO_CONN_STR']
#MONGO_CONNECTION_STRING="mongodb://root:example_pwd@localhost:27017/prasnpatra?authSource=admin"
KEYCLOAK_URL=os.environ.get('KEYCLOAK_URL', "http://ec2-13-232-168-171.ap-south-1.compute.amazonaws.com/auth/")
KEYCLOAK_REALM=os.environ.get('KEYCLOAK_REALM', "Prasn-Patra")
KEYCLOAK_CLIENT=os.environ.get('KEYCLOAK_CLIENT', "prasn-patra-ui")
KEYCLOAK_SECRETE=os.environ.get('KEYCLOAK_SECRETE', None)
HASH_SECRETE=os.environ.get('HASH_SECRETE', "secrete")