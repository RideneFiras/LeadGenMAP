.PHONY: setup run-backend run-frontend build

setup:
	@echo "Setting up backend..."
	cd backend && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
	@echo "Setting up frontend..."
	cd frontend && npm install

run:
	cd backend && python3 main.py

build:
	docker-compose build

up:
	docker-compose up --build -d

stop:
	@echo "Stopping backends..."
	-docker-compose down
	-fuser -k 8000/tcp
