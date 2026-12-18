# CERTI in sviluppo su WSubuntu

Obiettivo: **secondo PC di sviluppo**, senza sostituire Windows, ALLIA o Beta.
Avvio su Ubuntu Desktop 24.04, da VS Code nella sessione Ubuntu. Non usare il
terminale di Windows, il server, lo Spark o una cartella di ALLIA. Nessuna VPN
aziendale o chiave Beta è necessaria per sviluppare con dati di prova.

## 1. Arrivare al progetto

In VS Code → **Git: Clone** → `https://github.com/sirebh-a11y/certi_nt.git`.
Usare l'account autorizzato al repository, non presumere che l'accesso a
ALLIA o l'account Codex bastino. Aprire **la radice `certi_nt`** e una nuova
chat Codex qui. Se esiste già, aprirla senza clonare sopra. Leggere
[la consegna](../../CERTI_RIPRESA.md). Non copiare `.git`, `.env`, ambienti,
volumi, storage, backup, chiavi o cartelle temporanee da Windows.

Verifiche iniziali da Bash, nessun servizio da fermare:

```bash
pwd -P
git rev-parse --show-toplevel
git status -sb
git log -3 --oneline
git ls-remote origin refs/heads/main
docker context show
docker compose version
```

Controllare anche che il motore Docker sia **locale** (contesto, endpoint,
eventuali `DOCKER_HOST`/`DOCKER_CONTEXT`). Se non è chiaro, fermarsi. Poi:

```bash
docker compose ls -a
docker volume ls --filter name=certi-wsubuntu
ss -ltn | grep -E ':(8000|8198|8100|8517|18025)[[:space:]]'
```

Se la macchina ha già un progetto/volume CERTI, individuarne proprietario e dati
prima di avviarlo. Non aggirare permessi Docker. Se GitHub e HEAD differiscono,
verificare i cambi prima del pull. Non cambiare branch né fare reset per
aggirare conflitti. Per passare da un PC all'altro terminare con commit/push
autorizzati e ripartire dall'ultimo commit verificato.

## 2. Profilo locale da predisporre solo dopo il via

La porta host **8000 è di Qwen/Spark** (anche se il tunnel è momentaneamente
spento); lasciare libera anche la 8198 di ALLIA. Il [Compose base](../../docker-compose.yml)
pubblica la 8000 direttamente: cambiare soltanto `.env` o il valore Vite **non
basta**. Non avviare un semplice `docker compose up`. Se una delle tre porte
proposte è occupata, concordare un'altra porta e allineare anche API e CORS.

Creare su Ubuntu, **fuori da Git**, la cartella privata `~/.config/certi-dev`
(700). Solo su installazione nuova, creare `local.env` (600) con le due variabili
`CERTI_DEV_PG` e `CERTI_DEV_KEY`, ciascuna con un diverso segreto casuale locale
di 32 byte in esadecimale. Generarli direttamente sul PC senza stamparli né
incollarli in chat. Non rigenerarli a ogni avvio: password del volume e chiave
dei segreti applicativi devono restare coerenti. Non esportare valori omonimi
nella shell. Non usare credenziali aziendali. Verificare che non esistano
`backend/.env` o configurazioni Vite locali inattese.

Salvare **esattamente** il blocco seguente come `~/.config/certi-dev/ports.yaml`.
È un esempio di configurazione esclusivamente per sviluppo; non modifica
i Compose versionati. Richiede Compose con `!override` e `!reset`: se non accettati
non ripiegare sul file base. Il profilo fissa esplicitamente l'ambiente di
test locale per non ereditare connessioni reali dalla shell.

