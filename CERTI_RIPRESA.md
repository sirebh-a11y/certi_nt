# CERTI — riprendere il lavoro con Silvano

**Prima lettura per Codex.** Non serve la vecchia chat. Questa consegna non è
un permesso di intervenire. Per lo stato fanno fede Git, l'ultimo verbale e,
per l'installato, la verifica sul server autorizzata.
Leggere [AGENTS.md](AGENTS.md). Poi scegliere il percorso:

- [Consegna Ubuntu → Windows del 19/12/2026](docs/development/consegna_ubuntu_20261219.md) — correzione dei quattro test PostgreSQL, revisione Windows e audit precedente. Leggere prima di riprendere il lavoro sui due PC.
- [Primo avvio su WSubuntu](docs/development/wsubuntu.md) — sviluppo locale, separato da ALLIA.
- [Registro Beta](docs/deploy/registro_beta.md) — ultimo rilascio, verbali condivisi e decisioni da non ripetere.
- [Collegamento e deploy Beta](docs/deploy/beta_da_ubuntu.md) — accesso distinto, **produzione reale**.
- Per un problema applicativo, partire dalla sezione pertinente sotto e leggere codice e test attuali. I piani storici, specie quelli con alternative non accettate, non sono il comportamento da implementare.

## Primo messaggio da incollare in Codex su Ubuntu

> Riprendiamo CERTI su WSubuntu. Leggi AGENTS.md, CERTI_RIPRESA.md e le due guide Ubuntu collegate. Verifica cartella, Git, Docker locale, porte e coesistenza con ALLIA. Dimmi cosa è già disponibile e cosa manca per il primo avvio isolato. Distinguimi l'accesso GitHub, la VPN CERTI e la chiave SSH Beta. Non modificare codice, servizi, VPN, dati o server. Non fare pull, commit, push o deploy. Proponimi il prossimo passo e aspetta il mio via.

## Come lavorare nelle richieste successive

1. **Prima capire.** Per “controlla”, “audit”, “spiega” o “fammi piano” non modificare nulla. Ricostruire il caso concreto con ID, stato, tempi e versione giusti; distinguere fatto, causa dimostrata e ipotesi. Seguire la riga da origine, parser e DB fino a API, pagina e documenti. Cercare casi analoghi e un controesempio corretto. Non confondere una simulazione con un difetto riscontrato in Beta.
2. **Proporre e aspettare.** In italiano breve, con un esempio prima/dopo: cosa vede l'utente, perché, cosa cambierebbe, rischi, come verificarlo, cosa rimane invariato. Separare codice, schema, recupero storico e deploy. Quando utile consigliare il motore in base al rischio, senza inventare quello attivo. Attendere il «procedi» per il perimetro concordato. Una domanda non è un via.
3. **Modificare solo in sviluppo.** Preservare il lavoro di entrambi i PC. Prima di iniziare controllare ramo, stato e remoto effettivo; se divergono, confrontare senza sovrascrivere. Con copia pulita, aggiornare solo su indicazione e per avanzamento lineare (`git pull --ff-only`). Niente reset, force push, pulizie o aggiunte indiscriminate. Non prendere copie in `tmp_eval`, vecchi pacchetti o il repository deploy per sorgenti.
4. **Verificare il risultato reale.** Test mirati, casi negativi, ordine inverso, dati preesistenti, concorrenza/retry e regressioni dei flussi collegati. Verificare anche la pagina servita, non solo il sorgente. Per documenti controllare l'output finale e l'archiviazione. Usare dati fittizi e database sacrificabili. Mai riusare un precedente budget AI, inviare mail o trasferire documenti veri senza OK specifico. Per bozze di Silvano: singolare, chiaro e cortese, non inviare.
5. **Dire cosa manca.** Distinguere verificato / non provato / bloccato, test superati e saltati, locale / pubblicato su Git / installato. Se resta un rischio, dirlo subito. «Commit push» non significa deploy. Aggiornare le istruzioni quando cambiano flussi, rischi o prerequisiti; non eliminare le cautele storiche.

## Come funziona CERTI e dove guardare

Due DDT distinti: quello **del fornitore in entrata** alimenta Incoming; quello
**di spedizione al cliente** arriva da eSolver e identifica le quote da certificare.
Non applicare a uno le regole dell'altro.

### Acquisti, Incoming e Valutazione

