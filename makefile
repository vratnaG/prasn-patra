# Makefile
all: install run
	echo OK
install: venv
	. venv/bin/activate && pip install -r requirements.txt && pip install -r requirements-dev.txt


venv:
	test -d venv || virtualenv -p python3 --no-site-packages venv

DEV_ENV := MONGO_CONN_STR="mongodb://root:example_pwd@localhost:27017/prasnpatra?authSource=admin"

run:
	. venv/bin/activate && \
	export MONGO_CONN_STR="mongodb://root:example@192.168.43.157:27017/prasnpatra?authSource=admin" && \
	uvicorn --host 0.0.0.0 --port 8001 src.app.server:app --reload --root-path /pp
 
clean:
	rm -rf venv
	# find --n "*.pyc" -delete
testing:
	. venv/bin/activate && pytest
