# CERTI · Consegna da Ubuntu a Windows del 19 dicembre 2026

**Sviluppo Ubuntu operativo.** La preparazione locale dei pacchetti è stata
provata. Restano quattro test PostgreSQL da sistemare. Nessuna modifica al
codice, allo schema di sviluppo o a Beta durante questo audit.

## Alla ripresa su Windows o Ubuntu

- Controllare ramo, modifiche locali e `main` effettivo su GitHub. Confrontare
  eventuali novità prima di scrivere. Con copia pulita, su indicazione di
  Silvano, aggiornare solo in avanzamento lineare con `git pull --ff-only origin main`.
  Se i rami divergono, preservare il lavoro di entrambe le postazioni.
- Prima di intervenire sul problema sotto, verificare se l'altro PC ha già
  pubblicato una correzione. La pubblicazione di questa nota autorizza solo
  la consegna. Per modificare i test attendere il «procedi» di Silvano.
- Al prossimo passaggio indicare nella consegna condivisa il PC di origine,
  il commit verificato, le prove eseguite, eventuali limiti e il prossimo passo.
  Distinguere il lavoro locale da quello pubblicato. Git non trasferisce
  database, file di sviluppo, configurazioni locali o conversazioni di Codex.

## Quattro test di recupero da verificare

Suite eseguita sul commit app `aa660944`. Il successivo `f0eb5995` ha
aggiornato solo documentazione, compresi i verbali Beta.

In [RecoveryPostgresTest](../../backend/tests/test_quarta_taglio_ddt_recovery.py)
falliscono i seguenti casi su PostgreSQL 16 isolato.

- `test_first_install_ddl_is_transactional`
- `test_old_alpha_prepare_preview_apply_preserves_existing_data`
- `test_preparation_refuses_concurrent_writer`
- `test_preparation_rolls_back_both_columns_on_failure`

La preparazione crea lo schema corrente, poi simula una vecchia installazione
rimuovendo le tabelle della coda. La chiave esterna di
`quarta_taglio_ddt_word_repairs.item_id` dipende ancora da
`quarta_taglio_ddt_work_items`. PostgreSQL blocca la rimozione prima delle
verifiche di recupero. Il problema è riproducibile anche eseguendo il gruppo
da solo. In una prova separata su uno schema fittizio creato senza la tabella
`DdtWordRepair`, tutti e quattro i casi sono passati. La suite ufficiale
rimane rossa. Non è stato osservato un guasto di recupero su Beta.

**Proposta da approvare.** Preparare lo schema storico solo per questi casi,
tenendo conto della dipendenza sia in `old_alpha_schema()` sia nella prova
di prima installazione. Evitare `DROP CASCADE` e mantenere i controlli su
rollback, dati preservati e concorrenza. Ripetere il gruppo e la suite completa.
Usare solo un PostgreSQL di collaudo sacrificabile come descritto nella
[guida Ubuntu](wsubuntu.md). Con le variabili di test predisposte, da `backend`
il comando mirato è
`python -m pytest -q -rs tests/test_quarta_taglio_ddt_recovery.py::RecoveryPostgresTest`.
Senza `DDT_TEST_POSTGRES_URL` il gruppo viene saltato.

## Risultati dell'audit Ubuntu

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
