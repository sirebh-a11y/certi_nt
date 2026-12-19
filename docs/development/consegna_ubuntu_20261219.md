# CERTI · Consegna da Ubuntu a Windows del 19 dicembre 2026

**Sviluppo Ubuntu operativo.** I quattro test di recupero sono stati corretti
e verificati su Ubuntu. Segue la consegna per la revisione indipendente da
Windows. La sezione storica conserva i risultati precedenti.

## Alla ripresa su Windows o Ubuntu

- Controllare ramo, modifiche locali e `main` effettivo su GitHub. Confrontare
  eventuali novità prima di scrivere. Con copia pulita, su indicazione di
  Silvano, aggiornare solo in avanzamento lineare con `git pull --ff-only origin main`.
  Se i rami divergono, preservare il lavoro di entrambe le postazioni.
- Prima di ripetere una modifica, controllare il commit ricevuto e la
  consegna più recente. Commit, push e deploy richiedono autorizzazioni
  distinte di Silvano.
- Al prossimo passaggio indicare nella consegna condivisa il PC di origine,
  il commit verificato, le prove eseguite, eventuali limiti e il prossimo passo.
  Distinguere il lavoro locale da quello pubblicato. Git non trasferisce
  database, file di sviluppo, configurazioni locali o conversazioni di Codex.

## Recupero DDT su PostgreSQL · correzione su Ubuntu

Base della modifica `c48c6917`. Il [file di test](../../backend/tests/test_quarta_taglio_ddt_recovery.py)
contiene i quattro casi seguenti nella classe `RecoveryPostgresTest`.

- `test_first_install_ddl_is_transactional`
- `test_old_alpha_prepare_preview_apply_preserves_existing_data`
- `test_preparation_refuses_concurrent_writer`
- `test_preparation_rolls_back_both_columns_on_failure`

### Causa verificata e modifica

Prima della correzione tutti e quattro i casi sono falliti su PostgreSQL 16.16
isolato con `DependentObjectsStillExist`, prima di esercitare il recupero.
La preparazione partiva dallo schema corrente e rimuoveva quattro tabelle
per simulare la vecchia installazione. La chiave esterna
`quarta_taglio_ddt_word_repairs.item_id`, introdotta dopo questi test,
faceva ancora riferimento a `quarta_taglio_ddt_work_items`.

La funzione di test `drop_ddt_queue_tables` sostituisce le due liste duplicate
in `old_alpha_schema()` e nella prova di prima installazione. Nella stessa
transazione SQLAlchemy ordina le rimozioni in base alle chiavi esterne.
L'elenco è limitato alle quattro tabelle della coda e a `DdtWordRepair`.
Con `checkfirst=False` una tabella attesa ma assente continua a far fallire
la preparazione. Nessun nuovo `CASCADE`. La pulizia finale dello schema
temporaneo era già presente. Invariati i controlli, i modelli, le migrazioni,
il codice applicativo e la procedura di deploy.

### Risultati dopo la correzione

| Prova | Superati | Falliti | Saltati |
| --- | ---: | ---: | ---: |
| Quattro esecuzioni singole su PostgreSQL 16.16 | 4 | 0 | 0 |
| Intera classe PostgreSQL | 11 | 0 | 0 |
| Intero file | 19 | 0 | 0 |
| Backend completo con PostgreSQL isolato e PDF reali | 1524 | 0 | 2 |
| Frontend con Node 24 | 75 | 0 | 0 |

I gruppi si sovrappongono. Nei log PostgreSQL delle prime tre prove risultano
12 preparazioni storiche, con le tabelle dipendenti rimosse prima delle quote.
Una verifica separata ha confermato che restano le altre 45 tabelle e che
una dipendenza aggiuntiva imprevista blocca l'operazione. Le altre simulazioni
di schemi storici esaminate non rimuovono la tabella delle quote DDT.

Rispetto all'audit precedente i quattro fallimenti sono risolti, a parità
di 1.526 casi raccolti. I due salti riguardano ancora le varianti SQLite
di prove di concorrenza superate su PostgreSQL. Superate anche le prove
di rollback e di conversione reale dei PDF con LibreOffice. Restano 10
avvisi della suite backend.
Build frontend con `npm ci` e lockfile invariato riuscita. Resta l'avviso Vite
sulla dimensione del JavaScript. Le prove si sono svolte in copie isolate,
senza usare il DB di sviluppo o contattare Beta.

### Revisione indipendente da Windows

1. Quando disponibile su GitHub, verificare la differenza rispetto a
   `c48c6917`. La modifica Python deve riguardare solo la preparazione
   dello schema di prova. Verificare che gli altri sette test della classe
   continuino a partire dallo schema completo.
