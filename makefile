# Makefile
all: install run
	echo OK
install: venv
	. venv/bin/activate && pip install -r requirements.txt

venv:
	test -d venv || virtualenv -p python3 --no-site-packages venv

run:
	uvicorn --host 0.0.0.0 --port 8005 src.app.server:app --reload
clean:
	rm -rf venv
	# find --n "*.pyc" -delete