```yaml
services:
  postgres:
    ports: !reset []
    environment: !override
      POSTGRES_DB: certi_dev
      POSTGRES_USER: certi_dev
      POSTGRES_PASSWORD: ${CERTI_DEV_PG:?manca il segreto PostgreSQL locale}
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "certi_dev", "-d", "certi_dev"]
      interval: 3s
      timeout: 3s
      retries: 30
  mailhog:
    ports: !override ["127.0.0.1:18025:8025"]
  backend:
    ports: !override ["127.0.0.1:8100:8000"]
    environment: !override
      ENV: development
      APP_SECRET_KEY: ${CERTI_DEV_KEY:?manca il segreto app locale}
      DATABASE_URL: postgresql+psycopg://certi_dev:${CERTI_DEV_PG:?manca il segreto PostgreSQL locale}@postgres:5432/certi_dev
      CORS_ORIGINS: http://127.0.0.1:8517
      SMTP_HOST: mailhog
      SMTP_PORT: "1025"
      DDT_SNAPSHOT_ENABLED: "false"
      DDT_REVISIONS_ENABLED: "false"
      DDT_WORD_REUSE_ENABLED: "false"
      DDT_QUALITY_EMAIL: ""
      ESOLVER_PASSWORD: ""
      QUARTA_PASSWORD: ""
      OPENAI_API_KEY: ""
  frontend:
    ports: !override ["127.0.0.1:8517:5173"]
    environment: !override
      VITE_API_BASE_URL: http://127.0.0.1:8100/api
```

## 3. Avvio, arresto e verifica

Dalla radice del clone, in Bash, ridefinire `dc` a ogni nuovo terminale.
`config -q` non stampa i segreti. Se un controllo fallisce **fermarsi**:
non proseguire incollando tutti i comandi.

```bash
dc=(docker compose -p certi-wsubuntu --env-file "$HOME/.config/certi-dev/local.env" -f docker-compose.yml -f "$HOME/.config/certi-dev/ports.yaml")
"${dc[@]}" config -q
"${dc[@]}" config --services
```

Prima del primo avvio, verificare la configurazione risolta senza riversarla in
chat o in file di log. Se c'è `jq`, questa vista mostra solo parametri non sensibili:

```bash
"${dc[@]}" config --format json | jq '{name,ports:(.services|map_values(.ports)),db:.services.postgres.environment.POSTGRES_DB,api:.services.frontend.environment.VITE_API_BASE_URL,cors:.services.backend.environment.CORS_ORIGINS,volume:.volumes.postgres_data.name}'
```

Attesi: solo `certi-wsubuntu`, PostgreSQL `certi_dev` interno senza porte host,
volume `certi-wsubuntu_postgres_data`, API 8100, frontend 8517, MailHog 18025
solo su 127.0.0.1. Backend verso `postgres:5432/certi_dev`, mail solo a MailHog.
Confermare che i flag DDT siano disattivati e le credenziali esterne vuote.
Il backend inizializza e può aggiornare il DB all'avvio, anche senza browser.
Non avviarlo mai contro un DB remoto o un clone di dati reali non autorizzato.

Dopo il via all'installazione locale (download di immagini e dipendenze):

```bash
"${dc[@]}" up -d --wait postgres mailhog
"${dc[@]}" exec -T postgres pg_isready -U certi_dev -d certi_dev
```

Solo se pronto:

```bash
"${dc[@]}" up -d --build backend frontend
"${dc[@]}" ps
```

Dopo l'inizializzazione:

```bash
curl -fsS http://127.0.0.1:8100/api/health
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8517/
```

- Attesi `{"status":"ok"}` e HTTP 200. Aprire **http://127.0.0.1:8517** in
  Chrome su Ubuntu. Verificare che la pagina invii le richieste alla 8100,
  il login e la navigazione, non solo il footer. Mail di prova: http://127.0.0.1:18025.
- Su DB nuovo il [bootstrap](../../backend/app/startup/bootstrap.py) crea il primo
  amministratore locale (`bootstrap_admin_user`, `admin@certi.local`) e richiede
  il cambio password. Recuperare la credenziale iniziale dalla funzione, non
  scriverla nei verbali. Se il DB esiste non azzerarlo. Il bootstrap carica anche
  dati base da Git; non troverai gli storici Windows/Beta. Eventuale trasferimento
  di **dati di sviluppo**: lavoro distinto, con consenso, DB, storage e chiavi coerenti.