2. Usare PostgreSQL 16 temporaneo e dati fittizi. Impostare
   `DDT_TEST_POSTGRES_URL` sul solo loopback con un database dedicato
   `certi_ddt_test…`. Da `backend` eseguire
   `python -m pytest -vv -ra tests/test_quarta_taglio_ddt_recovery.py::RecoveryPostgresTest`
   e poi il file intero togliendo `::RecoveryPostgresTest`. Senza la
   variabile i casi PostgreSQL vengono saltati. Verificare i quattro
   risultati `PASSED` e i conteggi della tabella.
3. Controllare il rollback dello schema e delle due colonne, il rifiuto
   dello scrittore concorrente e la conservazione del certificato e della
   versione PDF preesistenti. Su Ubuntu i quattro casi sono passati anche
   in ordine inverso su una copia con terminazioni CRLF. Resta da verificare
   l'esecuzione nativa su Windows.

## Audit precedente su Ubuntu · prima della correzione

La suite storica è stata eseguita sul commit app `aa660944`. Il successivo
`f0eb5995` ha aggiornato solo documentazione, compresi i verbali Beta.
Allora i quattro casi erano passati solo in una prova separata senza la
tabella delle riparazioni Word. I risultati storici erano i seguenti.

| Prova | Superati | Falliti | Saltati |
| --- | ---: | ---: | ---: |
| Backend completo con PostgreSQL isolato e conversione reale PDF | 1520 | 4 | 2 |
| Frontend con Node 24, build riuscita | 75 | 0 | 0 |
| Selezione sull'immagine locale ricostruita della Beta 1.8 | 141 | 0 | 0 |

I 141 test sono una selezione separata. I due casi saltati sono varianti
SQLite di prove di concorrenza superate su PostgreSQL. Alla prima esecuzione
falliva anche un test di notifica con `DDT_QUALITY_EMAIL` vuoto. Un indirizzo
fittizio nel dominio `.invalid` ha risolto quel caso nella sola suite senza
rete. Lasciare invariate le impostazioni dello sviluppo quotidiano.

- **Migrazione già completata.** Verificati 51 tabelle, 46 sequenze, vincoli,
  vista di esportazione, quattro tabelle aggiunte, sei indici e colonna
  `requires_custom_pdf_name`. Confermati tutti i 720 file con SHA-256 e
  399 riferimenti a 384 percorsi presenti. Conteggi del solo sviluppo al
  momento della verifica, 96 Incoming, 128 documenti fornitore, 882 quote DDT
  e 36 certificati. Non ripetere il ripristino Windows. Provato anche il
  ripristino separato di database e storage sintetici.
- **Chrome su dati fittizi.** Login, caricamenti manuali, Incoming, aggancio,
  disaccoppio e riaggancio, valutazione, KPI ed Excel, standard, nome PDF
  particolare, apertura della certificazione dalla coda DDT e registro.
  Il lotto validato per il KPI è stato predisposto nel DB temporaneo.
  Test automatici Word e PDF con LibreOffice, firme grafiche, impaginazione,
  seconda pagina e allegati. OCR verificato su campioni. Resta il limite
  documentato di Impol sul riconoscimento del riquadro firme.
- **Solo su Ubuntu già configurato.** Aprire http://127.0.0.1:8517.
  Il comando personale `~/.local/bin/certi-dev` accetta `avvia`, `stato`
  e `ferma`. Verificati stato e avvio a servizi attivi, simulato lo stop.
  Nessun ciclo completo a freddo. Il comando è esterno al repository.
  Posta confinata a MailHog, nessuna email reale,
  chiamata AI a pagamento o connessione operativa a eSolver o Quarta. Il timer Quarta può segnalare
  la connessione disabilitata.

## Distribuzione

Clone separato di `certi_nt_deploy`. Per la [Beta 1.8](../deploy/beta18_deploy_20261217.md)
il tag `v0.1.0-beta.1.8-deploy` punta a `68997b8c` e `SOURCE_COMMIT` a
`d7829450`. Verificati i 524 file app e i due file aggiuntivi previsti.
Build Docker locali riuscite. Le date del TAR rigenerato possono cambiare e
la sua impronta differisce da quella storica. Anche il bundle compilato con
API locale `/api` differisce da quello registrato. Nessuna attestazione di
identità binaria con l'installato. La simulazione da `f0eb5995` differiva
dalla 1.8 solo per documentazione e `SOURCE_COMMIT`.

Nessun collegamento a Beta in questo audit. Nessun deploy o intervento
operativo. Per i futuri rilasci leggere il [registro condiviso](../deploy/registro_beta.md)
e la [guida Beta da Ubuntu](../deploy/beta_da_ubuntu.md).
