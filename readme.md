# Komunikace pro simulace Expedice Mars
Cílem projektu je zajistit komunikaci mezi posádkou a organizátory po síti tak, aby nebyl potřeba internet. 

## Použití

### Posádka

- navštíví IP serveru `/` a zvolí jméno komunikujícího

### Organizátoři

- navštíví IP serveru `/admin` a zadají heslo `hroch314`
- počítač, který slouží jako server, může použít `127.0.0.1:8000/admin`, po přihlášení je tam vidět IP pro ostatní
- nastaví jména členů posádky, začátek simulace a další nastavení.
- v sekci Poplach spustí výstražné sdělení pro dashboardy nebo poplach ukončí; poplach zůstává aktivní i po restartu serveru a chat zůstává dostupný.
- v kartě Co vidí posádka může na vyžádání zjistit otevřené moduly na připojených dashboardech.

## Kroky pro spuštění

### MacOS / Linux

1. nainstalovat python. Dělal jsem to na 3.11 a mělo by to fungovat na novějších.
2. clone tohoto repa někam do složky
3. v terminálu:
    - `pip install pipenv`
    - `cd path/to/cloned/folder`
    - `pipenv install` pro instalaci knihoven
    - `pipenv shell` pro zapnutí venv
4. Několik možností spuštění:
    - (dopoučeno): Gunicorn: `gunicorn -k eventlet -w 1 -b 0.0.0.0:8000 --reload --access-logfile - --access-logformat '%(h)s %(m)s %(s)s %(U)s' 'application:create_app()'`
    - Gunicorn bez requestů v terminálu: `gunicorn -k eventlet -w 1 -b 0.0.0.0:8000 'application:create_app()'`

### Windows

Nemám windows, prosím odzkoušet a doplnit sem / říct Pípovi

### Docker
1. Nainstalovat docker a docker-compose
2. clone tohoto repa někam do složky
3. v terminálu:
    - cd path/to/cloned/folder
    - `docker compose up -d --build`

Databáze zpráv je uložená v `instance/database.db` a složka `instance` je připojená z hostitele do kontejneru. Proto ji `git pull` ani nové sestavení kontejneru tímto příkazem nesmaže. Složka `instance` není součástí Gitu; zálohuj ji samostatně.

Aplikace používá místní čas serveru. Docker image je nastavený na `Europe/Prague`; při spuštění mimo Docker musí být místní časové pásmo nastavené na hostitelském systému.

## Použité technologie

- Flask
- Flask-SocketIO
- lokální kopie Socket.IO klienta, aby chat fungoval zcela bez internetu.
- gunicorn s workerem eventlet

by Josef Lát