- [Acquisizione](backend/app/modules/acquisition/) e [lettori](backend/app/modules/document_reader/): l'AI estrae informazioni; **l'abbinamento è di CERTI**. Non rileggere tutto lo storico a ogni caricamento. Proteggere documenti manuali, dati corretti, sganci e conferme anche nel rematch. Preservare campi interni, evidenze, mascheramento, riuso, limiti dei tentativi e isolamento dei file falliti. Provare DDT prima, certificato prima, insieme, più pagine, più lotti, duplicati e ambiguità.
- Un documento può servire più righe. Esempi: [Leichtmetall](docs/tasks/leichtmetall_grouped_certificate_plan_20261110.md) conserva il numero comune come `95131.33` e distingue i lotti e i pesi. Metalba: `6082F`, `6082F F` e `6082FF` sono confrontabili in quel contesto, mantenendo il testo; [LST03](backend/app/modules/acquisition/metalba_alloy.py) richiede evidenza e verifiche, non un cambio indiscriminato. Non generalizzare le eccezioni tra fornitori. Controllare anche Arconic, Bozen e Impol nei rispettivi moduli e test.
- I [limiti chimici Incoming](backend/app/modules/acquisition/data/incoming_chemistry_profiles.json) sono distinti dagli [standard di certificazione](backend/app/modules/standards/). `6111A LST 02-A` e `6110A` hanno profili distinti. Non dedurre una sostituzione automatica da una correzione manuale. Un profilo nuovo non autorizza a rielaborare lo storico.
- [Valutazione](frontend/src/pages/quality/): preservare gli inserimenti in corso e gli aggiornamenti da Incoming. [KPI](backend/app/modules/supplier_kpi/service.py): le righe in attesa idonee con date utili partecipano alle rispettive medie, non diventano accettate. Periodi per anno, mese, trimestre **cumulativo** e fornitore. Excel: misure certe numeriche, resa italiana con virgola, codici e zeri iniziali preservati, dati ambigui non reinterpretati. Filtri sui dettagli, prime 5 righe fisse. Filtrare Excel non ricalcola i riepiloghi.

### Spedizioni, Word e PDF

- [Quarta/Certificazione](backend/app/modules/quarta_taglio/), [pagine](frontend/src/pages/quartaTaglio/) e [integrazioni](backend/app/core/integrations/). [Coda DDT](docs/tasks/ddt_daily_schedule_20261125.md): lettura automatica alle **18:00 italiane**, anche senza browser. Quarta ogni **15 minuti** è un'altra attività. Esistono anche letture mirate; non reintrodurre un limite arbitrario alle [letture lente](docs/tasks/external_read_wait_20261111.md). Scadenza: 7 giorni di calendario, data DDT inclusa. Un DDT uscito dalla finestra eSolver non è per questo annullato. Non inventare un OL dal lotto se manca il collegamento.
- Ragionare per documento, riga, quota, OL e F3, non per solo numero visibile. Non confondere Incoming pronto, Word disponibile, PDF finale valido e PDF ritirato. Il registro elenca i certificati numerati, non tutti i DDT. «Requisiti cliente» comprende anche il solo nome PDF particolare, non implica sempre la seconda pagina. Controllare permessi anche nel backend, comprese [esclusione e riattivazione](docs/tasks/ddt_manual_exclusions.md).
- [Riuso Word](docs/tasks/word_reference_and_material_changes_resume_20261017.md): stesso OL e lavorazione, nuovo DDT anche mesi dopo → copia aggiornata con spedizione, seconde pagine e allegati; il PDF si genera per quota. Non rigenerare Raw a ogni DDT. Proteggere le copie manuali e i PDF chiusi. Fra lavorazioni prevale il Raw valido: se Raw = A+B e 40 = A+C, 50 parte da A+B. Distinguere Raw assente da fonte ambigua o materiale cambiato. La proposta a catena nel vecchio documento non è la regola.
- [Numeri e quantità](docs/tasks/ddt_shipment_number_quantity_20261019.md): stesso OL/F3 e IdDocumento, due quote → stesso numero, due certificati con `91 of 120` e `29 of 120`. DDT successivo → progressivo `_01`, `_02`…; [F3 di sette cifre](docs/tasks/seven_digit_certificate_numbering_20261110.md) → lavorazione `00` per nuove assegnazioni, senza rinumerare i vecchi. Verificare numero interno, nome file, nome PDF personalizzato, registro e [prelievo eSolver](backend/app/modules/esolver_export/).
- Se cambia uno standard controllare anche la coerenza Word/conformità. Per modifiche di impaginazione provare Word, conversione LibreOffice e stampa PDF: tabelline, valori reali e limiti, testi lunghi, righe DDT/Quantity, firme, seconda pagina e allegati senza pagine vuote.
- [Revisioni DDT](backend/app/modules/quarta_taglio/ddt_revisions.py): una variazione riconosciuta può ritirare il PDF dal prelievo, conservando l'originale e avvisando Qualità. Non scambiare disponibilità per invio al cliente; non promettere protezione prima della rilevazione o per copie già scaricate. Il [recupero 2866](docs/deploy/beta_ddt_revisions_2866.md) è già avvenuto, non ripeterlo.

## A fine lavoro

**A ogni deploy, da entrambi i PC:** seguire la [chiusura del registro Beta](docs/deploy/registro_beta.md#chiusura-obbligatoria-di-ogni-deploy).
Il verbale va nel repository app, con commit/push autorizzati separatamente.
Dire se è già su Git o soltanto sul PC che ha eseguito il lavoro.

Lasciare evidenze riprendibili: richiesta, decisione, commit app, eventuale tag deploy,
prove e limiti, impatto sui dati, rollback e prossima azione autorizzabile. Non
affidarsi alla memoria dell'account Windows o ai file non tracciati. Non pubblicare
segreti, documenti o estratti riservati nei verbali. Per aggiornamenti solo documentali
non serve distribuire di nuovo l'app.