- Il timer Quarta rimane presente. Senza password può segnalare connessione non
  configurata; non aggiungere credenziali reali per far sparire l'avviso. Ambiente
  non configurato per integrazioni ≠ prova end-to-end con eSolver, Quarta o AI.
- Problemi: controllare i log mirati senza divulgarne i segreti, autorizzazioni
  di `backend/storage`, file serviti da Vite e console browser. Non fare `chmod 777`.
  Usare un profilo browser di prova per test automatici. Verificare che ALLIA
  sia rimasta invariata. Per fermare solo questa installazione, su richiesta:
  `"${dc[@]}" stop`. Mai `down -v`. Nessuna cancellazione volumi o pulizia globale.

## 4. Prove su dati fittizi

Prima prova senza AI né DB operativo, dopo la build, dalla radice con lo stesso
array `dc`. L'immagine backend **non** contiene i test: in sviluppo li rende
disponibili il montaggio `./backend:/app`. Usare `run` separato senza porte,
senza dipendenze, con DB in memoria per i test mirati:

```bash
"${dc[@]}" run --rm --no-deps -e DATABASE_URL=sqlite:///:memory: backend python -m pytest -q -rs tests/test_impol_certificate_numbers.py tests/test_ddt_daily_schedule.py tests/test_supplier_kpi_xlsx_format.py
```

Per il frontend da una copia pulita, Node 24 su Ubuntu. Il test requisiti legge
anche `backend/tests/fixtures/customer_requirement_presence.json`, non presente
nel solo container frontend. Il progetto usa `node --test`, non `npm test`.

```bash
cd frontend
node --test
```

Build completa in clone/copia di test senza dipendenze preesistenti: `npm ci`
dal lockfile, poi `VITE_API_BASE_URL=http://127.0.0.1:8100/api npm run build`.
Non lanciare `npm ci` sul volume di un frontend attivo. Non usare il bundle
locale come pacchetto Beta. Tornare alla radice prima dei comandi Compose.

Per prove estese preparare un ambiente di test dedicato (Python 3.11,
[requirements](../../backend/requirements.txt), PostgreSQL 16 sacrificabile,
LibreOffice e Tesseract come nel [Dockerfile](../../backend/Dockerfile)).
Da `backend`: `python -m pytest -q -rs tests`. Verificare le fixture necessarie
e riferire anche i test saltati: non equivale a copertura completa.

| Verifica facoltativa, solo in collaudo | Vincolo da rispettare |
| --- | --- |
| `DDT_TEST_POSTGRES_URL` | PostgreSQL su loopback, database dedicato `certi_ddt_test…` |
| `CERTI_AI_REUSE_TEST_DATABASE_URL` | `127.0.0.1:55439/certi_ai_reuse` |
| `CERTI_EXTERNAL_WAIT_TEST_DATABASE_URL` | `127.0.0.1:55440/certi_ddt_test_external_wait` |
| `CERTI_TEST_RENDER_PDF=1` | conversione vera, solo documenti di prova |

Usare URL SQLAlchemy `postgresql+psycopg` e verificare i controlli in ciascun
test. Il loopback di un container non è quello dell'host: eseguire le prove
PostgreSQL da Ubuntu contro istanze locali isolate, senza allentare le protezioni.
Non usare DB di sviluppo, tunnel SSH o DB Beta come destinazione. I test
non autorizzano chiamate AI a pagamento.

**Esito minimo da riferire a Silvano:** commit, stato dei quattro servizi,
URL effettivo, login/UI, test eseguiti e limiti, stato di ALLIA. Accesso SSH e
pubblicazione Beta sono una [procedura distinta](../deploy/beta_da_ubuntu.md).
