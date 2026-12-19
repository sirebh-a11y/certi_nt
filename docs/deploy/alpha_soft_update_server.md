# CERTI Beta — aggiornamento del server senza sostituire i dati

**Produzione reale.** Il nome del manuale, `certi-test.forgialluminio.it`,
`alpha-produzione` e `docker-compose.alpha.yml` sono storici. Non rinominarli.
Per ultima versione e singoli esiti aprire il [registro Beta](registro_beta.md).
Su Ubuntu leggere anche la [guida dedicata](beta_da_ubuntu.md): gli esempi
PowerShell e i percorsi Windows non si applicano a Bash.

## Sequenza per ogni deploy Beta

Questo è il punto di ingresso. Le sezioni datate conservano decisioni,
incidenti e mitigazioni: **non sono una sequenza di comandi da eseguire**.
Se installato, istruzioni e perimetro autorizzato divergono, fermarsi.

1. **Identificare partenza e obiettivo.** Distinguere audit, commit/push e
   deploy autorizzato. Rilevare `SOURCE_COMMIT`, immagini, bundle, schema,
   configurazione e stato dei servizi. Confrontare con ultimo verbale e Git,
   esaminare l'intero delta, distinguere aggiornamenti solo documentali.
   Registrare il ripiego di questa finestra: non quello del verbale precedente.
2. **Spazio e attività.** Prima di trasferire e di nuovo prima del fermo,
   [riferire spazio e margine](#spazio-server-controllo-obbligatorio-a-ogni-deploy)
   separatamente per root/Docker e dati/backup, calcolando il picco di backup,
   ripristino isolato e build. Niente pulizia senza verifica e OK sui singoli
   oggetti; se lo spazio non basta, stop. I duplicati di luglio rimossi il 18/10
   non liberano altro spazio. Verificare utenti, upload, run AI, Word/PDF,
   sincronizzazioni, transazioni e lavori `queued`/`running`. Non interrompere
   letture lente. Non dedurre l'inattività dall'orario.
3. **Pacchetto.** Dal commit `main` pubblicato ricostruire il pacchetto completo,
   [confrontare gli alberi Git](#verificare-integralmente-i-due-alberi-git),
   verificare esclusione Lab, versione backend/footer/bundle e collaudare la
   candidata effettiva. Tag nuovo e libero, mai force. Verificare TAR e SHA-256
   alle due estremità. Rispettare i [vincoli sulle basi Docker](#tag-base-mutabili-e-dipendenze--lezione-del-2410).
4. **Manutenzione autorizzata.** Solo a sistema libero, fermare backend e
   frontend CERTI, non PostgreSQL né gli altri servizi. Con un unico `TS`
   fare [backup](#backup-prima-dellaggiornamento) privati di app/configurazione,
   dump e storage completo, inclusi i lavori di integrazione. Verificare hash,
   ripristino PostgreSQL isolato, dati, documenti ed export prima di intervenire.
   Non copiare dati sul PC senza consenso. Non usare il DB di sviluppo in Beta.
5. **Installazione e dati.** Proteggere `.env`, chiave applicativa, mount,
   storage e permessi. Verificare lo spazio dopo backup e build. Nessun avvio
   sul DB reale prima dei controlli. Solo nuove migrazioni necessarie,
   collaudate e approvate. Archiviazioni e recuperi richiedono una nuova
   anteprima sui dati Beta e OK separato. Non ripetere interventi storici.
6. **[Riapertura separata](#riapertura-separata-solo-dopo-tutte-le-verifiche).**
   Confrontare con lo stato iniziale file, DB, export PDF, permessi, variabili
   effettive e mapping PostgreSQL. Confermare i tre flag DDT sotto. Solo
   immagini verificate, senza build o pull impliciti. Se un controllo fallisce,
   non riaprire automaticamente: riferire cosa è fermo e concordare il ripiego.
7. **Verifica e consegna.** Controllare HTTP pubblico, UI e bundle realmente
   servito, tag/commit, log mirati, job, export, funzionalità cambiate, spazio.
   Non produrre PDF reali, inviare mail o usare GET mutanti come prove.
   [Aggiornare verbale e registro](registro_beta.md#chiusura-obbligatoria-di-ogni-deploy)
   e riferire separatamente esito del deploy ed esito della pubblicazione su Git.

### DDT e integrazioni in Beta

- Dalla [Beta 1.3](beta13_deploy_20261125.md) la raccolta DDT eSolver è
  **giornaliera alle 18:00 Europe/Rome**, senza bisogno del browser.
  Quarta e la ripresa dei lavori locali restano ogni 15 minuti. Controllare
  ultimo tentativo, ultimo successo e prossima lettura. **Non forzare né
  attendere le 18 per chiudere il deploy.** Un ciclo futuro non risulta
  verificato. Se una fascia è stata saltata controllare lo stato del
  [recupero automatico](../tasks/ddt_daily_schedule_20261125.md), senza duplicarlo.
- In esercizio sono stati autorizzati `DDT_SNAPSHOT_ENABLED=true`,
  `DDT_WORD_REUSE_ENABLED=true` e `DDT_REVISIONS_ENABLED=true`.
  Verificare prima e dopo anche destinatario Qualità, SMTP e URL. Se i
  valori differiscono dal previsto, chiarire prima di intervenire. I default
  Compose e gli override di isolamento **non** sono il profilo operativo.
  Nei collaudi isolare anche rete, credenziali esterne, posta e scheduler.
  Gli esempi di manutenzione Alpha precedono le revisioni: per operazioni
  isolate che richiedono worker spenti, disattivare **tutti e tre** i flag
  nel solo processo di prova. Non alterare il profilo dei servizi operativi.
- Il [recupero 2866](beta11_deploy_20261122.md) è concluso. Il
  [piano Impol 87](impol_run87_preflight.md) non è stato eseguito nella 1.8
  e non fa parte dei deploy ordinari. Nessun ricalcolo storico implicito.

## Archivio tecnico delle modifiche Alpha e Beta

Le espressioni «prossimo deploy», «in locale» e «attendere il primo ciclo»
nelle note datate si riferiscono alla singola fase storica. Restano valide
le cautele sui dati, le prove di ripristino e le richieste di autorizzazione.

### Stato operativo 11/11 sera — Beta 1 installata

**Beta `0.1.0.beta.1` pubblicata sul server e riaperta alle 20:37 italiane.**
[Verbale del deploy](beta1_deploy_20261111.md): sorgente `db083aae`, pacchetto
`v0.1.0-beta.1-deploy`, commit deploy `e073fe2`. Backup e ripristino isolato,
migrazione additiva e controlli immediati superati; primo timer naturale
**20:52–20:53 italiano verificato**, eSolver DDT e Quarta entrambi riusciti.
Le sezioni di preparazione 11/11 sotto descrivono il lavoro ora installato,
non attività ancora da autorizzare o recuperi da ripetere. Restano invariati
dominio, percorsi, `.env`, PostgreSQL e altro stack. Nessuna pulizia o taglio DDT.
Ricaricare le schede con Ctrl+F5 per usare il nuovo client con attesa asincrona.

### Audit cumulativo 11/11 — correzione locale e attese esterne

[Preflight Beta 1](beta1_preflight_20261111.md): perimetro da altezza righe
certificato in poi, spazio/schema reali Alpha e controlli Word/PDF.
La SELECT correlata del filtro andava in timeout; **corretta in locale** con
un solo riferimento alla vista e contesto completo per OL. Riscontro reale:
26,749 s e stessi 569 OL / 815 righe del riferimento indipendente. La semplice
lettura completa della vista impiega già 24,391 s: non attribuire tutta l'attesa
a CERTI né usare i 30 s come nuovo requisito di velocità. La cronologia prova
che il limite era già nelle integrazioni Alpha. **Decisione successiva utente:
nessuna scadenza della lettura esterna; proposta 120 s rifiutata.** Il relativo
piano in background è distinto dalla correzione query ed è stato autorizzato
e implementato **solo in locale**: non è la sola modifica `timeout=0`.
Le richieste HTTP brevi evitano il limite proxy e il timer non esegue più
SQL bloccante nel ciclo principale. Nessuna configurazione/server Alpha
modificata, nessun deploy, fermo, migrazione o pulizia eseguiti da questa attività.

### Attesa eSolver/Quarta 11/11 — preparazione del prossimo deploy

[Perimetro e collaudo locale](../tasks/external_read_wait_20261111.md).
Letture senza scadenza per il solo trascorrere del tempo; apertura della
connessione, AI, PDF e lock restano distinti. Errori reali non sono nascosti.

- Pacchetto coerente: `core/integrations/{background,background_router,read_policy}.py`,
  modelli/schemi/service integrazioni, sei punti di connessione SQL, router interessati,
  scheduler/main, trasporto `api.js`, gestione sessione e pagina Certificazione.
  Nessuna nuova dipendenza o modifica del proxy/Nginx IT.
- **Schema cumulativo: due tabelle additive** `integration_background_jobs`
  e `integration_background_receipts`, oltre alla colonna Nome PDF particolare
  già descritta sotto. Le tabelle sono registrate in `Base.metadata` e create
  dal bootstrap normale: sul clone verificare prima l'addizione ripetibile e
  l'invarianza dei dati preesistenti. Niente DROP/bonifica su Alpha, niente
  copia del DB locale e nessun recupero Word/DDT/AI da rilanciare.
- La policy passa `timeout=0` ai profili `esolver`/`quarta` anche se in DB è
  ancora memorizzato 30. I vecchi valori non vengono aggiornati in massa;
  API/editor restituiscono e conservano zero. Non confondere il timeout
  connessione (10 s al precedente audit) con quello della lettura.
- Prima del fermo, oltre agli altri controlli attività, leggere gli stati
  queued/running di queste tabelle **se esistono già**. Un lavoro lento non
  è un orfano per età: non terminarlo per fare il deploy. Interruzione reale
  rilevata dalla perdita del lock di processo, senza replay automatico di
  possibili scritture. Richieste accodate di un codice diverso vengono rifiutate,
  non eseguite silenziosamente col nuovo pacchetto. Non forzare gli stati via SQL.
- Backup anche di `storage/integration_jobs`, normalmente accanto a
  `storage/documents` nel mount `/app/storage`. Payload DB cifrati con la
  **stessa APP_SECRET_KEY**, upload e risultati privati non esposti dal server
  statico. Verificare il percorso effettivo se DOCUMENT_STORAGE_ROOT è diverso,
  persistenza, permessi e spazio. Non cancellare lavori/file pendenti; nessuna
  pulizia automatica dei risultati terminali è stata introdotta. La loro
  crescita va misurata e l'eventuale pulizia concordata, senza cancellare Word/PDF.
- Sul clone controllare `statement_timeout`, `idle_in_transaction_session_timeout`
  e `idle_session_timeout` PostgreSQL: una policy infrastrutturale incompatibile
  richiede valutazione esplicita, non una modifica globale nascosta. Il collaudo
  locale non certifica le impostazioni serali del server.
- Dopo l'aggiornamento ricaricare le schede browser: il nuovo client usa
  `Prefer: respond-async`, riceve 202 e consulta richieste brevi fino all'esito.
  Il client vecchio resta compatibile ma conserva l'HTTP sincrono e il limite
  del proxy. Verificare sessione rinnovata, doppi clic, cambio pagina e download
  Word realmente binario; i link pubblici PDF/export eSolver restano invariati.
  Sul percorso pubblico verificare davvero ticket 202 e poll autenticato:
  non presumere che un proxy inoltri il nuovo header senza controllare.
- Rollback: attendere l'assenza di lavori attivi, tornare al pacchetto completo
  backend/frontend, conservare tabelle/file tecnici e valori originali senza
  ripristinare indiscriminatamente il DB. Dopo riapertura con utenti attivi
  valgono tutte le cautele preesistenti su numeri, documenti e nuove scritture.
  Le nuove richieste ricevute non vanno eliminate né rigiocate alla cieca.

### Versione 11/11 — Beta 1, modifica locale

Numerazione approvata: **`0.1.0.beta.1`**, poi `.beta.2`, `.beta.3`, ecc.
Backend, footer e bundle devono riportare la stessa versione; i controlli sotto
riconoscono sia Alpha sia Beta, senza accettare due versioni vuote come allineate.
La versione base del pacchetto npm resta `0.1.0`: non è l'etichetta applicativa.

Beta significa uso reale in produzione, come concordato, ma questa modifica
locale non esegue il passaggio operativo, non fissa una data di taglio DDT e
non autorizza deploy, pulizie o recuperi. Non rinominare ora dominio, directory,
container, volumi o `.env` Alpha: sono riferimenti infrastrutturali da preservare.
Le date/versioni Alpha nei verbali storici sotto restano intenzionalmente tali.
Il prossimo pacchetto deve provenire dal nuovo commit pubblicato che include
anche questa numerazione, non dal precedente commit Leichtmetall da solo.

### Leichtmetall 11/11 — certificato comune a più lotti, sviluppo locale

Nuova logica ancora da pubblicare **solo su autorizzazione esplicita**.
[Piano, perimetro e collaudo](../tasks/leichtmetall_grouped_certificate_plan_20261110.md).
Un certificato `95131.33` può coprire due righe DDT, con peso individuale;
CDQ e colata visibili restano completi, come Quarta, ma il lotto originale
DDT e il totale certificato rimangono distinti nei dati di lettura.

- Pacchetto backend coerente: `leichtmetall_groups.py`, parser locale,
  `acquisition/service.py`, `rematch_bridge.py`, `certificate_ai_reuse.py`
  e consumatori `quarta_taglio/service.py`. Nessun cambio prompt/modello AI.
- **Nessuna migrazione SQL, nuova colonna/tabella, backfill o bonifica** per
  questa funzione. Usa evidenze JSON nelle tabelle esistenti. Le altre
  integrazioni DB del pacchetto cumulativo (es. Nome PDF particolare) restano
  obbligatorie secondo le rispettive sezioni: non confondere i due perimetri.
- Le nuove evidenze includono campi DDT canonici/provenienza e, per future
  eliminazioni volontarie di righe Leichtmetall con PDF ancora condiviso,
  `leichtmetall_deleted_ddt_groups_v1`: non cancellarle o confonderle con cache
  rigenerabile, altrimenti il recupero potrebbe ricreare righe rimosse dall'utente.
- Non dividere automaticamente i cinque casi storici del precedente audit:
  alcuni sono manuali, validati o con Word/PDF. Nessuno script di recupero
  storico va dedotto da questa nota. Anteprima e approvazione separata per
  eventuali correzioni dati; nessuna copia del DB locale.
- Prima di pubblicare, sul clone isolato verificare ordine DDT/certificato,
  contemporaneità, tre lotti non consecutivi, parità tra certificati, peso
  totale/non netto, membro mancante/eliminato, manuali/sganci, refresh e retry.
  Quarta deve valutare tutti i membri pertinenti e non selezionare solo quello
  il cui peso somiglia al consumo OL. Un membro respinto non diventa verde.
  Provare anche analisi modificate manualmente e diverse fra i membri: il
  riferimento comune non autorizza una media inventata; la richiesta Quarta
  per un lotto individuale esplicito resta distinta.
- Cache esistenti non invalidate globalmente: recupero puro del nome completo
  dal JSON originale valido. Nessuna rilettura AI massiva o riapertura dei manuali.
  PDF chiusi, numeri, nomi file e documenti approvati non si rigenerano.
- Backup/spazio/utenti attivi restano prerequisiti, come tutte le mitigazioni
  del runbook. Confrontare prima/dopo conteggi e impronte delle righe storiche
  protette e dei file chiusi; nessuna prova in produzione che scriva dati fittizi.
- Rollback: la vecchia versione non conosce la copertura del gruppo. Dopo
  nuove elaborazioni non basta ignorare l'evidenza o tornare al vecchio matcher.
  Tenere la manutenzione, inventariare le sole nuove righe/evidenze e preferire
  correzione in avanti; ripristino del backup solo se non perde attività successive
  e dopo autorizzazione. Mai cancellare membri o azzerare le cache per aggirare
  la situazione. Nessun ripristino indiscriminato di DB/storage.

### Requisiti 10/11 — nome PDF particolare, solo sviluppo locale

Nuova spunta **Nome PDF particolare** nella scheda Requisiti cliente; tag
compatto sotto Cliente in Certificazione e DDT da certificare. Solo nome ->
tag sul nome; altri requisiti -> tag esistente; entrambi -> entrambi i tag.
**Un solo filtro requisiti, invariato**: Tutte/Con/Senza include anche il solo
nome PDF. Nessun filtro nuovo e nessuna modifica a contatori/stati/sidebar.
[Perimetro e verifiche](../tasks/customer_pdf_name_requirement_20261110.md).

- Pubblicare backend/frontend coerenti: modello/schema/servizio Requisiti e
  bootstrap, helper/componenti frontend e finestra PDF condivisa. Il backend
  deve completare l'aggiunta della colonna prima di servire il nuovo frontend.
- In manutenzione e dopo backup verificato, il normale bootstrap aggiunge
  **solo il nuovo campo** `customer_requirements.requires_custom_pdf_name`,
  `BOOLEAN NOT NULL DEFAULT FALSE`, se assente. Migrazione ripetibile; nessuna
  nuova bonifica, attivazione automatica per clienti, importazione dal locale
  o modifica ai nomi/certificati/Word/PDF storici. Le altre manutenzioni già
  esistenti del bootstrap restano quelle descritte nel runbook.
- Prima/dopo confrontare numero schede, codici F3, note e vecchie spunte. Tutti
  i nuovi flag partono false; se il campo era già presente, conservarne i valori.
  Non ricreare/ripopolare la tabella e non rieseguire seed per classificare clienti.
- Verificare che Qualità/IT admin possano salvare la spunta e gli altri ruoli
  restino in sola lettura. Un vecchio frontend che omette il campo non lo azzera.
- Provare i tre casi visivi, note sole, scheda storica vuota, più F3, codice
  esatto/famiglia, inattive/ambigue; il clic sul tag non deve aprire la riga OL.
  Il filtro requisiti rimane unico, prima di conteggio e paginazione come ora.
- Aprire Genera PDF sia dai DDT sia dal Registro: la finestra legge i requisiti
  correnti del F3 effettivo del certificato, mostra il promemoria sopra il nome
  e conserva un nome già personalizzato. Non impone di cambiarlo o una conferma
  aggiuntiva. In caso di errore lettura avviso/Riprova, non falsa assenza;
  attesa iniziale limitata (10 s), poi nessun blocco permanente del lavoro.
- Download, versione/archivio e `NomeFilePdf` eSolver continuano a usare il nome
  scelto con il flusso esistente. Nessuna rinomina fisica UUID, modifica del
  numero interno Word/PDF, nome Word, ereditarietà o generazione di seconde pagine.
- Rollback applicativo: non eliminare la colonna né ripristinare il DB per
  questa sola modifica; vecchio codice può ignorare il campo. Conservare i flag
  già scelti. Rimangono tutte le cautele generali di questo documento.

Nessun deploy Alpha autorizzato da questa nota. Serve la normale verifica del
server e autorizzazione esplicita; nessun dato del collaudo va copiato su Alpha.

### Numerazione 10/11 — F3 a sette cifre, solo sviluppo locale

Solo nuove numerazioni: F3 di sette cifre -> segmento lavorazione `00`.
Vecchi numeri/Word/PDF **invariati**, compresi gli aperti. Nuovi DDT da vecchi
Word applicano `00` senza azzerare il progressivo; nuove quote di un DDT già
numerato conservano il numero del gruppo. Altre lavorazioni/altre lunghezze
mantengono il proprio suffisso. [Audit e collaudo](../tasks/seven_digit_certificate_numbering_20261110.md).
Nessun deploy Alpha autorizzato da questa nota.

- Pubblicare il pacchetto coerente completo, non il solo `service.py`: nuovo
  `certificate_numbering.py`, `ddt_shipments.py`, `ddt_word_reuse.py`,
  `word_reference.py`, `register_presentation.py` e `ddt_queue.py`.
- **Nessuna migrazione o bonifica DB**, backfill, rinomina/rinumerazione dello
  storico, rigenerazione massiva o copia del DB locale. Non lanciare vecchi
  script di recupero per questa modifica. Non disattivare il riuso Word.
- Sul clone verificare 7 cifre con zero iniziale, altri F3, sorgente vecchia
  `..._23/26` e copia nuova `..._00_01/26`, quote aggiuntive dello stesso DDT,
  progressivi già assegnati (anche padding vecchio), generazioni simultanee,
  Word manuali/varianti e conflitti reali. Nessuna fusione per solo nome/numero.
- Verificare controllo CERT_NUMBER dentro Word/PDF, nomi standard di download,
  nome PDF personalizzato, record/versione PDF ed export SQL/JSON eSolver.
  Seconda pagina/allegati, firme e formato restano intatti. Percorsi interni
  UUID, ID e URL rimangono distinti dai nomi pubblici; non rinominarli in massa.
- Confrontare hash di vecchi Word/PDF e numeri aperti/chiusi prima/dopo sul clone.
  Controllare che il Registro non riproponga la base anticipata come duplicato
  e che le altre lavorazioni conservino il proprio numero. Verifica dati
  Alpha correnti prima del deploy; il riscontro 28/10 è solo storico.
- Rollback: nessun ripristino indiscriminato di DB/storage e nessuna cancellazione
  di numeri nuovi. Un vecchio pacchetto non conosce l'equivalenza della serie
  storica/nuova: collaudare su clone i DDT nuovi prima di un downgrade operativo,
  preferendo correzione in avanti. Restano tutte le cautele generali su spazio,
  backup/restore, manutenzione, utenti attivi, esclusione Lab e pulizie approvate.

### DDT 10/11 — riordino etichette e filtri, solo sviluppo locale

Tre contatori Aperti/Completati/Esclusi; Stato con Tutti/PDF da generare/
Incoming da completare/Anomalie. Le viste archivio, esclusi e completati
rimangono raggiungibili, senza ripeterle nel filtro Stato.
[Audit, regole e collaudo](../tasks/ddt_queue_labels_filters_20261110.md).
Questa nota non autorizza commit/push o deploy; Alpha non toccata.

- Pubblicare insieme backend/frontend, inclusi `ddt_queue.py`, `ddt_router.py`,
  `ddt_schemas.py` e il nuovo helper frontend `ddtQueuePresentation.js`.
  Alias API additivi `state=pdf_ready/anomalies`; vecchi filtri di stato ancora
  validi. Stati interni e conteggi/sidebar non vengono rinumerati o migrati.
- **Nessuna migrazione o bonifica DB**, recupero Word/DDT, pulizia, rilettura AI
  o rigenerazione documenti. Nessuna modifica al riuso Word/ereditarietà,
  motore di matching, standard/conformità o permessi di generazione PDF.
- Sul clone provare PDF effettivamente generabile, Word non conforme o con
  quantità/data/numero mancanti, Incoming incompleto anche con Word presente,
  OL/data DDT assenti, Word di riferimento riutilizzabile, PDF chiuso e viste
  Completati/Esclusi/Archivio con ripristino autorizzato. Nessuna quota deve
  sparire da Tutti; i filtri operano prima di ordinamento/paginazione.
- Verificare i messaggi vuoti/errore/riprova e i contatori. Un vecchio backend
  non deve causare filtro client su 25 righe o fallback silenzioso a Tutti.
  Archivio pre-avvio rimane distinto dai DDT operativi fuori finestra eSolver.
- Rollback del solo pacchetto coerente: nessun intervento DB/storage. Restano
  tutte le cautele generali su spazio, backup/restore, manutenzione, utenti
  attivi, esclusione Lab e autorizzazione preventiva a qualsiasi pulizia.

### Certificazione 10/11 — filtro Requisiti cliente, solo sviluppo locale

Menu Tutte/Con requisiti cliente/Senza requisiti cliente nella lista OL,
con lo stesso significato del tag esistente, non della seconda pagina caricata.
[Audit, perimetro e prove](../tasks/certification_requirements_filter_20261110.md).
Non autorizza commit/push o deploy; Alpha non toccata da questo intervento.

- Distribuire backend e frontend coerenti, incluso il nuovo modulo
  `quarta_taglio/customer_requirement_filter.py`. Parametro API additivo
  `requirements_filter`, default `all`, e presenza nullable nella risposta.
- **Nessuna migrazione o bonifica DB**, rilettura AI, recupero Word/DDT,
  rigenerazione PDF o copia del database locale. Non rieseguire vecchi script
  di recupero per questo filtro. Non cambia permessi, ereditarietà o raccolta.
- Con filtro attivo: SELECT parametrizzata sulla vista CertiOL già configurata,
  in blocco per famiglie attive, preservando l'intero contesto di ciascun OL.
  Non sono interrogazioni per ogni OL. Nel preflight autorizzato controllare
  compatibilità e tempi reali della SELECT con i dati correnti; i test locali
  del provider sono simulati. Non usare GET operative come sola lettura:
  la pagina mantiene i suoi aggiornamenti Quarta/DDT preesistenti.
- Preflight reale 11/11: corretta localmente la rilettura correlata (prima
  timeout a 30,042 s). Nuova query uguale al riferimento indipendente sui
  dati reali, con duplicati/contesto conservati. Non confondere il costo di
  una lettura completa eSolver da circa 24 s con quella di un solo OL.
  Successivamente autorizzata e implementata in locale la policy senza
  scadenza e il lavoro in background descritti in apertura: i vecchi valori
  memorizzati non reintroducono il tetto di 30 s nei nuovi consumatori.
  Dettaglio e prove nel preflight Beta 1 sopra.
- Sul clone verificare requisiti oltre la prima pagina, totali/carica altri,
  più F3, schede inattive/ambigue, combinazione Word/testo/ordinamento,
  errore eSolver/API requisiti e Riprova. Il filtro non può trattare un errore
  del collegamento configurato come assenza di requisiti. Tutte resta disponibile.
- Conteggio, filtro e tag condividono l'istantanea della risposta. Un DDT
  acquisito dal normale refresh di pagina dopo la classificazione entra alla
  richiesta successiva; non tagliare soltanto le righe già paginate.
- Rollback del pacchetto coerente, senza interventi DB/storage; vecchie sessioni
  ricadono su Tutte. Restano obbligatorie tutte le cautele sotto su spazio,
  autorizzazione, utenti attivi, backup/restore e pulizia da concordare.

### Word 10/11 — altezza DDT/Quantity, solo sviluppo locale

Intervento locale e commit/push autorizzati; deploy da autorizzare a parte.
[Perimetro, misure, prove e ricadute](../tasks/certificate_header_row_height_20261110.md).

- Distribuire insieme i cinque moduli `quarta_taglio/certificate_docx.py`,
  `service.py`, `ddt_word_reuse.py`, `word_reference.py` e
  `word_lifecycle_recovery.py`; non fare overlay del solo generatore.
- Il motore di ripristino rimane attivo: Order/Drawing, DDT e Quantity usano
  la stessa altezza standard maggiore. Font/colori/larghezze, dati spedizione,
  numerazione e nomi file non cambiano. Il modello seconda pagina non riceve
  campi duplicati: l'intestazione e aggiunta dal generatore alla composizione.
- **Nessuna migrazione o bonifica DB**, nessuna riscrittura massiva dei Word
  e nessuna rigenerazione PDF chiusi. Non lanciare vecchi script di recupero
  per questo intervento. Non copiare file di collaudo o DB locale su Alpha.
- Sul clone provare anche una fonte chiusa con vecchie misure e due DDT
  successivi: differenze fra i soli profili altezza app non devono causare
  falsi conflitti; gli hash d'integrita reali restano rigorosi. I Word aperti
  validi vengono adeguati con copia tracciata una sola volta al normale
  download/preparazione PDF, anche senza variazioni nei dati DDT.
- Verificare Word/PDF multipagina, modello seconda pagina, allegati e firme.
  Dopo il primo audit l'utente ha autorizzato anche la correzione della pagina
  vuota fra allegati: salto sul marcatore del prossimo allegato e margine
  verticale sufficiente per l'immagine. I Word aperti validi vengono adeguati
  con la normale copia tracciata, preservando contenuti e pixel; i PDF chiusi
  non si riscrivono. Non e una cancellazione di pagine bianche dai PDF: pagine
  originali, testo manuale, immagini e firme devono essere conservati. Sul
  clone includere due allegati, PDF molto alto/ruotato e riuso di una fonte
  storica chiusa con i vecchi separatori. Nessuna bonifica massiva dello storico.
- Rollback del solo codice: preservare file, copie tracciate e metadati; il
  motore precedente torna alle vecchie misure nelle operazioni successive.
  Tutte le cautele sotto su spazio, backup/restore, attivita utenti e pulizia
  preventiva da concordare restano obbligatorie e non sono sostituite qui.

### Aluminium Bozen — preparazione storica dei gruppi DDT

Per l'esito dei rilasci successivi consultare [Beta 1.1](beta11_deploy_20261122.md)
e [Beta 1.5](beta15_deploy_20261214.md). La nota sotto precede queste installazioni.

Distribuire insieme il backend, incluso `app/modules/acquisition/bozen_packing.py`,
e la [scheda aggiornata del fornitore](../modules/ddt_supplier_template_aluminium_bozen.md).
Solo nuovi caricamenti automatici: **nessun DDL, bonifica, cancellazione, riavvio di job
storici o nuova lettura IA di documenti già validati**. Controllo post-deploy in
sola lettura: 1612 mantiene quattro righe validate; per il CDQ 159233 restano
distinti 1322 (8.533 kg) e 1383 (2.438 kg). Non ricostruire o toccare questi esempi.
Preflight sul clone: ordine cliente con/senza data su DDT e certificato in
entrambi gli ordini di arrivo → una sola riga se il materiale coincide ed è
univoco. Provare anche due date diverse e due certificati possibili → nessun
aggancio forzato. Non ricaricare documenti reali sul server per questo test.
Prima di rollback terminare eventuali import Bozen in corso: il vecchio codice
non riconosce la nuova firma di completamento; conservare letture e allegati.

### Altri fornitori 02/11 — protezioni DDT, installate con Alpha 10.9

Estensione autorizzata dopo l'audit Metalba, installata e riaperta il 02/11 con
il pacchetto 10.9. Postcheck e primo timer naturale verificati positivamente.
[Verbale operativo corrente](alpha10_9_preflight_20261102.md).
[Audit, perimetro e prove](../tasks/ddt_supplier_safety_20261102.md). Questa nota
non autorizza il deploy o correzioni di dati storici.

- Al futuro deploy distribuire insieme `acquisition/service.py`, i nuovi moduli
  `acquisition/ddt_packing.py` e `acquisition/metalba_packing.py`,
  `acquisition/leichtmetall_type_workflow.py` e `document_reader/service.py`.
  Non fare overlay del solo service; usare comunque il pacchetto da commit
  approvato e i controlli integrali previsti qui sotto.
- Nessuna migrazione schema: letture verificate e avanzamento dei nuovi DDT
  automatici usano `DocumentEvidence` già esistente. Nessun backfill, reset cache,
  ricreazione righe o rilettura AI dello storico; manuali e validati protetti.
- Protezioni comuni su pagine, invio unico di ogni immagine mascherata, lock e
  ripresa salvataggi per i nove fornitori supportati. Nuovo contratto AI dei soli
  DDT Leichtmetall/Neuman/Grupa Kety; prompt certificati, match/rematch e soglie,
  LST03, chimica/meccanica, Word/PDF ed eSolver non modificati da questa estensione.
  Bozen/Impol/AWW/Arconic/Zalco mantengono i raggruppamenti specifici precedenti.
- Verificare prima sul clone isolato anche Leichtmetall (preflight tipo e riuso
  della lettura), recupero dopo interruzione, manuali e lavoratori simultanei.
  Nessun caricamento operativo di prova su Alpha senza consenso separato.
- Rollback: preservare dati ed evidenze; non lasciare DDT incompleti in esecuzione
  prima di tornare a codice che non conosce la nuova ripresa. Le protezioni
  precedenti su manutenzione, spazio, backup, utenti attivi e pulizia restano.

### Metalba 02/11 — DDT multipagina/multicolata, installata con Alpha 10.9

Intervento autorizzato, pubblicato con il pacchetto 10.9 il 02/11. Audit, regole
e prove nel [verbale Metalba](../tasks/metalba_multicolata_ddt_20261102.md).
Prima di un futuro deploy verificare l'esito finale del verbale e il commit
effettivamente approvato. Questa nota non autorizza deploy o bonifiche.

- Distribuire insieme `backend/app/modules/acquisition/service.py` e il nuovo
  `metalba_packing.py`: non aggiornare soltanto il service, che importa il modulo.
- Nessuna nuova colonna/migrazione o preparazione DB; non rieseguire i vecchi
  script di recupero DDT/Word/cache. Non copiare DB, fixture o report locali.
- Non rimuovere protezioni manuali, non invalidare letture salvate e non
  rimandare documenti storici all'AI. DDT401 e righe290/295/296 sono già corretti
  e validati dall'utente: nessun recupero automatico di questo caso su Alpha.
- Cambiano lettura/ricostruzione packing e discriminazione colata Metalba,
  non prompt certificati, LST03, regole chimica/meccanica, Word/PDF o eSolver.
  Conservare i flag correnti e tutte le risk mitigation di questo runbook.
- Provare il pacchetto sul clone isolato prima del server; nessun caricamento
  operativo di prova su Alpha senza consenso. Dopo l'avvio verificare import,
  normali run e assenza di nuove riletture degli storici. Ambiguità vere o
  quadrature impossibili fermano solo il DDT, senza forzare match o somme.
- Rollback del solo codice: non cancellare righe nuove, evidenze o manuali;
  ritornano i limiti della versione precedente, non si annullano i dati salvati.

### Arconic/Metalba 30/10 sera — installata con il pacchetto 10.8

**Aggiornamento operativo:** installata come pacchetto 10.8 il 30/10 sera;
riapertura, controlli di integrita e primo timer naturale verificati.
[Verbale corrente 10.8](alpha10_8_preflight_20261030.md). I passi e i vincoli
seguenti restano la traccia della preparazione, non operazioni da ripetere.

Correzioni autorizzate dopo il collaudo reale di Alpha 10.7; dettaglio e prove
nel [verbale AI](../tasks/ai_certificate_reuse_20261029.md#correzioni-locali-arconicmetalba-3010-sera).
Questa nota non autorizza commit/push, deploy o bonifiche dati Alpha.

- Arconic: il rematch esistente completa nello stesso run i soli DDT appena
  letti e ancora non abbinati. Invariati punteggi/soglie iniziali, discriminanti
  di riga, ambiguita, sganci manuali, lock e protezioni delle righe gia abbinate.
- Metalba: conservare `6082F`, `6082F F`, `6082FF` e confrontarli come equivalenti
  solo per questo fornitore. LST03 conserva tutti gli altri requisiti e le
  protezioni manuali. Prompt AI invariati per entrambi i fornitori.
- **Nessuna nuova migrazione/schema, invalidazione cache o rilettura storici.**
  Non rieseguire `prepare_certificate_ai_reuse` su Alpha 10.7 per questo fix.
  Se una lettura salvata contiene la lega nel JSON originale ma il vecchio
  normalizzatore l'aveva persa, recuperarla in memoria durante il normale riuso:
  nessuna chiamata AI, nessuna riscrittura massiva dei valori Incoming.
- Non correggere automaticamente Incoming167 o altri record gia confermati;
  non azzerare match, cache, consumo AI, Word/PDF o documenti. Un eventuale
  recupero di vecchi match non associati richiede inventario e autorizzazione
  separati, non e un'azione implicita di questo deploy.

Al futuro deploy: seguire tutto il runbook (spazio, utenti/run attivi, backup,
restore e pacchetto da commit); distribuire insieme i quattro moduli acquisizione
modificati. Verificare sul clone del DB Alpha i tre ordini di arrivo e le righe
multiple, non caricare documenti operativi di prova sul server senza consenso.
Dopo l'avvio controllare normale elaborazione, nessun run in errore, nessun
aumento AI dovuto al solo riuso e protezione manuali. Snapshot DDT e riuso Word
non cambiano: preservare i flag correnti. Nessun test pagato implicito.
Rollback del solo codice: conservare dati/cache/schema, senza cancellazioni;
il codice precedente ripresenta i due limiti documentati, non annulla i match
gia proposti dal nuovo codice.

### Pulizia PC dopo il deploy 30/10 — autorizzata e completata dopo i controlli

Per Alpha 10.7 l'utente ha chiesto esplicitamente di pulire il PC **dopo**
il completamento e la verifica del deploy. La copia esterna serve durante la
manutenzione e per il restore isolato; non eliminarla mentre il deploy e in corso.

A esito positivo: ricontrollare sul server SHA-256 e integrita di app/SQL/storage
in `/srv/certi_nt/backup/alpha_deploy_20261030_194000`, preservando manifest,
prove di restore e verbale. Solo allora eliminare sul PC i tre archivi di questa
operazione e la loro estrazione `restore_check`, dentro il percorso esatto
`backups/alpha_deploy_20261030_194000`. Arrestare esclusivamente il PostgreSQL
QA `certi-alpha-qa-pg-20261030-194000`, creato senza volumi persistenti e senza
rete; NON toccare i quattro container locali dell'app.

Prima delle rimozioni risolvere i percorsi assoluti, escludere symlink/reparse
point e confrontarli col perimetro autorizzato. Nessuna pulizia generale di
workspace, Docker, altri backup o dati locali. Conservare i piccoli manifest,
hash e risultati del collaudo; riferire cosa e stato rimosso e quanto recuperato.
I backup completi restano sul server: dopo la pulizia questa copia PC non e piu
un backup esterno disponibile. Non estendere questa autorizzazione ai deploy
futuri: proporre e concordare ogni volta la conservazione/pulizia, senza
eliminare risk mitigation o la documentazione delle precedenti operazioni.

Esito 30/10 ore 20:08: rimosse le sole tre copie/estrazione PC e il container QA
previsti, **4.367.180.422 byte** di file temporanei. Hash e tutti i contenuti
server ricontrollati prima delle rimozioni. App locale intatta; sul PC conservati
soltanto piccoli manifest/prove, sul server conservati integralmente i backup.

### Esito 30/10 — Alpha 10.7 installata, riaperta e timer verificato

Sorgente `fc1d1f74effc7b38a61f15b1bdbf275a91eb0367`, pacchetto immutabile
`v0.1.0-alpha.10.7-deploy` (deploy `8c0f33e`). Restore isolato riuscito e
preparazione provata due volte sul clone prima dell'Alpha: due tabelle additive,
219 letture riutilizzabili e sette protezioni manuali per documenti
9/60/206/277/43/205/401. I conteggi della preparazione 29/10 sotto sono storici.

Su Alpha applicazione riuscita nella manutenzione autorizzata: ID evidenze
6853..6859, tutti i record originari e i 4.454 file invariati; nessuna AI,
rigenerazione Word/PDF, modifica numero, match, standard o recupero storico.
Riaperta circa 19:51, versione applicativa sempre `0.1.0.alpha.10`; sito/API 200,
219 cache effettivamente persistite, dati/export/file intatti. Snapshot DDT e
riuso Word preservati attivi; frontend/dipendenze, PostgreSQL e altro stack intatti.
Primo timer naturale alle 20:06 verificato: DDT 2694 success (664 righe),
Quarta 10249 ok. Controlli finali di sito/API, cache, file/export e dati Incoming
positivi; nessun consumo AI. Solo i normali delta nelle cinque tabelle dei job.
Root libera circa 7,40 GB, disco dati/backup circa 82,51 GB (non sommare i mount).
Pulizia PC autorizzata completata e documentata sopra, con backup server conservati.

Verbale e perimetro: [Alpha 10.7 del 30/10](alpha10_7_preflight_20261030.md).
Backup server privati: `/srv/certi_nt/backup/alpha_deploy_20261030_194000`.
NON rieseguire automaticamente questa preparazione o le vecchie migrazioni
DDT/Word/standard nei deploy seguenti; nuova preview se dati o perimetro cambiano.

**Collaudo reale successivo 30/10, separato dal deploy:** prova AI autorizzata
sotto 1 EUR eseguita solo su QA locale con Alpha in sola lettura. Riuso e
protezione manuali positivi; trovate due criticita di logiche gia presenti:
Arconic stesso-batch non applica due match pur riconoscibili alla rivalutazione,
Metalba con core lega parziale non applica LST03/6082H. Nessuna correzione o
bonifica Alpha autorizzata/eseguita. Il successo operativo del deploy non e
un collaudo globale verde di questi casi. Dettaglio/costi/integrita nel
[piano e verbale AI](../tasks/ai_certificate_reuse_20261029.md#collaudo-reale-non-invasivo-3010-dopo-alpha-107--esito-parziale).
Per futuri interventi partire da quei casi, senza togliere genericamente
protezioni manuali/righe pronte ne riattivare riletture massive degli storici.

### Preparazione 29/10 — riuso letture AI certificati (fotografia storica prima del deploy)

Piano, motivazioni, multiriga, rischi e collaudi:
[riuso letture AI](../tasks/ai_certificate_reuse_20261029.md).
La protezione dei manuali e implementata e collaudata in locale: niente AI
automatica per certificati/DDT manuali, con valori e campi interni conservati e
match/rematch rivalutabili secondo le regole esistenti. Il solo riuso dei JSON
non basta: distribuire anche guard, provenienza manuale e instradamento del batch.
Nessuna distribuzione o preparazione DB Alpha eseguita; serve OK separato.
Prima chiusura locale: 794 test superati, 127 altri opt-in saltati; sette PostgreSQL
dedicati eseguiti. La seconda revisione ha trovato tre difetti del rematch, poi
corretti in locale: il dettaglio e i nuovi collaudi sono nel piano collegato.
Chiusura successiva: **811 test superati, 127 altri opt-in saltati**, inclusi tutti
i nove PostgreSQL dedicati e le prove di merge concorrente. Nessun nuovo costo AI.
Replay 31.164 coppie JSON/cache: stessi punteggi, valori originari intatti.
Prove manuali e sgancio senza AI aggiuntiva. Dettaglio e limiti nel piano collegato.
Ricontrollo Alpha read-only del 29/10 ore 20:30: 219 letture riutilizzabili,
quattro certificati manuali e un Bozen senza riga Incoming (non candidato nello
storico automatico). Rilevati due DDT da proteggere (#43, inserimento misto con
evento manuale, e #205): la preview futura puo quindi indicare 4+2 marcatori,
non soltanto i precedenti 4+1. Dettaglio nel piano; **ricalcolare sempre al deploy**.
Non confondere con il riuso dei Word: questa modifica riguarda solo la lettura
dei PDF fornitori. Storico e regole di match restano; non si eliminano documenti,
DDT, righe Incoming, Word/PDF, numeri o dati Quarta/eSolver.

**Integrazione DB additiva obbligatoria:** nuove tabelle
`documenti_ai_estrazioni` (letture per documento/hash, NON una riga materiale
globale) e `documenti_ai_consumi` (tentativi/token effettivi, costo sconosciuto
non equiparato a zero). Il bootstrap le crea al normale avvio; per Alpha usare
prima la preparazione controllata qui sotto. Nessuna rilettura AI al bootstrap.

Prima di installare: rifare audit spazio e writer, attendere la conclusione dei
run AI; backup/restore verificati e manutenzione concordata restano obbligatori.
Non fermare un run lungo per questa correzione. Non copiare il DB di sviluppo.

Con codice candidato, senza avviare bootstrap/job, effettuare preview read-only:

```bash
python -m scripts.prepare_certificate_ai_reuse
```

Usare il contesto di audit/deploy previsto dal runbook, con configurazione DB
Alpha corretta. Non eseguirla accidentalmente sul DB locale o sull'altro stack.
La preview funziona anche prima della creazione delle due tabelle, non fa AI,
non riscrive valori ed espone digest/conteggi/eccezioni da riconfermare all'utente.
Nella prima fotografia del 29/10: 212 JSON normalizzabili; cio NON garantisce
identita completa o equivalenza di ogni campo. Quattro certificati senza JSON
(9/60/206/277) hanno dati inseriti manualmente: **NON rileggerli neppure una
tantum**. Confermato anche il DDT manuale 205. Non usare lo stato AI della riga
accoppiata per classificare il documento: puo riferirsi al lato complementare.
Anche il controllo tipo Leichtmetall deve rispettare l'esclusione dei manuali.
Non trasformare i valori manuali in un unico JSON del PDF: possono contenere
interpretazioni LST03, correzioni o quantita per riga. Arconic 357 conserva un
vecchio JSON parziale ma il numero e gia stato completato dall'utente: proteggere
questa correzione, senza imporre una rilettura automatica. Sette certificati nuovi
e un Bozen senza riga non vanno scambiati per cache perse. **Ricalcolare al deploy.**
Preview/apply distinguono `manual_no_automatic_ai` e i DDT manuali. Controllare
la nuova preview su Alpha prima dell'apply, senza riusare gli ID della fotografia.
Nessuna bonifica o migrazione su Alpha autorizzata ora.

Solo con approvazione, nuovo backup verificato e assenza writer, sostituire i
segnaposto con il digest della preview corrente e il dump realmente verificato:

```bash
python -m scripts.prepare_certificate_ai_reuse --apply \
  --expected-digest DIGEST_PREVIEW_CORRENTE \
  --maintenance-confirmed --backup /audit/DUMP_VERIFICATO.sql
```

La preparazione rifiuta run attivi, writer concorrenti (NOWAIT), digest cambiato
o backup mancante/non riconoscibile. In un'unica transazione crea/backfilla le due
nuove tabelle e aggiunge SOLTANTO la provenienza `manual_document_entry` per i
documenti classificati dalla preview approvata (fotografia: 4 certificati + 1 DDT).
La provenienza e un'evidenza a livello documento, non una nuova riga Incoming;
rimane anche dopo merge, sgancio o svuotamento di valori e impedisce future
riletture automatiche. Il confronto del digest esclude esclusivamente gli ID
dei marcatori appena aggiunti: tutti i record originari devono restare identici.
Il report espone ID documenti/evidenze aggiunti. Nessun valore manuale, campo
interno, match, ID esistente, Word/PDF o export viene riscritto dal preparatore.
Non genera file e non chiama AI. Il controllo formato/hash del dump NON sostituisce il restore isolato.
La seconda preview deve essere idempotente; niente nuove letture a pagamento.

Dopo avvio controllato: verificare campioni di stesso PDF su piu righe, arrivo
DDT successivo, LST03, Leichtmetall e riuso senza nuovi consumi, preservando dati,
file e export. Verificare separatamente manuali senza AI, identita corrette
dall'utente, concorrenza con altri candidati e blocchi dopo disaccoppio.
La modifica di un dato puo indebolire/escludere il match: non congelarlo per il
riuso del JSON. `Disaccoppia documenti` mantiene il blocco anche nella prima
proposta automatica del batch, non solo nel rematch. Test che generano dati,
documenti o sganci solo su clone isolato.

**Comprendere anche le tre correzioni della seconda revisione:** contraddizioni
dei dati fornitore non aggirabili dal rematch; esclusione fonti prima di ranking
e ambiguita (nessuna promozione automatica del secondo candidato debole);
rivalutazione dopo merge, anche concorrenti, per piu righe dello stesso PDF.
Le righe gia elaborate possono restare fonti di sola lettura, quelle rifiutate
dal controllo tipo no. LST03 conserva la lega raw per il match e 6082H per la
vista Incoming; gli ordini Metalba storici abbreviati non vengono riscritti.
Nessuna ulteriore migrazione DB o bonifica massiva per questi tre punti.

Prima del futuro deploy ricontrollare la sola eccezione rilevata nella copia
offline del 29/10: Incoming #91, documento certificato #90, CDQ 26141,
DDT 75732547, articolo `A62082BIU` sul DDT e `A62082BTU` sul certificato.
Non modificare/scollegare dati esistenti, non trasformare automaticamente I in T
e non inviarli nuovamente all'AI. Segnalare il confronto all'utente: non basta
a dimostrare quale campo sia corretto e gli ID vanno riconfermati su Alpha.
Nella fotografia il match e confermato dall'utente e la riga e validata: non
viene cambiata dal rematch, ne va riaperta automaticamente per il deploy.

Rollback solo codice: conservare le tabelle/dati; il vecchio codice tornerebbe
a rileggere gli storici, perderebbe la protezione dei manuali e ripristinerebbe
i limiti del vecchio rematch. Non presentarlo come rollback operativo equivalente;
concordare prima la riattivazione dei batch. Non cancellare cache o documenti.

### Esito 28/10 — Alpha 10.6 installata, riaperta e timer verificato

Installato il sorgente `9a2a98e53aed53db6a61224aebf6f6fb444056b0`, pacchetto
`v0.1.0-alpha.10.6-deploy` (`322a9f0`). Riapertura alle 14:24 italiane;
health pubblico/backend 200, controlli dati/file/export e UI riusciti.
Primo timer naturale verificato alle 14:39 italiane: DDT run 2491 riuscito,
Quarta run 10028 riuscito, nessuna sincronizzazione manuale. Health finale 200.
Durante Quarta osservato un timeout di una prova health a 15 secondi, rientrato
alla fine del ciclo; dettaglio e limite preesistente nel verbale. Non equiparare
il solo controllo all'avvio alla prova della cadenza 15 minuti.

Backup coerenti app/DB/storage verificati mediante restore isolato, timestamp
unico `20261028_120400`. Applicati con OK separati i soli metadati
ID62/268/285/308 e una copia Word ID313 per quota 894/OL1087, DDT 2626 del 27/10,
2330 pezzi. Fonte62 originale, tutti i 3983 file precedenti, 102 versioni PDF e
98 righe export invariati. Nessun PDF generato né migrazione o pulizia.
Seconda preview con zero riusi. Non rieseguire questi recuperi.

Nel tentativo 10.5 cinque SDT vuoti (`<w:sdtContent/>`) non venivano riempiti:
protezione correttamente intervenuta prima del commit. Correzione fatta solo
in locale, testata anche sul Word reale e su un clone isolato del DB; nuovo
tag 10.6 senza spostare 10.5. Campi tabella blu `0070C0`, numero/data nello stile
preesistente. Non aggirare `shipment_fields_not_updated` in casi futuri.
Dettaglio, perimetro, evidenze e limiti nel
[verbale della manutenzione](alpha10_6_recovery_20261028.md).

### Modifica 28/10 — ciclo Word/DDT/PDF (installata con Alpha 10.6)

Piano, cause, perimetro dati e verifiche:
[integrità Word e recupero](../tasks/word_ddt_lifecycle_repair_plan_20261028.md).
Preparazione successiva richiesta dall'utente:
[preflight Word 28/10](alpha_word_preflight_20261028.md), con inventario Alpha
aggiornato, spazio, quattro recuperi proposti e comandi condizionati.
La revisione Astra ha rilevato R1–R3, corretti in locale dopo approvazione:
input PDF accoppiato al record corretto anche con upload concorrente; allegati
su Word ereditato senza perdita delle pagine incorporate; totale DDT aggiornabile
quando una copia completata è diventata riferimento. Corretto anche il residuo
di pagina vuota dopo rimozione degli allegati. Cause e prove restano nel piano.
Prima del deploy serve autorizzazione esplicita e nuova preview sui dati reali.
**La correzione locale NON sana automaticamente lo storico di Alpha.**
Estendere la preview storico a contenuti/pagine e ruoli delle fonti: la verifica
dei soli identificativi nei PDF non prova l'integrità delle seconde pagine.

- Distribuire backend/frontend coerenti. Nessuna nuova colonna prevista:
  metadati additivi nel JSON `word_reference` già esistente e campi API additivi.
  Non cambiano ID primari, numerazione, schemi eSolver/Quarta o regole normative.
- I nuovi upload sono normalizzati prima della pubblicazione. Gli aggiornamenti
  automatici mantengono percorso/impronte senza creare revisioni utente fittizie.
  File precedenti conservati; un download senza cambiamenti non crea nuove copie.
  Non ricostruire corpo tecnico, firme o pagine aggiuntive al semplice download.
- Le basi manuali sono per documento/versione, non per solo numero certificato.
  Il vecchio file condiviso non va cancellato né copiato su tutte le quote:
  quando necessario la base viene ricavata dal proprio Word verificato,
  rimuovendo solo gli allegati PDF gestiti dall'app. Nessuna bonifica al bootstrap.
- La pagina della quota distingue fonte OL/F3 e documento esatto della
  spedizione. Più righe DDT non sono un'ambiguità in sé; non riassegnare il
  Word anticipato al DDT e non introdurre una scelta manuale ordinaria per i riusi.
- PDF: input privato stabile, verifica finale di record/file/revisione sotto
  lock, ordine OL → quota coerente con il worker. Se il Word cambia, nessun
  nuovo PDF pubblicato. Le versioni/file precedenti e i PDF chiusi restano intatti.
- Allegati di Word ereditati: mantenere corpo completo e firmatari; non ricostruire
  dal solo template o dalle sole pagine registrate separatamente. Collaudo locale
  2 → 3 → 2 pagine, conservando immagini e seconde pagine, anche sul DDT successivo.
  Nessuna rimozione retroattiva automatica di pagine sui documenti storici.
- Una fonte pubblicata ancora etichettata `ddt_reused` non va sovrascritta dal
  worker come una copia. Il download/PDF aggiorna solo i campi spedizione
  verificati; ruolo, allegati, numero e revisione tecnica rimangono protetti.

**Preview storico, prima di qualunque recupero:** nuova esecuzione read-only con
il codice candidato, contro il DB/storage Alpha reali, non copie del DB locale.
Non usare GET che avviano refresh o le chiamate di generazione come test.
È disponibile `python -m scripts.audit_word_lifecycle --report PERCORSO_NUOVO.json`:
non ha modalità apply, usa una transazione READ ONLY su PostgreSQL, non avvia
bootstrap/job e non contiene token/URL privati nel report. Eseguirlo solo nel
contesto di audit/deploy autorizzato, con volume storage montato in sola lettura.
Il report è classificazione/preparazione, NON autorizzazione a correggere ogni caso.

Ricontrollare tutta la catena: fonte/copie e relativi ID/versioni, identità
quote, numeri dentro i file e nomi download, basi manuali, seconde pagine,
allegati, versioni PDF, link/export. Non confondere revisione storica conservata
da un PDF chiuso con un riferimento errato da aggiornare alla versione più recente.

Fotografia iniziale del 28/10, **da ricalcolare**:

- OL1087 fonte ID62/quota 894: impronta discordante. Dopo confronto e approvazione
  del documento esatto conservare fonte ID62, riallineare solo i metadati
  autorizzati e far predisporre la copia della quota con il proprio ID ordinario.
  Non ricaricare/riadottare il Word attraverso l'utente per aggirare il bug.
- ID268/OL1058 e ID285/OL1025: percorso nei metadati precedente al file attuale,
  impronta tecnica equivalente. Valutare il solo allineamento del collegamento;
  non modificare PDF, numero, ID, versioni, URL/export né farli apparire riemessi.
- Basi condivise nei gruppi ID137/177/71, ID189/99, ID194/74, ID208/88/225:
  verifica per documento; nessuna prova automatica che i PDF siano errati.
- OL986 quote898/899: apertura/diagnosi correggibili, ma CDQ 24-0985 mancante e
  materiale cambiato sono impedimenti reali: non forzare Word/PDF.
- OL1148 quote895/896 e PDF 296/297: conservarli. Il confronto testuale dei 93 PDF
  chiusi della fotografia trova numero/OL/F3/DDT coerenti, non certifica ogni
  valore tecnico o ogni pagina storica. Nessuna rigenerazione massiva.

La preparazione successiva ha confermato anche ID308/OL1137 come terzo percorso
precedente equivalente: inventario aggiornato di 312 certificati/98 PDF, non
304/93. Questi conteggi e gli ID vanno riconfermati prima del fermo.

Per il recupero presentare elenco chiuso delle scritture e hash prima/dopo,
ottenere OK specifico, fermare writer/job in finestra concordata e verificare
backup DB/storage/app. Ora è disponibile in locale la CLI separata
`recover_word_lifecycle_alpha`, collaudata per soli metadati allowlist: piano
approvato esatto, backup, lock NOWAIT, confronto globale protetto e journal
prima/dopo. Il comando `audit_word_lifecycle` resta invece SOLO preview.
La nuova CLI non corregge file Word/PDF e non genera copie. Il 28/10 è stata
eseguita solo per i quattro metadati approvati; la separata CLI Word ha poi
creato la sola quota 894, come nel verbale. Questa quota è già recuperata:
non è un'azione pendente. Per un futuro recupero serve una NUOVA preview della
procedura Word esistente e un nuovo perimetro approvato, senza riuso dei report storici.
Riaprire solo dopo confronto dei dati/file protetti e degli esiti autorizzati.
I normali flag snapshot/riuso già approvati restano da preservare.

Rollback prudenziale: non cancellare basi nuove/vecchie, file o quote comparse
dopo la riapertura. Un downgrade ripristina la vecchia logica delle basi condivise:
non riaprire scritture con codice precedente senza verificarne la compatibilità.
Nessun ripristino indiscriminato del vecchio DB e nessuna pulizia implicita.

Collaudo della prima consegna locale: 720 test backend Linux e 111 test PostgreSQL dedicati
superati, 34 frontend e build riusciti, UI React con API simulate e rendering
Word/PDF sintetico verificati. Dettaglio, limiti della fixture e successiva
revisione Astra nel piano collegato. Queste prime suite non coprivano R1–R3;
i nuovi test e il collaudo conclusivo sono descritti nella sezione «Chiusura
locale R1–R3» del piano. Non equivale a un controllo post-deploy o al recupero dati.
Ripetizione conclusiva: **725 backend Linux + 116 PostgreSQL isolati + 34 frontend
superati**, build riuscita e controllo visivo dei PDF sintetici. Nessuna nuova
migrazione; i 116 casi PostgreSQL saltati nel runtime senza DB sono stati tutti
eseguiti separatamente, non sono rimasti controlli richiesti saltati.

Preparazione successiva, prima del deploy: **732 backend generali + 126 PostgreSQL
dedicati + 34 frontend superati**, build riuscita; includeva la nuova procedura
puntuale per i metadati, a quella data non ancora applicata su Alpha (esito
effettivo del 28/10 nel verbale). Inventario aggiornato, allowlist e
risultati nel preflight collegato sopra. Le prove locali non sostituiscono il
collaudo delle candidate effettive e la nuova baseline in manutenzione.

### Arconic identità certificato/DDT — installata il 24/10/2026

Pubblicata con autorizzazione esplicita, pacchetto Alpha10.4; postcheck dati/file/
export e primo timer reale conclusi positivamente il 24/10.
Modifica circoscritta ai prompt Arconic e a un recupero facoltativo prima della
normalizzazione/cache. Nessuna migrazione database, bonifica storica, sostituzione
di documenti, modifica dei matcher o delle soglie degli altri fornitori.

- Certificato: leggere Cert Number EEP e CAST/JOB completo, inclusi i job dopo
  slash. DDT: distinguere job numerici da codici imballo BG5-PKG, mantenendo i
  package separati per riga materiale. Conservare l'ordine stampato.
- Una sola rilettura supplementare per documento nell'invocazione; per i
  certificati il risultato è poi riutilizzato dalla cache del run. Recupero solo
  su identità mancante/malformata o incongruenza riconoscibile (es. numero DDT
  letto come package). Non è una certificazione della correttezza di ogni numero
  formalmente valido, né un nuovo controllo incrociato con altri documenti.
- Rilettura con timeout 45 secondi, max 2048 token output e retry SDK disattivati.
  Un timeout/errore/JSON non valido nella sola rilettura **non deve trasformare il
  documento in un file fallito o interrompere il lotto**: mantenere la prima
  lettura e proseguire. Su molti documenti incompleti il tempo può aumentare;
  non affermare che il recupero non abbia latenza. Invariata la gestione degli
  errori della prima chiamata AI, preesistente.
- Non cambiare chimica, meccanica, note, peso o righe dal recupero. Per il DDT
  aggiornare solo package della riga identificata univocamente da riga/articolo/
  CAST concordanti; nessuna associazione in base alla posizione. Conservare
  prima risposta e rilettura nelle evidenze, senza sovrascrivere dati manuali:
  le protezioni applicative esistenti restano al salvataggio.
- Verifica pre/post pubblicazione: documento completo senza seconda chiamata;
  recupero del suffisso mancante; DDT con più righe e package; rilettura fallita
  senza blocco dei documenti successivi; certificati omonimi o non pertinenti non
  collegati con regole più permissive. Non importare database o file di collaudo.

Evidenze locali del collaudo API: `.tmp_server_audit/arconic_20261024/app_trial/`.
Sei chiamate sulle funzioni applicative, costo prudenziale totale $0.261255;
due coppie corrette e quattro errate nella matrice 2 righe DDT × 3 certificati,
recuperi mirati certificato/DDT riusciti. L'omissione iniziale nei due test di
recupero è simulata; la rilettura è una vera chiamata OpenAI. I file di collaudo
sono privati/locali e non devono entrare nell'immagine distribuita.
Controlli locali ripetuti: suite backend 766 test senza errori; i 98 test
PostgreSQL inizialmente saltati sono stati poi eseguiti e superati su un
database temporaneo isolato. Suite Arconic aggiornata: 29 test superati.
Simulazione aggiuntiva: 1.000 documenti nel recupero/normalizzazione con errori
API, timeout e risposte malformate; nessun blocco o modifica ai campi estranei.
Confronto delle tre estrazioni AI certificate con il collaudo precedente:
nessuna variazione dei valori normalizzati di chimica, proprietà e note.
Preflight e successivo verbale del passaggio:
[Alpha 10.4 — Arconic](alpha10_4_preflight_20261024.md).

### Storico dei rilasci fino all'11/11/2026

**Passaggio a Beta 1 l'11/11:** [verbale](beta1_deploy_20261111.md).
Ripiego di quel solo rilascio: Alpha 10.9, non 10.8. Conservare backup
`20261111_200236`, immagini precedenti e nuove tabelle/file tecnici; non fare
un restore DB indiscriminato dopo nuove attività. Prima di fermare verificare
anche i nuovi job queued/running, senza interrompere una lettura per la sua età.
La migrazione Nome PDF e le due tabelle tecniche sono già applicate: verificarle
idempotentemente, senza rilanciare vecchi recuperi, AI o archiviazioni.

**Storico: Alpha 10.9 installata e riaperta il 02/11; integrita e primo timer verificati.**
Pacchetto `v0.1.0-alpha.10.9-deploy`, deploy `b628288`, sorgente
`7485ff6e2480cfb21a0d7cdf5e1388a79d51eac1`, app sempre `0.1.0.alpha.10`.
[Verbale 10.9](alpha10_9_preflight_20261102.md). Cinque moduli backend; frontend,
dipendenze e configurazione invariati. Nessuna migrazione, bonifica o pulizia.
Backup e restore isolato verificati; prima di riaprire tutte le46 tabelle,
4.526 file storage ed export identici. Riuso227 letture, sette manuali protetti,
13 registrazioni consumo AI preesistenti invariate. Non azzerarle o rileggerle.
Per i prossimi postcheck rilevare conteggi dalla nuova baseline: una cache
valida può avere fonte `legacy_evidence` oppure `ai`. Contare ogni lettura
persistita effettivamente riutilizzabile, non soltanto le storiche; non imporre
219/227 letture o zero consumi a un database su cui gli utenti hanno lavorato.
Rollback immediato: codice/runtime10.8, con backup della manutenzione
`20261102_194500`; preservare nuove evidenze e verificare eventuali DDT parziali
prima di un downgrade. Copie PC e server conservate, nessuna pulizia implicita.
Primo timer naturale20:13–20:14 italiane: DDT2968 success, Quarta10535 ok,
nessuna sincronizzazione manuale. File/export e dati protetti invariati;
solo le cinque normali tabelle job cambiate. Quarta circa28,55 secondi contro
28,51 prima del deploy: rallentamento preesistente conservato nel verbale.

**Storico: Alpha 10.8 installata il 30/10 sera; riapertura, integrita e primo timer verificati.**
Pacchetto `v0.1.0-alpha.10.8-deploy`, deploy `8ab26e5`, sorgente
`f74c29384eb10e5b2ac6bd88555768bc938e6040`, app sempre `0.1.0.alpha.10`.
[Verbale 10.8](alpha10_8_preflight_20261030.md). Solo codice Arconic/Metalba:
nessuna migrazione, bonifica, nuova AI, aggiornamento dipendenze o pulizia.
Preservare backup e immagini di rollback; non ripetere la preparazione AI
o recuperi DDT/Word gia conclusi. Alpha 10.7 era lo stato di rollback di quel deploy.
Primo timer 22:09–22:10 italiane: DDT2701 success, Quarta10256 ok. File/export e
dati protetti invariati; solo normali sync e last_login utente1 documentato.
Resta il rallentamento Quarta sincrono di circa 29 s gia noto prima del deploy.

**Storico: Alpha 10.6 installata il 28/10; riapertura e primo timer verificati.**
Pacchetto `v0.1.0-alpha.10.6-deploy`, deploy `322a9f0`,
`SOURCE_COMMIT=9a2a98e53aed53db6a61224aebf6f6fb444056b0`, app sempre
`0.1.0.alpha.10`. [Esito e recuperi 28/10](alpha10_6_recovery_20261028.md).
Non ripetere i quattro metadati né la copia quota 894. Nessuna nuova migrazione.

**Storico: Alpha10.4 installata il 24/10, con primo timer verificato.**
Rallentamento Quarta preesistente documentato nel verbale. Questo documento non
autorizza nuove pulizie, commit/push, fermi, scritture dati o deploy. Ogni nuova
operazione richiede l'indicazione dell'utente; l'OK al deploy non equivale
all'OK a cancellazioni o recuperi massivi.

Precedente pacchetto installato: `v0.1.0-alpha.10.4-deploy`, commit deploy `5d2fdcd`,
`SOURCE_COMMIT=89c5fe40578edf025ed8a4460625a5177de2e964`, versione app
`0.1.0.alpha.10`. Sono riferimenti storici da confrontare col server, NON tag
da riutilizzare o spostare al prossimo aggiornamento.
Esito storico: [verbale Alpha 10.4](alpha10_4_preflight_20261024.md).
Precedente pacchetto 10.3: `2a31915`, sorgente `62767a6e8009130c93c13b6d639d81161dfba402`;
[verbale Alpha 10.3](alpha10_3_preflight_20261019.md).
Precedente pacchetto 10.2: `3168cef`, sorgente `ec5b949804070fd17219d5b5221e96ddce33eb16`;
esiti e incidente del backup: [verbale Alpha 10.2](alpha10_2_preflight_20261018.md).
Precedente pacchetto 10.1: `b6b9e44`, sorgente `b91c0b0973bbae3d4095c947bb91b822dbc434e0`.
Esiti, backup, approvazioni e arresti intermedi sono conservati nel
[verbale Alpha 10.1](alpha10_1_preflight_20261009.md): le sue prime sezioni
descrivono fasi superate, prevale l'esito finale e il ricontrollo sotto.

La [sequenza operativa](#sequenza-per-ogni-deploy-beta) è ora all'inizio del manuale.
Le operazioni del 01/10 e 09/10 sono concluse. Nessuna quarantena speciale
per OL1232. Non usare i backup di sicurezza come spazio sacrificabile.

#### Tag base mutabili e dipendenze — lezione del 24/10

`--pull=false` non prova che BuildKit riusi il vecchio digest di un tag base.
Confrontare gli strati effettivi prima di autorizzare una ricostruzione: il
24/10 python:3.11-slim risolveva una base più recente; la sola build candidata
è stata fermata senza toccare l'app. Non considerare un aggiornamento di
dipendenze un effetto implicito accettabile di una correzione applicativa.

Per una modifica di SOLO codice, con Dockerfile/requirements/configurazione
semanticamente invariati, è stato collaudato il riuso dell'esatto runtime
operativo: wrapper di build privato, base verificata per ID immutabile, rete
disabilitata, sostituzione COMPLETA delle directory app/scripts nella sola
immagine candidata (mai sui volumi o nel container operativo), nessun apt/pip.
Verificare prefisso identico di tutti i layer precedenti, Config invariata e
ogni file app/scripts identico al pacchetto. Conservare wrapper, ID e prove nel
verbale/backup. Non usare questa variante se cambiano dipendenze o istruzioni
runtime. Il Dockerfile sorgente del pacchetto non va modificato di nascosto.
Frontend riutilizzabile soltanto se tutti i sorgenti/configurazioni coincidono,
non per la sola versione stampata. Resta obbligatorio collaudare la candidata
effettiva, preservare le immagini di rollback e avviare senza build/pull impliciti.

Il parent `/srv/certi_nt` è root-owned: non aggirare i permessi per rinominare
l'intera app o cambiare mount. Usare il percorso soft già documentato sui soli
contenuti della directory app validata, con writer fermi, backup verificati e
.env preservato; dati/storage e altri stack restano esclusi.

### Modifica 19/10 — progressivo DDT e quantità parte del totale (installata 19/10)

Piano e compatibilità: [nota numerazione/quantità](../tasks/ddt_shipment_number_quantity_20261019.md).
Questa sezione non autorizza il deploy, backfill o rinumerazioni storiche.

1. Prima: nuovo controllo spazio, attività utenti e snapshot; backup app/DB/storage
   verificati secondo questo runbook. Misure aggiornate e nuovo disco IT nella
   sezione spazio sotto: root e disco dati vanno misurati separatamente.
   Stream di backup con logging `none`.
2. Preview read-only `ddt_shipments.preview_legacy(db)` sul DB Alpha reale: funziona
   senza la nuova colonna. Conservare conteggi/hash, elenco Word aperti, numeri
   già condivisi tra più DDT, file/PDF e vista export. Nessuna copia dal DB locale.
3. Con writer/job fermi, aggiungere SOLO `shipment_context JSON` nullable sulla
   tabella certificati mediante `ddt_shipments.ensure_schema(connection)`, con
   motore/schema Alpha reali. Verificare idempotenza e dati preesistenti invariati.
   Non interrogare il nuovo ORM completo prima della colonna; non avviare bootstrap
   per una semplice preparazione schema. Nessun backfill o rigenerazione massiva.
4. Installare un pacchetto coerente. I nuovi DDT useranno la sequenza aggiuntiva;
   numeri/PDF storici, Word aperti non migrati e nomi PDF personalizzati restano
   invariati. OL1090/2375 e 2418 sono verifiche storiche, NON liste da correggere.
5. Dopo: controllare numero dentro tutte le pagine Word/PDF, nome `.docx`, PDF
   standard/personalizzato e `NomeFilePdf` export; due quote stesso DDT restano
   distinte con stesso numero e quantità parte/totale. Non chiudere PDF aziendali
   per collaudo. Verificare timer, flag riuso/snapshot e spazio finale.
6. Rollback: non cancellare la colonna nullable, nuovi numeri/quote o documenti
   comparsi dopo la riapertura, né ripristinare indiscriminatamente un DB vecchio.
   Il vecchio codice non conosce il quarto segmento: prima di riaprire scritture
   con un downgrade verificare i nuovi record e concordare il recupero; preferire
   correzione in avanti. Backup e precedenti immagini restano conservati.

### Modifica 17/10/2026 — tag Requisiti cliente in Certificazione (installata 18/10)

Il tag è stato aggiunto sotto Cliente nella lista OL, riutilizzando i requisiti
già consultabili nei DDT. Non indica che la seconda pagina sia già caricata.
Audit e collaudo: [nota di intervento](../tasks/certification_customer_requirements_20261017.md).

- Pubblicare **backend e frontend dello stesso commit**: la lista espone il nuovo
  campo additivo `customer_requirement_articles`, con F3 separati per OL.
  Non cambiano schema DB, permessi, standard, Word/PDF, riuso o raccolta DDT.
  **Nessuna migrazione, backfill, pulizia o rigenerazione certificati per questo punto.**
- Prima/dopo: confrontare un OL con requisiti (riferimento audit: OL2026000962,
  F3 1142000100), uno senza, uno senza DDT e uno con più F3. Il tag apre solo
  la finestra dei requisiti, non il dettaglio OL e non una generazione documenti.
  Le schede alternative di famiglia devono restare esplicitamente ambigue;
  eventuali F3 proposti devono riportare la verifica dell'associazione.
- Verificare assenza di tag duplicati, 11 colonne nella lista OL, filtri e
  ordinamento invariati; controllare anche il dialogo esistente in DDT da
  certificare (13 colonne, azione PDF invariata). Se l'API requisiti non è
  disponibile deve apparire l'avviso con Riprova, non un falso "nessun requisito".
- Collaudare prima in locale/simulazione: le GET lista/dettaglio Alpha possono
  avviare aggiornamenti o automatismi già esistenti, non usarle come semplice
  audit read-only su dati reali. Non creare PDF reali per provare il tag.
- Per rollback ripristinare il pacchetto precedente coerente backend/frontend;
  non occorre modificare il DB. Restano obbligatorie tutte le cautele generali
  sopra (spazio, autorizzazione, attività utenti, backup, esclusione Lab).

Questa sezione prepara un futuro deploy: **Alpha non è stato modificato**.

### Modifica 17/10/2026 — righe base nel Registro certificazione (installata 18/10)

Correzione di sola presentazione: la base Word senza DDT resta conservata per
riuso/ereditarietà, ma non appare come lavoro aperto aggiuntivo quando esiste
il corrispondente documento di quota. Il DDT già noto senza quota preparata
non viene più descritto come "In attesa DDT". Dettagli, limiti e piano separato
per i Word discordanti: [audit registro](../tasks/register_early_word_visibility_20261017.md).

- Pubblicare backend/frontend coerenti: nuovi campi additivi di risposta
  `ddt_received` e `hidden_certificate_ids` (quest'ultimo gestisce il refresh).
  **Nessuna migrazione DB, cancellazione, fusione record, rigenerazione PDF o
  recupero massivo.** Non modificare i flag di riuso/raccolta già attivi.
- Preview Alpha in sola lettura del 17/10: 228 record numerati -> 211 visibili,
  17 basi nascoste. Sono conteggi di verifica, NON una lista da cancellare;
  ricalcolarli al deploy sui dati aggiornati. DB e storage conservano le basi.
- Caso guida OL2026001091/F3 531000300: base ID99 non mostrata, quota ID189
  DDT2418-08/10/2026 con Word/PDF chiuso ancora visibile e invariata. Confrontare
  file, numerazione, versioni PDF ed export prima/dopo senza generare documenti.
- Verificare OL1000: due quote dello stesso DDT2457 (ID201/202) restano due
  righe. OL1019/1020: Raw e altre lavorazioni ereditate non vengono nascosti
  per il solo OL coincidente. Nessuna deduplicazione per solo numero o DDT.
- Verificare il messaggio "DDT presente — verifica richiesta" sui casi ancora
  senza quota ma con DDT noto (riferimenti audit OL1012/977/1071/1128/1156).
  Per i quattro casi diversi da OL1012 vedere la correzione A/B sotto: il
  normale riuso potrà preparare la quota e il messaggio non sarà più applicabile.
  Non forzare il riuso: controlli Incoming e identità materiale restano attivi.
- Il conflitto Word OL1091 per un eventuale futuro DDT è distinto dalla
  visibilità registro: per la gestione della fonte vedere ora C/D sotto.
  La conferma di un Word storico non è automatica e non rimuove basi/file.
- Collaudare refresh e cambi pagina in locale con fixture: il registro non
  deve reinserire la base. Su Alpha i refresh possono attivare automatismi
  preesistenti, quindi non usarli come audit puramente read-only.
- Rollback del pacchetto coerente, senza modificare DB/storage per questo
  punto. Restano tutte le mitigazioni generali e le altre modifiche pendenti.

### Modifica 17/10/2026 — riuso Word A/B (installata 18/10)

Approvati in sviluppo: nuovi lotti dello stesso singolo materiale e falso
conflitto di riferimenti legacy operatore/Quality Manager. Evidenze e limiti
nella sezione A/B dell'[audit registro](../tasks/register_early_word_visibility_20261017.md).
La successiva implementazione locale C/D e le regole concordate sono nel
[piano di ripresa C/D](../tasks/word_reference_and_material_changes_resume_20261017.md).
Per pubblicarli serve anche la preparazione additiva della sezione C/D sotto:
il vincolo «nessuna migrazione» di A/B riguarda soltanto A/B.

- Nessuna migrazione, correzione firme, backfill dei riferimenti persone,
  riscrittura di vecchi Word/PDF, cancellazione o rigenerazione massiva.
  Operator resta chi ha preparato il Word, non chi genera il PDF.
- Prima dell'aggiornamento ripetere la preview con `plan_item` in transazione
  READ ONLY, sul DB Alpha reale e con codice candidato solo in memoria.
  Riferimenti del 17/10: quote 684/711/767/800 (OL977/1128/1071/1156) ora
  ammissibili; simulazione futuro DDT OL1139 ammissibile da ID95. Ricalcolare
  tutti gli esiti e segnalare differenze inattese prima della riapertura.
- Verificare che OL1012 rimanga fermo per nuovo CDQ non pronto e che le
  simulazioni OL1091/1095/972 mantengano `different_word_sources`. Non eseguire
  `apply_item`, sync o GET mutanti come semplice audit.
- Lotti crescenti ammessi solo per un materiale completo, senza rimozioni o
  sostituzioni. Non allargare ai materiali multipli: possibile chimica pesata.
  Conflitti tra persone note, firme/testi/immagini/allegati diversi restano protetti.
- Alla riapertura il normale worker già autorizzato potrà creare nuovi Word
  di quota ammissibili. Questo è un effetto previsto del codice, non una
  bonifica DB. Non richiede copia del DB locale né una nuova raccolta storica.
  Non generare/chiudere PDF per collaudo. Preservare i flag già attivi.
- Dopo: controllare esiti worker/errori, numero e campi spedizione delle sole
  quote nuove, hash dei documenti sorgenti/PDF precedenti e coerenza export.
  Un errore non autorizza a forzare la scelta di un Word o cambiare materiali.
- Rollback: ripristinare pacchetto coerente; conservare nuove quote/documenti
  e verificare attività utenti intervenute. Non cancellare dati creati nel
  frattempo né ripristinare indiscriminatamente il DB. Backup e cautele generali
  restano obbligatori. Questa nota NON autorizza il deploy Alpha.

### Modifica 18/10/2026 — riferimento Word e variazione materiali C/D (installata 18/10)

Sorgenti implementati, verificati e installati su Alpha il 18/10; colonna
`word_reference` già presente. Le istruzioni seguenti documentano il passaggio
eseguito, NON autorizzano a ripeterlo o a sistemare i documenti storici.
Dettagli e prove nel [piano aggiornato C/D](../tasks/word_reference_and_material_changes_resume_20261017.md).
Regola confermata: Word completato per OL/F3 come riferimento, pagine/allegati
ereditati dal Raw; ogni DDT considera tutti i materiali attuali dell'OL.

1. Prima: audit read-only e backup secondo il runbook; confrontare conteggi,
   file e versioni PDF. Riferimenti audit 18/10: 228 Word / 182 gruppi OL/F3,
   29 gruppi con più record; conflitti reali OL1091/1095/972. Materiale cambiato
   su basi aperte OL986/1012/1251, con CDQ mancanti in Incoming. Ricalcolare:
   non sono liste da correggere, cancellare o adottare automaticamente.
2. Con app/job fermi e immagini candidate costruite, aggiungere SOLO la colonna
   JSON nullable `word_reference` su `quarta_taglio_final_certificates` tramite
   `app.modules.quarta_taglio.word_reference.ensure_schema(connection)`, usando
   il motore/schema Alpha reale. Non istanziare query ORM sui certificati nuovi
   prima della colonna. Helper idempotente; verificare tipo/nullable e prima/dopo
   conteggi, identità, nomi/hash dei documenti e versioni PDF.
   Il bootstrap contiene la stessa preparazione, ma NON usarlo come sostituto
   dell'intervento controllato: avvia anche altri comportamenti applicativi.
3. Nessun baseline o backfill del riferimento: i vecchi valori restano NULL.
   Il codice mantiene il confronto prudente per lo storico equivalente. Dove
   ci sono Word diversi, l'utente verifica il file completo e usa «Usa questo
   Word come riferimento». Niente selezione tramite massimo ID/data e niente
   riapertura di PDF per adottare una fonte valida. Su OL972 verificare norma
   e limiti del file reale prima della scelta; un baseline legacy non è prova.
4. Prima di riaprire: migrazione e test sulle immagini realmente installate,
   backend/frontend coerenti; permessi delle nuove azioni limitati a Qualità/IT.
   Preservare i flag raccolta/riuso già autorizzati. La vecchia API export PDF
   e i relativi permessi devono rimanere invariati; la nuova colonna è interna.
5. Dopo: il normale worker potrà preparare nuovi DDT e aggiornare le sole copie
   automatiche aperte con revisione superata e impronta integra. Upload e altre
   modifiche esplicite avviano un ricontrollo circoscritto allo stesso OL/F3.
   Quote con PDF, modifiche manuali o versioni PDF pregresse non vengono
   sovrascritte automaticamente. Verificare conteggi, revisioni, file sorgenti,
   campi DDT/quantità e log/errori senza creare PDF aziendali per collaudo.
6. Verificare con l'utente i tre conflitti storici e le tre variazioni materiale.
   D: completamento Incoming poi «Aggiorna Word»; deve aggiornare contenuto e
   materiale di riferimento, conservando pagine/immagini/allegati e PDF chiusi.
   Se il formato tecnico è personalizzato e non riconosciuto, il codice conserva
   il documento e richiede verifica: non forzare la rimozione della protezione.
7. Rollback: ripristinare codice coerente backend/frontend, lasciando la colonna
   additiva e i dati/documenti creati nel frattempo. Il codice precedente ignora
   la colonna. Non azzerare revisioni né ripristinare indiscriminatamente il DB;
   verificare l'eventuale lavoro utenti dopo la riapertura. Gli hash/backup
   precedenti servono al confronto, non autorizzano cancellazioni automatiche.

Questa sezione non autorizza deploy, adozioni storiche, pulizie o rigenerazioni
massive. Restano obbligatori audit spazio, conferme e mitigazioni del runbook.

### Stato verificato e attività già concluse

- Primo recupero DDT e attivazione snapshot: 01/10, non da ripetere.
- Il 09/10: colonne `word_standard_snapshot` / `elongation_basis`, baseline
  legacy e tabella archivio preparate; standard 7003 T6 A/A50mm creati su Alpha
  (ID39/40 all'esecuzione), vecchio ID19 e selezioni preservati.
- Archiviazione reversibile di 534 quote / 199 DDT e 23 riusi Word completati
  con OK separati; nessuna cancellazione DDT o generazione PDF implicita.
- Controllo read-only 11/10: 193 Word e 19 PDF finali referenziati presenti,
  697 quote totali, 534 archiviate, 144 attive, 18 completate e 1 esclusa.
  Le 20 quote attive senza OL non vanno collegate forzatamente. Sono fotografie,
  non conteggi da imporre ai dati futuri né prova di recupero di dati mai acquisiti.
- Nelle 40 ore controllate l'11/10: 152 snapshot riusciti e 154 sincronizzazioni
  Quarta riuscite; ultima lettura DDT alle 11:11 italiane. Entrambi i flag true.
- **OL1232:** il 09/10 il Word ID174 aveva 7150 T76 invece di 7075 T62; baseline
  non sufficiente a sanarlo. Nel controllo dell'11/10, dopo il rifiuto iniziale
  409 risulta una rigenerazione HTTP200 del 09/10 alle 20:23 italiane e una nuova
  provenienza `generated` con standard ID21 7075 T62. Non trattarlo ancora come
  correzione pendente sulla sola base del vecchio audit. Questo controllo è su
  log/metadati, non un nuovo collaudo visivo del Word. Conservare la lezione:
  una baseline legacy non certifica retroattivamente il contenuto del documento.
- Collaudo del pacchetto 09/10: 679 test backend senza salti e 28 frontend;
  verifica browser e conversione LibreOffice isolata riuscite. Da ripetere in
  proporzione alle modifiche del prossimo pacchetto, non vale come test futuro.

Le sezioni storiche e di migrazione sotto conservano regole, motivazioni,
comandi condizionati e mitigazioni. Non sono una lista di operazioni da
rieseguire a ogni deploy. Le istruzioni di backup, isolamento, rollback e
protezione del lavoro utenti restano obbligatorie.

Devono restare intatti:

- dati PostgreSQL esistenti (sono ammesse soltanto le migrazioni additive e il recupero approvati);
- file caricati e generati dall'app;
- file `.env` del server;
- configurazioni Nginx/server fatte da IT.

### Coda DDT: deploy del codice distinto dal recupero dati

La funzione `DDT da certificare` conserva uno snapshot locale e richiede un
recupero storico iniziale. **Non copiare sul server le righe importate nel
database di sviluppo.** Il recupero Alpha deve usare esclusivamente la cache,
i certificati e il database Alpha, confrontati con la vista eSolver corrente.
Prima occorrono backup e dry-run Alpha in sola lettura; conflitti/duplicati
restano in verifica. L'importazione reale e l'attivazione di
`DDT_SNAPSHOT_ENABLED` sono due decisioni distinte, ciascuna con OK esplicito.
Lo script `backend/scripts/import_ddt_legacy_cache.py` è solo per il Compose
locale e non va lanciato su Alpha. Dettagli e controlli nel piano
`docs/tasks/ddt_certification_alert_queue_plan.md`, sezione «Passaggio futuro
su Alpha: dati propri, non copia del locale».

La scadenza visiva DDT usa `DDT_CERTIFICATION_DAYS` (default 7; giorni di
calendario, data DDT inclusa come giorno 1). Il parametro è passato dal Compose
Alpha; non occorre migrare dati per la scadenza. Preservare il valore server se
configurato e mantenerlo concordato con il termine eSolver. Il deploy non deve
attivare il job DDT, importare lo storico o cambiare la configurazione eSolver
implicitamente. Gli avvisi sono informativi, non confermano l'invio al cliente.

Aggiornamento 30/09 — **esclusioni manuali DDT**: il bootstrap aggiunge la tabella
`quarta_taglio_ddt_decisions`, senza ALTER sulle tabelle esistenti. Contiene
motivi/autori/date e storico di esclusioni, ripristini e riaperture per dati
modificati. Includerla nei normali backup PostgreSQL e conservarla nei rollback.
Verificare dopo deploy permessi admin Qualità e admin IT (estesi su richiesta
dell'utente il 30/09), vista Esclusi e conteggio sidebar.
Il report recupero passa a **versione 2** e controlla anche le decisioni:
rifare sempre preview; un vecchio report non è riutilizzabile. Nessuna
esclusione va importata dal database di sviluppo. Dettagli nel documento
`docs/tasks/ddt_manual_exclusions.md`.

#### Recupero DDT Alpha protetto

Prima esecuzione completata il 01/10/2026 su Alpha.10, con autorizzazione
esplicita al recupero e all'attivazione. Risultati e backup nel verbale
`docs/deploy/alpha10_deploy_20261001.md`. La procedura sotto resta il riferimento
operativo: non ripetere il recupero iniziale nei normali deploy successivi.

Comando dedicato: `backend/scripts/recover_ddt_alpha.py`; non usare quello locale.
Serve autorizzazione specifica al recupero, oltre a quella al deploy. Per ogni
esecuzione occorre un nuovo collaudo sui dati Alpha: non attivare il job come
conseguenza automatica di questa procedura.

Ordine, nella finestra di manutenzione concordata:

1. Verificare run/caricamenti conclusi; sospendere accessi e writer applicativi.
   Fermare backend/frontend, non PostgreSQL. Non aprire la pagina Certificazione:
   un refresh della vecchia cache potrebbe rimuovere storico ancora da recuperare.
2. Fare/verificare backup DB **Alpha**, storage e app secondo questo documento,
   prima del cambio codice. Il backup deve appartenere a questa manutenzione.
3. Installare il pacchetto verificato come nel deploy soft ma **non eseguire ancora
   `up -d --build`**. Costruire la nuova immagine backend con `compose build backend`.
4. Eseguire prima `--prepare-schema`, con backup e manutenzione confermati:
   aggiunge soltanto `pdf_file_name` alle due tabelle dei certificati/versioni PDF.
   Non avvia bootstrap/job, non legge eSolver, non aggiorna la vecchia cache,
   non crea la coda e non modifica nomi/file o certificati esistenti.
5. Eseguire `--preview` nel container one-off con configurazione/storage Alpha,
   senza avviare l'app. Presentare il report all'utente; solo dopo OK, `--apply`.
6. Confrontare il risultato con il report: quantità/chiavi, storico, PDF completati,
   duplicati esclusi. Poi riprendere l'avvio e le verifiche del normale deploy soft.
   Se non si prosegue con il recupero, lasciare il job disattivato e annotare che
   riaprire la vecchia app può aggiornare la cache. Non dichiarare recupero concluso.

Esempio di comandi, dal server `/srv/certi_nt/app`, dopo backup e
sostituzione codice. Sostituire i nomi segnaposto con i file di questa esecuzione:

```bash
docker compose --env-file .env -f docker-compose.alpha.yml build backend

# Prerequisito esplicito: due colonne additive, in un'unica transazione.
# Necessario anche se il job DDT rimane disattivato.
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false \
  -v /srv/certi_nt/backup:/audit:ro \
  backend python -m scripts.recover_ddt_alpha \
  --prepare-schema --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql

# Report nuovo: il comando non sovrascrive un file esistente.
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false \
  -v /srv/certi_nt/backup:/audit \
  backend python -m scripts.recover_ddt_alpha \
  --preview --report /audit/ddt_preview_TIMESTAMP.json

# Solo dopo esame/OK sul report, con accessi e writer ancora sospesi.
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false \
  -v /srv/certi_nt/backup:/audit:ro \
  backend python -m scripts.recover_ddt_alpha \
  --apply --report /audit/ddt_preview_TIMESTAMP.json \
  --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql
```

Usare la forma `python -m scripts.recover_ddt_alpha` dalla directory `/app`
del container: l'esecuzione diretta del file non trova il package `app`.
L'avvio con `--help` è stato verificato nel container locale.

Non saltare `--prepare-schema` sulle versioni precedenti: il codice del report
legge anche il nome PDF, assente su Alpha. La preview **non migra automaticamente**
e restituisce `prepare_pdf_filename_schema_before_recovery` se mancano i campi.
La preparazione è ripetibile: i campi e i nomi già presenti restano intatti;
un errore annulla entrambe le aggiunte. Richiede gli stessi lock del recupero
e rifiuta writer concorrenti. Non usare l'avvio normale dell'app per ottenere
questi campi prima del recupero: potrebbe aggiornare la cache storica.

Lo script verifica ambiente Alpha, database `certi_nt`, host Compose `postgres`,
host pubblico e identità del cluster, e richiede il job disabilitato. Il report
scade dopo un'ora. Prima di scrivere rilegge vista eSolver e dati Alpha sotto lock:
se sono cambiati sorgente/cache/certificati/coda/file/codice, richiede nuova
preview e nuova verifica. Non riutilizzare il vecchio report dopo un'applicazione.
Un writer concorrente, sorgente non affidabile o errore annulla l'importazione;
anche la creazione delle tre tabelle DDT (quote, sincronizzazioni, decisioni) è
transazionale. I record ambigui restano
nella vecchia cache, esclusi dall'importazione automatica: non vengono eliminati
né sommati. Le righe correnti vengono aggiornate dalla sorgente corrente, lo
storico già conservato non viene sovrascritto dalla vecchia cache.

Il dump deve essere verificato realmente: il controllo automatico accerta solo
leggibilità/intestazione, non completezza/ripristinabilità. Il ruolo di manutenzione
deve poter leggere `pg_control_system()`; un errore va diagnosticato, non aggirato.
Non esporre report/backup sul web e non inserirli in Git.

#### Attivazione esplicita della raccolta DDT — già eseguita il 01/10

Su Alpha il valore autorizzato è già true, ricontrollato l'11/10. La procedura
seguente resta per un'eventuale prima attivazione su ambiente non preparato:
non disattivare il job nei normali deploy e non sostituire `.env` con l'esempio.

Dal 01/10 il Compose Alpha passa `DDT_SNAPSHOT_ENABLED` al backend, con default
**false**. L'esempio `.env.alpha.example` resta false. Questa preparazione locale
non autorizza né modifica il `.env` Alpha: verificare il valore effettivo prima
di avviare l'app; non sovrascrivere l'intero `.env` con quello di esempio.

Soltanto dopo recupero verificato e OK specifico all'attivazione:

1. Impostare `DDT_SNAPSHOT_ENABLED=true` nel solo `.env` Alpha.
2. Ricreare il backend con `docker compose --env-file .env -f docker-compose.alpha.yml up -d --no-deps backend`.
   Un semplice `restart` non rilegge le variabili del container.
3. Alla prima attivazione Alpha si attendeva il primo ciclo ogni 15 minuti.
   In Beta seguire [la regola delle 18:00](#ddt-e-integrazioni-in-beta).
   Controllare il parametro effettivo, l'ultima esecuzione riuscita, i dati
   conservati e l'avviso di collegamento della pagina. L'avvio del container da
   solo non dimostra che la lettura eSolver sia riuscita.
4. Se il ciclo fallisce, mantenere gli utenti informati e diagnosticare: non
   ripetere l'importazione alla cieca e non dichiarare la sincronizzazione pronta.

Il job conserva anche le quote che escono dalla finestra eSolver. Il recupero
iniziale può però recuperare solo ciò che è effettivamente presente nelle fonti
Alpha controllate: non garantisce dati storici mai acquisiti.

#### Esito audit preparatorio 01/10/2026 (sola lettura, non è un deploy)

- Alpha: `901d491f`, versione `0.1.0.alpha.9.8`; nuove tabelle DDT, campi nome
  PDF e `incoming_loaded_at` ancora assenti. Nessun run AI attivo al controllo.
- Simulazione: 455 quote correnti e 162 storiche recuperabili (55 DDT, 82 OL;
  storico 02/07–30/07). Totale 617, 9 completate e 608 attive; nessun duplicato
  d'identità rilevato. Quattro quote hanno un Word non assegnabile univocamente:
  devono restare in verifica. Sono numeri indicativi da ricalcolare in manutenzione.
- Preservare mapping PostgreSQL `10.10.1.10:5432` e SELECT del ruolo
  `certi_esolver_reader` sulla vista, senza ricreare utenti o password.
- Spazio: circa 3,6 GB liberi; storage 1,2 GB, backup 2,8 GB, database 97 MB,
  cache build Docker circa 3,6 GB. Misurare di nuovo prima dei backup/build.
  Se insufficiente, fermarsi e concordare spazio aggiuntivo o pulizia mirata della
  sola cache build; non eliminare automaticamente backup, immagini di rollback,
  volumi, container di altri servizi o documenti. Non usare `docker system prune`.

Al normale avvio successivo al recupero, il bootstrap completa la colonna/data
Gemba e aggiorna la vista `esolver_export.certi_certificati_pdf` aggiungendo in
coda `NomeFilePdf`. Verificare le colonne precedenti, i permessi read-only,
download PDF e nomi personalizzati, senza rinominare retroattivamente i file.
Le due colonne PDF sono additive e vanno conservate nel rollback del solo codice.

Collaudo locale della preparazione (01/10): **508 test backend superati, nessuno
saltato**, inclusi i test PostgreSQL su un contenitore dedicato senza volumi
applicativi. Provati schema precedente senza colonne PDF/tabelle DDT,
preparazione ripetibile, conservazione di certificati/versioni/cache, recupero
successivo, rollback delle colonne e rifiuto dei writer concorrenti. Verificati
anche `--help`, protezioni manutenzione/backup e Compose con flag assente/false
e true esplicito. Nessuna chiamata AI o modifica ai dati Alpha; frontend invariato.
Il collaudo non sostituisce preview, backup e verifiche nella futura manutenzione.

### Correzione Word per DDT successivi e recupero Alpha (piano 08/10/2026)

**Prerequisito aggiunto 09/10 — tracciabilità standard Word:** se il pacchetto
include questa correzione, dopo backup/build e PRIMA delle preview/recuperi
che leggono i certificati, applicare la preparazione dedicata descritta nella
sezione «Cambio standard e Word (09/10/2026)» sotto. Non avviare l'app per
ottenere indirettamente la migrazione e non riutilizzare report precedenti.

**Precedenza operativa aggiunta il 08/10:** se il pacchetto include l'archiviazione
per avvio, eseguire PRIMA schema/preview/archiviazione della sezione seguente
«Perimetro operativo e storico persistente». Solo dopo creare una NUOVA preview
Word. Non usare un report Word calcolato prima dell'archiviazione. L'aggiunta
della tabella archivio è necessaria anche se si rinvia l'archiviazione dei dati.

**Stato attuale:** installata/applicata il 09/10, con 23 riusi verificati e worker
attivo. Le evidenze del 08/10 sotto spiegano il problema precedente. Non ripetere
il recupero a ogni deploy: per un nuovo recupero servono richiesta esplicita,
pacchetto verificato e nuova preview/OK sui dati Alpha.
Comando dedicato: `backend/scripts/recover_ddt_words_alpha.py`, report versione 1.
Verificati `--help`, pianificazione/applicazione ripetibile e lock su PostgreSQL
locale isolato. I comandi operativi sotto andranno eseguiti solo in manutenzione.
Verifica finale locale: 535 test backend superati senza salti, build frontend e
controllo visivo con API simulate superati; dettagli nel documento di audit.
`recover_ddt_alpha.py` recupera gli snapshot DDT, NON ripara questo problema:
non ripetere l'importazione iniziale del 01/10 per correggere i Word.

#### Regola concordata e limiti

- Il Word gia preparato per OL/lavorazione resta la base utilizzabile quando
  arrivano altre spedizioni, anche mesi dopo. Non si conosce a priori il numero
  di DDT di un OL; nessun limite di 60 giorni nella ricerca della base Word o
  nel recupero delle quote gia conservate. Questo non recupera dati mai acquisiti.
- Ogni quota DDT ricevuta mantiene la propria identita completa (documento,
  riga, OL, CodF3 e riferimenti previsti dal modello), non il solo numero DDT.
  Si predispone automaticamente il suo Word con dati della sua spedizione,
  riutilizzando la base compatibile senza chiedere un nuovo "Genera Word Raw".
  Il riuso della base non significa associare una stessa istanza certificato
  a piu quote, ne modificare un file condiviso in-place.
- L'utente completa il PDF della singola quota. Un PDF pronto chiude quella
  quota, non definitivamente l'OL. Un DDT successivo apre solo il nuovo lavoro.
- Messaggi concordati: "Word pronto - in attesa di DDT", "PDF da preparare",
  "PDF pronto". Riepilogo OL: "PDF pronti per tutti i DDT ricevuti" oppure
  "PDF da completare per DDT ricevuti". Mancanza Word, dati incompleti o
  ambiguita devono avere una spiegazione specifica; non dichiarare la quota
  pronta se altri blocchi esistenti impediscono la certificazione.
- Non modificare Incoming, match, standard confermati, conformita, esclusioni
  manuali, scadenze, numerazione, PDF chiusi o modalita di invio eSolver.
  Non introdurre la diversa ereditarieta tra lavorazioni proposta (ma non
  approvata qui) in `docs/modules/quarta_taglio_word_inheritance_rules.md`.

#### Evidenze storiche e requisiti da conservare (08/10, prima della correzione)

Aggiornamento audit messaggi 08/10: OL2026000998 ha il PDF chiuso per il DDT
2229 (380 pezzi), non per il successivo 2386 (1701 pezzi, quota 635 senza
record). L'audit esteso ha trovato 18 quote riutilizzabili, incluse le 8 gia
note: rifare sempre la preview, non usare questo numero come vincolo.
La correzione messaggi locale non cambia l'automatismo: nessuna nuova azione
manuale di collegamento Word. Al controllo dopo recupero verificare che la
quota 635 mostri il Word associato/PDF da preparare e che il certificato 17
rimanga PDF chiuso. Non mostrare "in corso" o "restano i controlli" per una
semplice disponibilita della base Word. Riserva qualita separata dallo stato
documento. Nessuna nuova migrazione per gli indicatori di presentazione.

Nuove azioni coda sviluppate in locale (08/10): targhetta `Requisiti cliente`
sotto il cliente e pulsante `Genera PDF` al posto dello stato Word pronto,
con conferma nella stessa pagina. Distribuire frontend e backend insieme;
nessuna migrazione DB aggiuntiva. Il pulsante richiede il Word della quota
esatta: NON sostituisce il recupero e l'attivazione del riuso descritti sotto.
Verificare dopo il recupero requisiti per CodF3, permessi e disponibilita
azione sulla quota corretta; non chiudere un PDF reale per semplice smoke test.
In caso di piu schede requisiti della stessa famiglia, senza codice esatto,
la UI segnala le alternative invece di sceglierne arbitrariamente una.
Dettagli e collaudo: `docs/tasks/ddt_word_reuse_20261008.md`.

Audit Alpha del 08/10 sul codice installato
`3951822fa3790bd7e1b1b6ced33d384a2fb5edd1`, confrontato con il codice locale:

- OL2026000997: certificato 16, DDT 2354-29/09/2026, 3000 pezzi, Word e PDF
  chiuso; certificato 148, DDT 2397-05/10/2026, 1398 pezzi, stessa lavorazione
  ma Word assente. Il backup Alpha del 01/10 prova che il Word era gia stato
  preparato il 28/07 senza DDT. Non occorre un secondo lavoro manuale Raw.
- Rilevate 8 righe candidate su 7 OL. Successiva verifica della nuova funzione
  di pianificazione sui dati/file Alpha, in processo temporaneo con transazione
  read-only e senza installazioni: tutte e 8 risultano riutilizzabili. Non e la
  preview ufficiale del deploy: ricalcolare ciascuna riga al prossimo deploy,
  incluse quote senza record certificato. Dettagli in
  `docs/tasks/ddt_word_reuse_20261008.md`.
- In `backend/app/modules/quarta_taglio/service.py`, la ricerca della fonte
  (`_previous_word_certificate_for_inheritance`) esclude lo stesso numero di
  certificato, anche quando appartiene alla stessa lavorazione su un altro DDT.
  La selezione del record recente/aperto puo nascondere il Word gia esistente.
- Il Registro filtra i record senza Word e il suo refresh non riprende gli OL
  con sole righe visibili gia chiuse. La propagazione del Word e esclusa nel
  contesto DDT puntuale. Non rimuovere per questo le protezioni sull'identita
  della quota o sulla scrittura separata dei file.
- Il job in `backend/app/modules/quarta_taglio/scheduler.py` raccoglie DDT e
  aggiorna Quarta, ma non garantisce la preparazione automatica dei Word per
  tutte le nuove quote nella versione Alpha installata. La correzione copre anche l'arrivo senza pagine
  aperte e il successivo completamento dei dati mancanti, non solo il pulsante.

La versione locale aggiunge `DDT_WORD_REUSE_ENABLED` (default **false** anche nel
Compose Alpha). Non modifica lo schema DB; usa record/campi esistenti e distingue
il Word riutilizzato con `word_source=ddt_reused`. Il worker opera ogni 15 minuti
sulle quote conservate, senza limite temporale, ed e attivabile separatamente dal
job snapshot. Non aggiungere `true` implicitamente al `.env` server. Con flag false
le aperture generiche non recuperano indirettamente le quote persistenti.

Prerequisiti bloccanti da dimostrare in locale:

1. Nuovo DDT dopo Word, dopo PDF chiuso e dopo mesi; piu DDT contemporanei;
   Word iniziale senza DDT; storico non piu presente nella vista eSolver.
2. Ripetizione e concorrenza tra job/pagina: nessuna duplicazione, stesso risultato
   a parita di dati; nessun recupero massivo al bootstrap prima dell'OK sul report.
3. Distinzione tra riuso della stessa lavorazione e regole preesistenti per altre
   lavorazioni. Stesso OL/numero non basta: verificare CodF3, CDQ/colate e
   compatibilita tecnica. Fonti multiple discordanti richiedono verifica.
4. Word manuali, controlli dinamici mancanti, seconde pagine e allegati PDF:
   conservare i contenuti; non dichiarare automaticamente aggiornato un Word
   che non permette di sostituire tutti i dati della spedizione necessari.
5. File mancanti/corrotti, errore di scrittura/commit e riavvio: nessun record che
   dichiari un file pronto inesistente; nessuna alterazione della fonte o dei
   certificati chiusi. Il rollback SQL da solo NON annulla le scritture su disco.
6. Test PostgreSQL di lock/transazioni, Registro/coda/sidebar, filtri, pulsanti,
   dati nel Word, PDF ed export. PDF chiusi, nomi, token e versioni preesistenti
   devono restare invariati. Verificare anche la UI con il percorso browser locale.

#### Procedura condizionata per un nuovo recupero Word autorizzato

Il recupero del 09/10 è concluso. Seguire questa procedura soltanto se un nuovo
audit dimostra la necessità di un altro recupero e l'utente lo autorizza;
non rieseguire i report del 09/10 e non disattivare il riuso ordinario già attivo.

1. **Prima del fermo:** audit Alpha in sola lettura, stato spazio e stima di
   backup/build/nuovi Word; riferire all'utente. Inventariare tutte le quote
   conservate e le fonti Word, senza una finestra temporale arbitraria. Non usare
   apertura del dettaglio OL/download Word come audit read-only: alcuni percorsi
   attuali scrivono dati o file anche su GET. Nessuna pulizia implicita.
2. **Manutenzione concordata:** verificare run AI e generazioni Word/PDF conclusi;
   sospendere accessi e writer, inclusi job, fermando backend/frontend. Lasciare
   PostgreSQL e gli altri stack attivi. Salvare e verificare backup coerenti DB,
   storage e app/configurazione della stessa manutenzione; conservare le immagini
   di rollback. Registrare impronte di record/versioni e file dei PDF chiusi,
   Word sorgenti, allegati e risultato export prima di intervenire.
3. **Installazione senza avvio automatico:** seguire pacchetto/SOURCE_COMMIT/hash
   del normale deploy, preservare `.env`, mapping, ruoli e dati. Costruire le
   immagini ma sospendere il normale `up -d --build`. Il nuovo codice non deve
   recuperare lo storico in bootstrap. Se emergono migrazioni, documentarle e
   collaudarle separatamente prima: non assumere che siano gia disponibili.
   Per il pacchetto del 09/10 preparare prima `word_standard_snapshot` e baseline
   con `prepare_word_standard` (include anche la colonna allungamento 7003),
   poi preview/creazione dei nuovi standard 7003 secondo la sezione dedicata,
   quindi schema/preview/OK dell'archivio DDT. Vedere
   «Cambio standard e Word (09/10/2026)»: nessuna preview Word prima di tali passi.
4. **Preview dedicata:** container one-off con DB/storage Alpha e scheduler non
   avviato; transazione PostgreSQL read-only e storage montato in sola lettura,
   senza importare il bootstrap applicativo. Scrivere soltanto il report privato
   in backup. Mostrare per quota: identita, record di destinazione esistente o da
   creare, fonte Word, motivo di compatibilita, dati DDT da inserire, azione ed
   eventuale esclusione dal recupero. Includere fingerprint di codice/dati/fonti
   e confronti di conteggio; distinguere sicure, gia corrette e da verificare.
   Nessun dato, documento o collegamento viene copiato dallo sviluppo locale.
5. **OK esplicito sul report:** il deploy non autorizza il recupero. Se rinviato,
   la riapertura richiede un percorso collaudato che non applichi lo storico
   indirettamente tramite job o pagine. Se tale separazione non e disponibile,
   fermarsi e concordare rinvio/rollback: non riaprire contando sulla sola preview.
6. **Applicazione controllata:** writer ancora fermi, sole quote approvate;
   rivalidare sotto lock sorgenti, destinazioni e codice. Report superato o dati
   cambiati richiedono nuova preview/OK. Riutilizzare la riga corretta se esiste;
   creare solo quella mancante con identita certa. Scrivere nuovi file per le
   destinazioni, mai sovrascrivere la fonte. Proteggere insieme transazione e file
   con gestione degli errori e registro preciso delle modifiche. Non chiudere
   PDF, rinumerare, riaprire certificati o sostituire Word gia presenti.
7. **Verifica prima della riapertura:** confrontare esito e report, impronte dei
   documenti protetti e risultato export (non deve crescere per il solo recupero
   Word). Seconda preview senza ulteriori modifiche sulle quote recuperate.
   Per OL997: riga 2354 e PDF intatti; riga 2397 con Word aggiornato e PDF ancora
   da preparare. Non usare generazione PDF reale su Alpha come test.
8. **Riapertura e sorveglianza:** riprendere avvio/controlli generali sotto,
   conservando configurazione e [cadenza DDT in vigore](#ddt-e-integrazioni-in-beta).
   Distinguere il riuso Word locale dalla raccolta eSolver. Verificare i cicli
   effettivamente avvenuti, nessuna duplicazione o riscrittura, Registro,
   coda e messaggi. Il caso di nuovo DDT a distanza di mesi si prova in locale:
   non inserire spedizioni fittizie su Alpha. Alla prossima spedizione reale
   controllare la preparazione automatica. Annotare separatamente deploy, quote
   recuperate, escluse con motivo e controlli ancora da osservare.

Comandi da `/srv/certi_nt/app` dopo fermo writer, backup verificati e installazione
del pacchetto. Sostituire `TIMESTAMP` con i nomi di questa manutenzione. Non
modificano le impostazioni persistenti del `.env`: i due flag false valgono solo
nel container one-off, che non avvia job o bootstrap.

```bash
docker compose --env-file .env -f docker-compose.alpha.yml build backend frontend

docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/data/storage:/app/storage:ro \
  -v /srv/certi_nt/backup:/audit \
  backend python -m scripts.recover_ddt_words_alpha \
  --preview --report /audit/word_ddt_preview_TIMESTAMP.json

# Solo dopo esame e OK esplicito sul report, writer ancora fermi.
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/backup:/audit \
  backend python -m scripts.recover_ddt_words_alpha \
  --apply --report /audit/word_ddt_preview_TIMESTAMP.json \
  --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql \
  --storage-backup /audit/storage_before_alpha_TIMESTAMP.tgz
```

La preview e PostgreSQL read-only e non interroga eSolver: usa esclusivamente i
dati Alpha gia conservati e i file Alpha. Il report scade dopo un'ora, identifica
cluster/configurazione/codice e impronte DB/file, e non si puo riutilizzare se i
dati sono cambiati. Nessuna password e inclusa nel report. Il recupero rifiuta
writer attivi tramite lock NOWAIT; non li interrompe.

Il file `word_ddt_preview_TIMESTAMP.applied.json` registra destinazioni/fonti e
nuovi file con stato `pending_commit` prima del commit. Per confermare l'esito
servono output `committed`, controlli DB/file e nuova preview: il solo journal
non prova il commit. In caso di esito incerto conservare i file creati e verificare
prima di rimuoverli; un rollback DB non annulla il filesystem. I backup devono
essere verificati/ripristinabili: il comando controlla soltanto leggibilita e
intestazione del dump e presenza dell'archivio storage.

**Prima attivazione storica, già conclusa.** Non disattivare il riuso operativo
perché un nuovo recupero mirato è stato rinviato. La sequenza originaria era:
solo dopo recupero verificato e OK all'automatismo impostare nel `.env` server
`DDT_WORD_REUSE_ENABLED=true`; conservare il valore preesistente di
`DDT_SNAPSHOT_ENABLED`. Ricreare il backend, non limitarsi a `restart`, e
verificare il primo ciclo e il log `ddt_word_reuse`. Se si rinvia il recupero,
lasciare false e dichiarare che i Word mancanti non sono stati recuperati.
Non esporre report/journal/backup via web o Git. Nessun PDF viene chiuso o inviato
dal recupero: l'utente completa i PDF delle nuove quote.

#### Fallimento e rollback specifici

Prima dell'applicazione e possibile il rollback del solo codice se schema e dati
sono compatibili. Dopo il recupero Word, il rollback codice NON annulla le nuove
associazioni o i nuovi file: usare il registro modifiche e un piano verificato
DB + storage. Conservare anche lo stato del fallimento. Ripristino dati e rimozione
file richiedono decisione esplicita; non cancellare file condivisi o sorgenti.
Se gli utenti hanno ripreso a lavorare, non ripristinare integralmente il vecchio
dump: perderebbe i lavori successivi. Fermarsi, fare un nuovo backup e pianificare
una correzione mirata. Non dichiarare recupero riuscito se rimangono errori non
spiegati; i casi ambigui restano visibili senza associazioni forzate.

### Perimetro operativo e storico persistente (08/10/2026)

**Applicato su Alpha il 09/10 con approvazione specifica.** Questa sezione non
autorizza nuove archiviazioni. Soglia applicata: **01/10/2026 incluso**, mantenendo anche
il lavoro precedente avviato/parziale; Beta significa uso reale in produzione,
con data ufficiale ancora da definire. Riferimento decisioni:
`docs/tasks/beta_transition_plan.md`, ultima sottosezione del punto 7.

Collaudo locale completato il 08/10: 582 test backend superati (PostgreSQL incluso),
build/UI verificate; archiviazione locale 660 quote, 221 attive e 1 completata,
con dati delle altre 43 tabelle e 45 file Word/PDF invariati. Non usare questi
numeri o i report locali come input Alpha. Verbale e limiti:
`docs/tasks/ddt_archive_history_20261008.md`.

#### Cosa cambia e cosa non cambia

- Nuova tabella additiva `quarta_taglio_ddt_archive_events`: eventi di archivio,
  ripristino e riapertura per cambiamenti, con autore, motivo, soglia, fatti
  sorgente e identificativo del report. Non cancellare le quote né usare
  `source_present=false` come archiviazione.
- Nessuna archiviazione automatica all'avvio del backend. La soglia è applicata
  esclusivamente attraverso una preview approvata: non diventa una finestra
  mobile e non nasconde nuovi DDT arrivati con data precedente.
- Restano protetti tutti i certificati (anche record incompleti), Word/PDF,
  allegati, selezioni standard/materiale/articolo, decisioni manuali e lavoro
  Incoming individuato, anche incompleto/in elaborazione o ambiguo. Si protegge
  tutto il documento DDT se una sua quota è protetta. Nessun abbinamento forzato.
- La lettura di Certificazione combina in memoria cache corrente e DDT conservati
  operativi, senza reimportarli nella cache o duplicarli. Il job Word esclude
  l'archivio e continua a usare lo storico operativo oltre la finestra eSolver.
- Coda, badge, progressi OL e accesso diretto alla quota rispettano l'archivio.
  Vista `Archiviati per avvio` e `Ripristina DDT` per admin IT/Qualità consentono
  il recupero dell'intero documento. Nuovi dati/lavoro rendono subito disponibile
  la quota; il successivo snapshot registra l'evento di riapertura.
- Registro e PDF già prodotti rimangono consultabili. Non chiudere PDF, inviarli,
  rinumerare o cancellare file come conseguenza di questo recupero.
- Il vecchio comando di primo recupero snapshot resta distinto: il suo report
  è ora versione **3**, include gli eventi archivio e, su database legacy, crea
  anche la tabella archivio nella stessa transazione. Non ripeterlo per questo
  aggiornamento: su Alpha il primo recupero è già stato eseguito il 01/10.

#### Ordine obbligatorio per una nuova archiviazione autorizzata

La tabella e l'archiviazione iniziale esistono già su Alpha. In un normale deploy
preservarle; non ripetere la soglia del 01/10 sul lavoro arrivato successivamente.
I comandi sotto documentano la procedura protetta, non un'attività ancora pendente.

1. Audit in sola lettura, spazio disponibile riferito all'utente, run AI/Word/PDF
   conclusi e finestra concordata. Nessuna pulizia automatica dello spazio.
2. Fermare writer/accessi e backend/frontend come nella procedura generale;
   PostgreSQL resta attivo. Backup verificati DB, storage, app/configurazione.
   Salvare conteggi e impronte certificati/versioni/file/export prima delle scritture.
3. Installare pacchetto verificato e costruire le immagini, **senza avviare l'app**.
   Preservare `.env`, mapping PostgreSQL, utenti e permessi eSolver. Nei container
   di manutenzione disattivare entrambi i job con gli override sotto.
4. Se il pacchetto include la correzione standard del 09/10, eseguire PRIMA
   `prepare_word_standard` come nella sezione dedicata (colonne e baseline),
   quindi la sezione «7003 T6: A e A50mm» prima delle preview dati.
   Preparare poi SOLO la tabella archivio con `archive_ddt --prepare-schema` (idempotente).
   Niente bootstrap, chiamate remote, copie dal locale o archiviazione implicita.
5. `--preview` sul DB Alpha: report privato, transazione read-only, identità cluster
   e configurazione Alpha; ogni quota ha azione/protezioni/fatti sorgente. Mostrare
   il report all'utente. La stima del 08/10 è 538 quote archiviabili e 140 mantenute
   (122 attive, 17 completate, 1 esclusa); NON imporre questi numeri se i dati cambiano.
6. Dopo OK specifico, `--apply` sotto lock NOWAIT su tutti gli input. Un report
   scaduto (>1 ora), modificato, di altro DB/cutoff/codice o con dati cambiati viene
   respinto. Operazione atomica, nessuna scrittura documentale. Il journal
   `.applied.json` viene scritto `pending_commit`; verificare output `committed`
   e dati effettivi, non usare il solo journal come prova.
7. Verificare archivio, badge e protezioni; nuova preview deve proporre zero nuove
   archiviazioni. **Ora** fare la preview Word della sezione precedente: il planner
   deve saltare gli archiviati. Audit 08/10: 18 riusi Word su 11 DDT/16 OL e 20
   documenti già presenti preservati, da ricalcolare. Approvazione/applicazione
   Word rimangono separate dall'archiviazione.
8. Confrontare impronte PDF/Word sorgenti/export e integrità delle associazioni.
   Solo poi riprendere l'avvio e gli automatismi autorizzati. Dopo il primo ciclo
   eSolver verificare che le quote archiviate invariate non siano ricomparse e
   che i nuovi arrivi siano visibili. Non simulare spedizioni modificando Alpha.

Comandi Alpha, da `/srv/certi_nt/app`, DOPO backup/manutenzione/installazione:

```bash
# TIMESTAMP indica i file della manutenzione corrente, non quelli di un vecchio deploy.
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/backup:/audit:ro \
  backend python -m scripts.archive_ddt --environment alpha --cutoff 2026-10-01 \
  --prepare-schema --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql

docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/data/storage:/app/storage:ro -v /srv/certi_nt/backup:/audit \
  backend python -m scripts.archive_ddt --environment alpha --cutoff 2026-10-01 \
  --preview --report /audit/ddt_archive_TIMESTAMP.json

# SOLO dopo esame e approvazione del nuovo report Alpha.
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/data/storage:/app/storage:ro -v /srv/certi_nt/backup:/audit \
  backend python -m scripts.archive_ddt --environment alpha --cutoff 2026-10-01 \
  --apply --report /audit/ddt_archive_TIMESTAMP.json --actor 'Manutenzione autorizzata' \
  --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql
```

Il comando locale usa `--environment local` e rifiuta ambienti non development;
Alpha usa `--environment alpha` e verifica cluster/configurazione. Non copiare
mai il report locale, gli ID, il database o gli eventi archivio sul server.
I report sono nuovi file, non sovrascrivibili, e non vanno in Git o sul web.

#### Rollback e punti da non saltare

- Prima di applicare, un problema schema/report va diagnosticato lasciando gli
  utenti protetti. L'aggiunta della tabella non elimina o converte dati esistenti.
- Per annullare una scelta operativa usare il ripristino tracciato, non DELETE
  degli eventi. Per un ripristino massivo preparare un piano dedicato e ottenere
  OK. Non ripristinare un vecchio dump sopra il lavoro nuovo degli utenti.
- **Il vecchio codice ignora l'archivio.** Un rollback del solo codice lascia
  gli eventi intatti ma può mostrare/lavorare di nuovo tutte le quote: mantenere
  il worker Word disattivato e concordare la riapertura. Non descriverlo come
  rollback operativo trasparente. Dopo riuso Word valgono inoltre i vincoli
  DB/storage della sezione precedente.
- La conservazione vale per DDT effettivamente acquisiti; non garantisce recupero
  di righe mai esposte da eSolver o mai lette. Nessun limite di 60 giorni è
  introdotto nel collegamento dei DDT operativi.

### Separazione obbligatoria della futura linea nuovi fornitori

Il futuro laboratorio per configurare nuovi fornitori non esiste ancora e non deve essere presente su Alpha durante il suo sviluppo.

Regola corrente:

```text
main                         → unica fonte autorizzata per i deploy Alpha
feature/supplier-lab         → futuro branch di sviluppo esclusivamente locale
```

Il nome `feature/supplier-lab` è riservato al futuro ramo: il branch non è ancora stato creato.

Durante lo sviluppo della linea generale:

- il codice Lab resta nel branch dedicato;
- il branch Lab non viene unito in `main`;
- il pacchetto `alpha-produzione` continua a essere generato esclusivamente da `origin/main`;
- route, API, tabelle, flag e storage Lab non devono essere installati su Alpha;
- i Markdown di analisi possono essere presenti in `main`: documentano il lavoro futuro ma non abilitano alcuna funzione;
- nessun controllo deve essere rimosso con la motivazione che la pagina sarebbe comunque nascosta agli utenti.

Quando il laboratorio sarà completo in locale serviranno, nell'ordine:

1. audit conclusivo e test di isolamento;
2. nuovo `procedi` esplicito dell'utente;
3. merge intenzionale del branch in `main`;
4. modifica intenzionale dei controlli di esclusione riportati in questo documento;
5. nuovo pacchetto e deploy Alpha;
6. laboratorio visibile solamente ad Admin IT e motore produttivo ancora disabilitato.

L'installazione futura del Lab su Alpha non autorizzerà automaticamente il suo utilizzo in Incoming. L'attivazione produttiva richiederà un'altra decisione separata.

## Percorsi

Da qui riprendono i dettagli operativi della [sequenza Beta](#sequenza-per-ogni-deploy-beta).
Le denominazioni Alpha identificano l'infrastruttura ereditata. Esempi
datati, tag, percorsi locali e nomi dei backup non sono valori da riusare.

Sviluppo locale:

- repo app: `C:\Users\sireb\VScodeProjects\certi_nt`
- repo deploy: `C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy`
- cartella alpha deploy: `deploy_repo\certi_nt_deploy\alpha-produzione`

Server:

- app: `/srv/certi_nt/app`
- dati persistenti: `/srv/certi_nt/data`
- database: `/srv/certi_nt/data/postgres`
- storage documenti: `/srv/certi_nt/data/storage`
- backup: `/srv/certi_nt/backup`

## Parametri infrastrutturali Alpha verificati

Informazioni confermate da IT:

- DNS: `certi-test.forgialluminio.it` → `10.10.1.10`;
- frontend Alpha pubblicato localmente sulla porta host `8080`;
- backend Alpha pubblicato localmente sulla porta host `8001`;
- il 28 luglio 2026 PostgreSQL risultava disponibile soltanto nella rete Docker interna;
- il compose Alpha ora prevede un mapping host persistente e configurabile tramite `.env`;
- Nginx esistente instrada l'host `certi-test.forgialluminio.it` al frontend;
- Nginx instrada `certi-test.forgialluminio.it/api` al backend;
- pubblicazione applicativa attuale in HTTP, senza HTTPS;
- backup della VM ogni quattro ore, dalle 07:00 alle 19:00.

Parametri Nginx confermati da IT:

```nginx
client_max_body_size 200m;
proxy_connect_timeout 300s;
proxy_send_timeout 300s;
proxy_read_timeout 300s;
```

Queste impostazioni appartengono alla configurazione server gestita da IT e devono restare
intatte durante un deploy soft.

### Mapping PostgreSQL persistente

Il mapping della porta PostgreSQL fa parte di `docker-compose.alpha.yml` e usa:

```dotenv
POSTGRES_BIND_HOST=127.0.0.1
POSTGRES_HOST_PORT=5432
```

Con `127.0.0.1` PostgreSQL è raggiungibile soltanto dal server Alpha. È l'impostazione sicura
da usare finché IT non ha verificato firewall, IP sorgente e utenti read-only.

Per rendere disponibile la vista a eSolver/Nemesi, dopo la conferma di Matteo:

```dotenv
POSTGRES_BIND_HOST=10.10.1.10
POSTGRES_HOST_PORT=5432
```

Il collegamento diventa:

```text
10.10.1.10:5432 -> container postgres:5432
```

Questi valori stanno nel `.env` del server, che il deploy soft preserva. Non aggiungere il
mapping manualmente al compose presente soltanto sul server: il file viene sostituito dal
pacchetto e la modifica andrebbe persa al deploy successivo.

Non impostare `POSTGRES_BIND_HOST=0.0.0.0`. Prima di usare `10.10.1.10` devono essere
confermati:

- firewall TCP `5432` limitato agli IP di Nemesi/eSolver e Quarta;
- ruoli PostgreSQL dedicati in sola lettura;
- assenza di accesso alle tabelle applicative;
- modalità SSL concordata con IT.

SSH dal PC locale, usando PowerShell:

```powershell
ssh -i "$env:USERPROFILE\.ssh\certi_nt_admcerti01_ed25519" admcerti01@certi-test.forgialluminio.it
```

La chiave da usare qui e la chiave privata locale `certi_nt_admcerti01_ed25519`, non il file `.pub`.

Non inserire password SSH in questo documento, nel repository o nei pacchetti di deploy.
L'accesso deve usare la chiave locale oppure un secret gestito fuori dal repository.

Se PowerShell crea problemi di quoting con comandi lunghi, usare anche la forma con path esplicito:

```powershell
ssh -i C:\Users\sireb\.ssh\certi_nt_admcerti01_ed25519 admcerti01@certi-test.forgialluminio.it
```

## Flusso corretto

Prerequisito prima delle operazioni server: audit spazio e domanda esplicita
sulla pulizia secondo il punto di ingresso. Il flusso non autorizza cancellazioni.

1. Sviluppo e test in locale sul ramo corretto.
2. Verifica che il deploy corrente provenga da `main` e non dal futuro branch Lab.
3. Verifica che il commit `main` non contenga il modulo Lab non ancora autorizzato.
4. Verifica del commit pubblicato nel repo app (commit/push solo se autorizzati).
5. Registrazione del commit app esatto in `alpha-produzione/SOURCE_COMMIT`.
6. Rigenerazione completa di `alpha-produzione` dal commit app, senza copie parziali e senza file non tracciati.
7. Dopo verifica del contenuto e commit locale autorizzato nel repository di distribuzione, confronto integrale tra i due commit.
8. Verifica che backend, footer e bundle frontend riportino la stessa versione.
9. Test del contenuto del pacchetto deploy.
10. Solo dopo confronto e collaudo del commit locale di distribuzione, creare un nuovo tag autorizzato.
11. Creare e verificare il TAR dal tag, pubblicare commit e tag autorizzati e verificarne la corrispondenza sul remoto.
12. Con spazio verificato, copiare il TAR in `/srv/certi_nt/backup` senza sovrascrivere file e confrontare gli hash.
13. Nuovo controllo di spazio e attività, fermo autorizzato dei soli servizi applicativi, backup app/configurazione, DB e storage con prova di ripristino isolata.
14. Sostituzione soft del codice, preservando `.env`, database e storage.
15. Verifica dei parametri PostgreSQL preservati nel `.env`.
16. Preparazioni database e preview/recuperi approvati, poi avvio separato di backend/frontend.
17. Verifica del contenuto, delle versioni, dell'assenza del Lab non autorizzato e del mapping PostgreSQL realmente installati.
18. Controlli finali e [verbale condiviso](registro_beta.md#chiusura-obbligatoria-di-ogni-deploy).

## Prima di aggiornare

Controllare che il server sia sano:

```bash
cd /srv/certi_nt/app
docker compose --env-file .env -f docker-compose.alpha.yml ps
test -f .env
test -d /srv/certi_nt/data/postgres
test -d /srv/certi_nt/data/storage
grep -E '^POSTGRES_(BIND_HOST|HOST_PORT)=' .env || true
```

Non procedere se:

- manca `.env`;
- PostgreSQL non e attivo o non e healthy;
- mancano le cartelle `data/postgres` o `data/storage`;
- l'app e in mezzo a un caricamento importante.

### Spazio server: controllo obbligatorio a ogni deploy

Prima di **ogni** deploy Beta, misurare e riferire all'utente spazio totale,
occupato e libero, insieme alle dimensioni di backup, storage, database e Docker.
Stimare anche lo spazio richiesto dai nuovi backup e dalle build. Comunicare il
risultato **prima** di iniziare la parte che consuma spazio; decidere con l'utente
se fare una pulizia e quali elementi specifici includere. Una pulizia non e una
conseguenza automatica del deploy. Se lo spazio non basta, fermarsi e concordare
come procedere.

**Confronto obbligatorio prima del deploy:** «Lo spazio libero è ... sulla root
e ... sul disco dati; backup e build richiedono circa ... più un margine
operativo. Propongo [nessuna pulizia / elenco preciso dei target e copie
verificate].» Se viene proposta una rimozione, chiedere «Autorizzi questi
target, oppure li conserviamo e concordiamo un'altra soluzione?» Adattare
importi e lista al nuovo inventario: non riproporre file già rimossi come recuperabili.
Registrare risposta e perimetro; senza OK specifico nessuna pulizia. Se l'utente
non vuole pulire e lo spazio non basta, non iniziare il deploy.

#### Aggiornamento spazio e ritorno backup 19/10 — assetto da riconfermare

IT ha reso disponibili circa 105,09 GB di filesystem dati, distinto dalla root
da 24,63 GB. Sono sul nuovo disco `/srv/certi_nt/data` e `/srv/certi_nt/backup`
(bind da `/srv/certi/certi_nt/data` e `/srv/certi/certi_nt/backup`, persistenti
in fstab al controllo). `/srv/certi_nt/app`, immagini e cache Docker restano
sulla root. Prima del deploy: **8,72 GB disponibili root e 92,83 GB dati/backup**.
Non sommare le stime Docker a `df`; distinguere byte/GB/GiB e riserva ext4.
Ricontrollare i mount reali, anche dei container: non dare per scontato che un
disco aggiunto sia utilizzato dall'app o dalle build.

Per il deploy 19/10 non è servita pulizia server. L'utente ha autorizzato il
ritorno dei backup privati dal PC e la liberazione delle copie locali dopo
verifica. Destinazione privata **`/srv/certi_nt/backup/returned_pc_20261019`**:
tre `app_before` di luglio e app/SQL/storage/manifest del backup 18/10.
Lo storage storico `storage_before_hard_reset_20260715_080925.tgz` era già
presente sul nuovo disco: hash e contenuto riconfermati, non duplicato.
Directory private 700, archivi restituiti 600, mai serviti via web o Git.

Con SHA-256 identici, gzip/tar interamente leggibili e nuovo backup completo
19/10 verificato anche sul PC, rimosse **solo sette copie locali**,
2.966.364.544 byte (circa 2,97 GB). Nessun archivio storico unico scartato:
le copie server sono conservate; manifest/log locali restano disponibili.
Il nuovo backup esterno `backups/alpha_deploy_20261019_184500` resta sul PC
oltre che in `/srv/certi_nt/backup/alpha_deploy_20261019_184500` sul server.
App/DB/storage del nuovo backup occupano 1.643.419.167 byte: il guadagno netto
dei soli archivi sul PC è quindi circa **1,32 GB**, non 2,97 GB.
Dettagli e prove nel [verbale 19/10](alpha10_3_preflight_20261019.md).

Questa decisione aggiorna la conservazione PC del 18/10 sotto: i vecchi percorsi
PC non contengono più gli archivi rimossi e non vanno citati come copie ancora
esistenti. Per un ripristino storico usare i percorsi server verificati e il
manifest di ritorno. I backup sullo stesso server NON sostituiscono la copia
esterna recente. Non cancellare automaticamente quest'ultima ai prossimi deploy:
nuova verifica di copertura, restore, copie residue e OK sui file precisi.
Nessuna autorizzazione qui a eliminare altri backup, vecchie directory storage,
swap, immagini, dipendenze o cache. Resta obbligatorio l'audit spazio e la
decisione dell'utente sulle eventuali pulizie a ogni deploy.

#### Aggiornamento spazio 18/10 — storico, superato dall'assetto 19/10

Per la successiva richiesta di recupero storico e un deploy con backup fuori
dal disco root vedere il [piano a basso consumo](alpha_low_space_plan_20261018.md).
È una variante condizionata: non elimina backup, prove di ripristino, lock,
preview C/D o mitigazioni del runbook. La soglia generale 4–5 GB è prudenziale
per backup locali sul server, non un requisito assoluto se i backup completi
vengono trasferiti e verificati esternamente prima delle scritture.

Con OK esplicito dell'utente sono stati rimossi esclusivamente i tre pacchetti
Alpha 9.4, 9.5 e 9.5.1 elencati nell'audit 11/10. Prima della rimozione:
SHA-256 server/PC identici, file regolari senza symlink/hard link aggiuntivi,
nessun mount container o uso rilevato da fuser. Le copie PC restano in
`deploy_repo/certi_nt_deploy`, non tracciate in Git e recuperabili per ritrasferimento.
Recupero fisico: 801.857.536 byte; liberi dopo: 1.332.776.960 byte.
Non riproporre questi tre file server come ancora recuperabili.

Cache Docker soltanto inventariata: 45 record, 1,730 GB nominali totali,
1,617 GB privati; nessuna build attiva rilevata. Include strati intermedi
apt LibreOffice/OCR, pip e Node/npm: non sono le immagini installate, ma
la loro rimozione può richiedere download e ricostruzioni. Nessuna pulizia
cache/immagini/storage/DB autorizzata o eseguita in questa fase. Con circa
1,33 GB liberi il deploy resta fermo: il solo storage corrente contiene
circa 1,77 GB, cui aggiungere backup DB/configurazione, build e margine.
Servono nuovo budget e autorizzazione separata per ogni ulteriore pulizia.

Successivo OK prudenziale 18/10: tentata la rimozione selettiva di 12 record
di soli contesti sorgenti, copie codice e output intermedi frontend; nove
rimossi, tre conservati da BuildKit per le dipendenze. Nessun prune generale.
Recupero fisico 32.915.456 byte; liberi 1.365.667.840 byte (circa 1,37 GB).
Inventario immagini identico prima/dopo; cache apt LibreOffice/OCR, pip,
npm e basi Python/Node verificata ancora presente. I temporanei rimossi sono
ricreabili dai sorgenti; nessun documento o backup rimosso in questa fase.
Spazio ancora insufficiente: NON iniziare backup/build/deploy né estendere
la pulizia a dipendenze, vecchio storage o immagini senza nuova decisione.

Ulteriore richiesta esplicita 18/10: recupero storico e piano deploy con meno
spazio. Copiati sul PC quattro archivi in `backups/alpha_space_20261018`, cartella
esclusa da Git e ACL solo utente. SHA-256 uguali al server, gzip integro e lettura
completa tar (815 file storage; 827/831/833 file per i tre backup app, `.env`
conservati privatamente). Rimossi dal server SOLO i tre `app_before` luglio
elencati nell'audit 11/10: recuperati 728.580.096 byte, liberi 2.094.161.920 byte.
Ripristino: ritrasferire la copia PC verificata, non recuperare da Git.

**Conservazione sul PC — decisione utente 18/10:** a deploy completato e
verificato, pulire soltanto i temporanei di lavoro creati per questa attività,
dopo inventario e verifica dei percorsi. Conservare i backup privati in
`backups/alpha_space_20261018` e quelli di sicurezza del nuovo deploy.
Ai deploy successivi, quando saranno disponibili altri backup completi e
verificati, riesaminare queste copie per proporne la rimozione all'utente:
non è una cancellazione automatica né autorizzata adesso. Un backup più nuovo
non sostituisce necessariamente i contenuti storici di luglio o le vecchie
configurazioni `.env`: verificare copertura, copie residue, utilità di ripristino
e assenza di elementi unici prima di chiedere OK sui singoli file. Registrare
nuovi backup sostitutivi, ubicazione/hash, decisione ed eventuali rimozioni.

La rimozione della vecchia directory storage è stata negata dai permessi root:
ricontrollati tutti gli 815 file ancora presenti, 664.986.000 byte di contenuto.
Nessun tentativo di aggirare sudo, cambiare permessi o cancellare via Docker.
L'archivio storico storage resta sul server e sul PC; NON contabilizzare i suoi
665 MB come già liberati. Variante deploy e condizioni di arresto nel piano
a basso consumo sopra; nessun deploy avviato con questa operazione.

#### Proposta storica verificata 11/10 — prima voce eseguita il 18/10

Audit dettagliato, percorsi e hash: [inventario spazio 11/10](alpha_space_audit_20261011.md).
Disco 23 GiB, circa 807 MiB liberi (97%); non è una stima per il prossimo deploy.
La pulizia proposta da sola non garantisce spazio sufficiente per backup e build.

| Priorità | Elementi | Spazio indicativo | Condizione prima della rimozione |
|---|---|---:|---|
| Prima proposta | Tre `.tar` di installazione Alpha 9.4, 9.5, 9.5.1 nella cartella backup | 802 MB decimali | Nuovo confronto SHA-256 con copie sul PC, nessun uso in corso e OK esplicito sui tre percorsi |
| Successiva, separata | `data/storage_before_hard_reset_20260715_080925` | 665 MB contenuti, circa 637 MiB su disco | 815 file identici all'archivio al controllo; prima copiare e verificare l'archivio anche fuori dal server, ricontrollare assenza di riferimenti/nuove differenze e chiedere OK |
| Rinviata | Tre grandi `app_before_...` di luglio | 729 MB | Contengono `.env`: non sono semplici temporanei. Copia esterna privata verificata e decisione separata |
| Seconda opzione, non prima scelta | Cache build Docker recente | fino a 1,6 GB nominali privati | Nuovo audit di ID/dipendenze/build/immagini, approvazione separata; guadagno fisico non garantito e successive build dipendono dai download |

Conservare database/storage correnti, backup completi del 01/10 e 09/10,
report/journal/hash delle operazioni dati, immagini correnti e di rollback,
configurazioni e altro stack. «Reclaimable» o «zero container» NON significano
che un elemento sia privo di valore per il ripristino.

I tre `.tar` hanno copie identiche nel PC ma sono **non tracciati in Git**:
non assumere che un push ne conservi i byte. Non pulire contemporaneamente le
copie locali. Mostrare sempre percorsi esatti, contenuto, recupero previsto e
possibilità di ripristino; niente cancellazioni per glob o pulizie generali.
Subito prima di ogni rimozione rivalidare target, hash e autorizzazione; dopo,
misurare `df`, verificare servizi/immagini/dati preservati e riferire cosa è
stato rimosso e dove rimane la copia. Se l'esito differisce, fermarsi senza
allargare automaticamente il perimetro.

#### Comandi di inventario in sola lettura

Controlli in sola lettura sul server:

```bash
df -h /srv/certi_nt
du -sh /srv/certi_nt/backup /srv/certi_nt/data/storage /srv/certi_nt/app
du -sh /srv/certi_nt/data/storage_before_hard_reset_* 2>/dev/null || true
docker system df
docker exec app-postgres-1 du -sh /var/lib/postgresql/data
find /srv/certi_nt/backup -maxdepth 1 -type f -printf '%s %TY-%Tm-%Td %f\n' \
  | sort -nr | head -20
```

Misurare PostgreSQL **dentro il container**: l'utente SSH non puo leggere tutta
la directory dati e un `du` sul percorso host potrebbe indicare erroneamente
pochi kilobyte. Le dimensioni Docker sono stime con layer condivisi: non
sommare ingenuamente ogni riga al totale del filesystem.

Riferimento del **01/10/2026**, da ricontrollare a ogni deploy: filesystem 23 GB,
20 GB occupati (91%), 2,2 GB liberi. Backup 3,9 GB; documenti correnti 1,2 GB;
vecchio storage conservato dopo il reset di luglio 637 MB; PostgreSQL 297 MB su
disco (database `certi_nt` circa 98 MB); immagini Docker 3,8 GB; cache build
Docker 3,0 GB, di cui circa 2,9 GB segnalati come recuperabili. Il server ospita
anche un'altra applicazione Docker: non trattare tutte le sue immagini come
materiale CERTI eliminabile.

#### Storico pulizie del 09/10 — concluse, NON ripetere gli ID

La lista seguente conserva il perimetro iniziale e le motivazioni di sicurezza,
non una proposta corrente. Il 09/10 sono stati autorizzati e rimossi prima
21 record (17 iniziali più 4 dipendenze), poi altri 10: dettagli/esiti nel
[verbale Alpha 10.1](alpha10_1_preflight_20261009.md). Non rilanciare vecchi
script o filtri; gli ID sotto non rappresentano la cache attuale.

Disco: circa 1,9 GiB liberi su 23 GiB (92%); storage 1,47 GB decimali,
backup 4,16 GB; DB logico 100 MB (directory PostgreSQL circa 331 MB).
Cache totale 2,984 GB, di cui 2,884 GB privata. `df -h` e Docker usano unità
diverse: non promettere spazio finale sommando direttamente queste cifre.

Proposta prudente: 17 record identificati sotto, circa 1,43 GB nominali, con
descrizione nota, non mutabili, non condivisi e recuperabili all'audit; ultimo
uso tra due e quattro mesi fa. Conservare tutta la cache recente del 01/10,
immagini correnti e `before-alpha10-20261001`, database, documenti e backup.
Lo spazio recuperato può essere inferiore per le dipendenze tra record.

```text
ysv9hedb6g8vjbyj3323jbnas  WORKDIR frontend
rhrpsg1z0gpgxz0b74m5b91i9  WORKDIR backend
mkglu5dv74igeu852c07c5oyq  base Python
qcmw9k4u1vs5yy36wwr1yq6f8  base Node
rerzggldabvttz0xon0lblptw  base Python
59chjftn42pe46a18r27660iy  base Python
si0m812nuoqly3p7rob67scjh  base Python
n72iwr672sstwhoete3zuvw2a  base Node
lhskktdrw755bgxjkdd8ojbar  base Node
eahfc1sducw0ma63sob0o8rsk  base Python
zlfyb7y6x6bi12q2jqzonnw9f  base Python
wophyfklk4gjpq73co9khymlw  base Python
0ol7xzjb55ulp4e9hsqwl7qev  base Python
ep6n5pp5ba6rhpgve7bdvgfwg  base Python
jgerb6seqesoewavpuumx65lo  base Python
1oy1bydvtr94p7hoehtlt54hd  base Node
7z9zsw7h89ia1na9jiq8cuykj  installazione LibreOffice/OCR/font (~637 MB)
```

Non è un'autorizzazione alla cancellazione. Prima occorrono OK specifico, nuovo
`docker buildx du --verbose`, verifica degli ID e delle proprietà, assenza di
build attive e immagini di rollback presenti. Il builder è condiviso con l'altro
stack: `/app` non prova appartenenza esclusiva CERTI. Database e documenti sono
bind mount separati (`/srv/certi_nt/data/postgres`, `/srv/certi_nt/data/storage`;
DB dell'altro stack `/srv/certi/postgres`), non record della cache.

Non usare prune generale, `--all`, image/container/volume prune o cancellazioni
manuali sotto `/var/lib/docker`. Sul builder installato i filtri generici di
preview temporali/booleani non hanno selezionato il sottoinsieme atteso: usare
solo ID espliciti ricontrollati. Nessun comando distruttivo prima di verifica/OK.
Dopo l'eventuale pulizia confrontare immagini/container e salute applicazioni,
misurare lo spazio reale. Se insufficiente, chiedere una nuova decisione senza
estendere la lista. Ricompilazioni successive possono richiedere download e
fallire se i repository non rispondono; le immagini conservate restano distinte.
Riferimenti: [Docker du](https://docs.docker.com/reference/cli/docker/buildx/du/),
[Docker prune](https://docs.docker.com/reference/cli/docker/buildx/prune/).

Valutazioni storiche 01–09/10, conservate per motivazioni e rischi; la lista
corrente e le verifiche completate sono nella proposta 11/10 sopra:

- Cache build Docker: materiale intermedio ricreabile (installazioni OCR,
  LibreOffice, librerie Python e JavaScript, compilazione frontend). La pulizia
  non cancella database, PDF o immagini dei container attivi, ma puo allungare
  i prossimi deploy e richiedere nuovi download. Verificare prima che non sia in
  corso una build e quali cache appartengano anche all'altra applicazione.
- Sei grandi archivi di luglio relativi ad Alpha.9.4/9.5/9.5.1: circa 1,4 GB
  complessivi. Contengono anche immagini temporanee di test. Prima di rimuoverli
  dal server, verificare contenuto, esigenza di rollback e presenza di una copia
  esterna affidabile. Non sono necessari per il rollback immediato di Alpha.10.
- Vecchia cartella `storage_before_hard_reset_20260715_080925`: 637 MB.
  Esiste anche un archivio storico `.tgz` di circa 620 MB, risultato leggibile;
  all'audit iniziale non era ancora verificata la corrispondenza completa.
  Il confronto è stato completato l'11/10 (815 file identici): restano necessarie
  copia esterna verificata, rivalidazione e autorizzazione secondo la proposta corrente.

**ATTENZIONE:** prima di qualsiasi cancellazione ricontrollare attentamente i
percorsi esatti, il contenuto, le dipendenze, i backup e la possibilita reale di
ripristino. Conservare i documenti e il database attuali, i backup del deploy
Alpha.10 e le immagini di rollback `before-alpha10-20261001` finche servono.
Non usare una pulizia generale Docker o cancellazioni per nome generico. Nessuna
delle possibili pulizie sopra e autorizzata da questa sezione: mostrare ogni
volta i dati aggiornati all'utente e scegliere insieme cosa fare.

Se i due parametri PostgreSQL non sono ancora presenti, aggiungerli al `.env` prima di
installare la versione del compose che contiene il mapping. Usare `127.0.0.1` finché Matteo
non ha confermato l'apertura controllata verso Nemesi:

```dotenv
POSTGRES_BIND_HOST=127.0.0.1
POSTGRES_HOST_PORT=5432
```

Se è già prevista la pubblicazione esterna, verificare prima che la porta host scelta non sia
occupata:

```bash
ss -ltn | grep ':5432 ' || true
```

### Controllare run AI attivi

Prima di fermare backend/frontend controllare che non ci siano elaborazioni AI in corso.

Il nome tabella corretto e `acquisition_processing_runs`.

```bash
cd /srv/certi_nt/app
docker compose --env-file .env -f docker-compose.alpha.yml exec -T backend \
  python -c "from app.core.database import SessionLocal; from sqlalchemy import text; db=SessionLocal(); rows=db.execute(text(\"select id, stato, fase_corrente from acquisition_processing_runs where stato in ('in_coda', 'in_esecuzione') order by id desc limit 10\")).mappings().all(); print([dict(r) for r in rows]); db.close()"
```

Se torna `[]`, non ci sono run AI in quegli stati. Verificare anche gli altri lavori.

Se ci sono run `in_coda` o `in_esecuzione`, non aggiornare subito: si rischia di interrompere un caricamento documenti o una lettura AI lunga.

Alternativa piu semplice via PostgreSQL, utile quando il quoting Python da PowerShell diventa fragile:

```bash
cd /srv/certi_nt/app
docker compose --env-file .env -f docker-compose.alpha.yml exec -T postgres \
  psql -U certi_nt -d certi_nt \
  -c "select id, stato, fase_corrente from acquisition_processing_runs where stato in ('in_coda', 'in_esecuzione') order by id desc limit 10;"
```

Se torna `(0 rows)`, non ci sono run AI in quegli stati. Questo non basta
per il fermo: [controllare anche le altre attività](#sequenza-per-ogni-deploy-beta).

## Allineamento obbligatorio tra app e pacchetto deploy

Il pacchetto non deve essere aggiornato copiando soltanto i file dell'ultima modifica e non deve essere creato copiando la cartella di lavoro locale. Entrambi i metodi hanno gia prodotto pacchetti incompleti o contenenti file temporanei.

La fonte del pacchetto deve essere un commit preciso e gia pubblicato del repo app. Quel commit deve essere scritto in:

```text
alpha-produzione/SOURCE_COMMIT
```

Sono ammessi nel pacchetto soltanto:

- tutti i file tracciati dal commit app indicato in `SOURCE_COMMIT`, con contenuto identico;
- `README_ALPHA.md`, specifico del repository deploy;
- `SOURCE_COMMIT`, contenente l'hash completo del commit app.

Qualsiasi altro file deve bloccare la creazione del tag.

### Perche questo controllo e obbligatorio

Audit del 21 luglio 2026:

- il backend del pacchetto `alpha.9.5` riportava `0.1.0.alpha.9.5`, ma il footer riportava ancora `0.1.0.alpha.9.4`;
- il pacchetto conteneva 518 file di lavoro sotto `backend/tmp` e `backend/tmp_eval`, per circa 244 MiB;
- due file di documentazione non tracciati dal repo app erano entrati nel deploy;
- nei pacchetti `alpha.9.1` e `alpha.9.2` erano rimasti temporaneamente file backend diversi dal commit app disponibile al momento del tag.

Le cause individuate sono:

- sincronizzazione manuale per elenco parziale di file;
- copia dalla working tree invece che da un commit Git;
- assenza dell'hash del commit sorgente nel pacchetto;
- assenza di un confronto completo tra i due alberi Git;
- verifica della sola versione backend, senza controllare footer e bundle frontend.

### Generare il pacchetto da un commit pulito

Confermare sul remoto gli hash di entrambi i `main`: il solo riferimento
locale `origin/main` può essere vecchio. Se ci sono modifiche o residui
usare una copia pulita, senza cancellarli. Gli esempi Windows presuppongono
un'area di preparazione dedicata, verificata e priva di lavoro da preservare.
Non eseguire il mirroring sul clone di lavoro o sul server. Su Ubuntu usare
la [procedura dedicata](beta_da_ubuntu.md#preparazione-del-pacchetto-da-ubuntu).

Da PowerShell usare una directory temporanea generata esclusivamente da `git archive`. Il comando include solo file tracciati dal commit scelto e non puo quindi includere PDF, immagini, cache o script temporanei presenti nella working tree.

```powershell
$appRepo = 'C:\Users\sireb\VScodeProjects\certi_nt'
$deployRepo = 'C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy'
$alphaDir = Join-Path $deployRepo 'alpha-produzione'
$expectedAlphaDir = 'C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy\alpha-produzione'

$sourceCommit = (git -C $appRepo rev-parse HEAD).Trim()
$remoteCommit = (git -C $appRepo rev-parse origin/main).Trim()
$currentBranch = (git -C $appRepo branch --show-current).Trim()
if ($currentBranch -ne 'main') {
    throw "Deploy Alpha vietato dal branch '$currentBranch': usare esclusivamente main."
}
if ($sourceCommit -ne $remoteCommit) {
    throw 'Il commit app locale non coincide con origin/main: fare push prima del deploy.'
}
git -C $appRepo diff --quiet
if ($LASTEXITCODE -ne 0) {
    throw 'Il repo app contiene modifiche tracciate non committate.'
}
git -C $appRepo diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    throw 'Il repo app contiene modifiche in staging non committate.'
}

# Protezione temporanea: resta obbligatoria finche il laboratorio nuovi fornitori
# non e completo, approvato e autorizzato per la prima installazione Alpha.
$forbiddenLabPaths = @(
    'backend/app/modules/supplier_lab',
    'frontend/src/pages/supplierLab'
)
foreach ($relativePath in $forbiddenLabPaths) {
    if (Test-Path -LiteralPath (Join-Path $appRepo $relativePath)) {
        throw "Modulo Lab non ancora autorizzato presente in main: $relativePath"
    }
}

$labMarkers = @(
    git -C $appRepo grep -n -E `
      'app/modules/supplier_lab|app\.modules\.supplier_lab|/supplier-lab|SUPPLIER_LAB_ENABLED|GENERAL_SUPPLIER_RUNTIME_ENABLED' `
      $sourceCommit -- backend/app frontend/src docker-compose.alpha.yml 2>$null
)
if ($LASTEXITCODE -eq 0 -and $labMarkers.Count) {
    $labMarkers | ForEach-Object { Write-Host "Riferimento Lab non autorizzato: $_" }
    throw 'Il commit main contiene codice o configurazione Lab non ancora autorizzati per Alpha.'
}
if ($LASTEXITCODE -notin @(0, 1)) {
    throw 'Controllo riferimenti Lab fallito.'
}

$shortCommit = $sourceCommit.Substring(0, 12)
$stageDir = Join-Path $deployRepo ".alpha-stage-$shortCommit"
$sourceArchive = Join-Path $deployRepo ".alpha-source-$shortCommit.tar"
if (Test-Path -LiteralPath $stageDir) {
    throw "Directory temporanea gia presente: $stageDir"
}
if (Test-Path -LiteralPath $sourceArchive) {
    throw "Archivio temporaneo gia presente: $sourceArchive"
}

New-Item -ItemType Directory -Path $stageDir | Out-Null
git -C $appRepo archive --format=tar --output=$sourceArchive $sourceCommit
if ($LASTEXITCODE -ne 0) { throw 'git archive del repo app fallito.' }
tar -xf $sourceArchive -C $stageDir
if ($LASTEXITCODE -ne 0) { throw 'Estrazione del commit app fallita.' }

Copy-Item -LiteralPath (Join-Path $alphaDir 'README_ALPHA.md') -Destination $stageDir
Set-Content -LiteralPath (Join-Path $stageDir 'SOURCE_COMMIT') -Value $sourceCommit -NoNewline

$forbiddenPaths = @(
    '.env',
    'backend/tmp',
    'backend/tmp_eval',
    'backend/storage',
    'frontend/node_modules',
    'frontend/dist'
)
foreach ($relativePath in $forbiddenPaths) {
    if (Test-Path -LiteralPath (Join-Path $stageDir $relativePath)) {
        throw "Contenuto vietato nel pacchetto: $relativePath"
    }
}

if ([IO.Path]::GetFullPath($alphaDir) -ne [IO.Path]::GetFullPath($expectedAlphaDir)) {
    throw "Target alpha non valido: $alphaDir"
}

robocopy $stageDir $alphaDir /MIR /R:1 /W:1 /NFL /NDL /NJH /NJS /NP
$copyExitCode = $LASTEXITCODE
if ($copyExitCode -gt 7) {
    throw "Sincronizzazione alpha fallita con codice robocopy $copyExitCode"
}

Remove-Item -LiteralPath $stageDir -Recurse -Force
Remove-Item -LiteralPath $sourceArchive -Force
git -C $deployRepo status --short
```

`robocopy /MIR` elimina dal solo percorso validato `alpha-produzione` i file che non appartengono al nuovo pacchetto. Non riutilizzare il comando cambiando il target senza ripetere il controllo del percorso assoluto.

Prima di continuare, controllare che lo stato del repo deploy mostri soltanto l'allineamento previsto. In particolare non devono comparire file sotto `backend/tmp`, `backend/tmp_eval`, storage, cache o build locali.

### Verificare integralmente i due alberi Git

Dopo il commit locale del repo deploy, ma prima di tag e push, eseguire questo controllo. Non basta verificare soltanto i file modificati nell'ultimo commit.

```powershell
$appRepo = 'C:\Users\sireb\VScodeProjects\certi_nt'
$deployRepo = 'C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy'
$sourceCommit = (git -C $appRepo rev-parse HEAD).Trim()
$deployCommit = (git -C $deployRepo rev-parse HEAD).Trim()

function Read-GitTree([string]$repo, [string]$tree) {
    $result = [hashtable]::new([StringComparer]::Ordinal)
    $entries = @(git -C $repo ls-tree -r $tree)
    if ($LASTEXITCODE -ne 0 -or !$entries.Count) { throw "Albero Git non leggibile: $tree" }
    foreach ($line in $entries) {
        if ($line -cnotmatch '^(100644|100755) blob ([0-9a-f]+)\t(.+)$') {
            throw "Voce inattesa, verificare tipo e permessi: $line"
        }
        $result.Add($Matches[3], "$($Matches[1]) $($Matches[2])")
    }
    return $result
}

$sourceTree = Read-GitTree $appRepo $sourceCommit
$deployTree = Read-GitTree $deployRepo "${deployCommit}:alpha-produzione"
$allowedDeployOnly = @('README_ALPHA.md', 'SOURCE_COMMIT')
foreach ($name in $allowedDeployOnly) {
    if (!$deployTree.ContainsKey($name) -or $sourceTree.ContainsKey($name)) {
        throw "File specifico della distribuzione mancante o in conflitto: $name"
    }
}

$missingFromDeploy = @(
    $sourceTree.Keys |
        Where-Object { -not $deployTree.ContainsKey($_) } |
        Sort-Object
)
$differentContent = @(
    $sourceTree.Keys |
        Where-Object { $deployTree.ContainsKey($_) -and $sourceTree[$_] -ne $deployTree[$_] } |
        Sort-Object
)
$unexpectedInDeploy = @(
    $deployTree.Keys |
        Where-Object { -not $sourceTree.ContainsKey($_) -and $allowedDeployOnly -cnotcontains $_ } |
        Sort-Object
)

$recordedSource = (git -C $deployRepo show "${deployCommit}:alpha-produzione/SOURCE_COMMIT").Trim()
if ($recordedSource -ne $sourceCommit) {
    throw "SOURCE_COMMIT non valido: atteso $sourceCommit, trovato $recordedSource"
}

if ($missingFromDeploy.Count -or $differentContent.Count -or $unexpectedInDeploy.Count) {
    $missingFromDeploy | ForEach-Object { Write-Host "Manca nel deploy: $_" }
    $differentContent | ForEach-Object { Write-Host "Contenuto diverso: $_" }
    $unexpectedInDeploy | ForEach-Object { Write-Host "File inatteso nel deploy: $_" }
    throw 'Pacchetto deploy non allineato: non creare tag e non fare push.'
}

Write-Host "Pacchetto allineato al commit app $sourceCommit"
```

Il confronto usa percorsi sensibili alle maiuscole, modi e hash dei blob.
Verificare anche la provenienza di `README_ALPHA.md` dalla distribuzione.

### Verificare versione backend, footer e bundle

La stessa versione deve essere presente nel backend e nel footer prima della build:

```powershell
$backendFile = Join-Path $appRepo 'backend/app/main.py'
$footerFile = Join-Path $appRepo 'frontend/src/components/layout/Footer.jsx'
$backendMatch = Select-String -LiteralPath $backendFile -Pattern 'version="([^"]+)"'
$footerMatch = Select-String -LiteralPath $footerFile -Pattern 'Versione sistema ([0-9A-Za-z._-]+)'

if (-not $backendMatch -or -not $footerMatch) {
    throw 'Versione backend o footer non trovata.'
}

$backendVersion = $backendMatch.Matches[0].Groups[1].Value
$footerVersion = $footerMatch.Matches[0].Groups[1].Value
if ($backendVersion -ne $footerVersion) {
    throw "Versioni disallineate: backend=$backendVersion footer=$footerVersion"
}
```

Costruire poi il frontend dal pacchetto, non dalla sola cartella app:

```powershell
Push-Location (Join-Path $deployRepo 'alpha-produzione/frontend')
try {
    npm ci
    if ($LASTEXITCODE -ne 0) { throw 'Installazione dipendenze frontend del pacchetto fallita.' }
    npm run build
    if ($LASTEXITCODE -ne 0) { throw 'Build frontend del pacchetto fallita.' }
    $expectedText = "Versione sistema $footerVersion"
    $bundleMatch = Get-ChildItem -LiteralPath 'dist' -Recurse -File |
        Select-String -SimpleMatch $expectedText |
        Select-Object -First 1
    if (-not $bundleMatch) {
        throw "Il bundle frontend non contiene: $expectedText"
    }
}
finally {
    Pop-Location
}
```

Se uno qualsiasi di questi controlli fallisce, non creare il tag e non trasferire l'archivio.

## Creare archivio dal deploy repo

**Esempio storico Beta 1, non eseguire con questi riferimenti.** Verificare
il tag libero sul remoto e localmente; non usare un archivio già esistente.
Il commit locale di distribuzione precede il confronto degli alberi; il tag e
la pubblicazione vengono dopo il confronto e i test. Dal PC locale, nel repo deploy:

```powershell
cd C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy
git status
git add alpha-produzione
git diff --cached --check
git commit -m "Update deploy package 0.1.0.beta.1"
```

Eseguire ora il confronto integrale e i controlli versione descritti nella sezione precedente. Solo se terminano senza errori creare tag e archivio:

```powershell
git tag v0.1.0-beta.1-deploy
git archive --format=tar --output alpha-produzione-v0.1.0-beta.1-deploy.tar v0.1.0-beta.1-deploy:alpha-produzione

$archive = 'alpha-produzione-v0.1.0-beta.1-deploy.tar'
$archiveEntries = @(tar -tf $archive)
if ($LASTEXITCODE -ne 0 -or !$archiveEntries.Count) { throw 'TAR non leggibile.' }
$forbiddenEntries = @(
    $archiveEntries | Where-Object {
        $_ -match '(^|/)(tmp|tmp_eval|storage|node_modules|dist|__pycache__)(/|$)' -or
        $_ -match '(^|/)\.env$'
    }
)
if ($forbiddenEntries.Count) {
    $forbiddenEntries | ForEach-Object { Write-Host "Contenuto vietato nell'archivio: $_" }
    throw 'Archivio deploy non pulito.'
}
if ($archiveEntries -notcontains 'SOURCE_COMMIT') {
    throw "SOURCE_COMMIT manca dall'archivio deploy."
}

$archiveSize = (Get-Item -LiteralPath $archive).Length
if ($archiveSize -gt 50MB) {
    throw "Archivio insolitamente grande: $archiveSize byte. Verificare prima del trasferimento."
}

Get-FileHash -Algorithm SHA256 -LiteralPath $archive
git push origin main
git push origin v0.1.0-beta.1-deploy
```

Questi esempi documentano il pacchetto Beta 1 pubblicato l'11/11, non un'autorizzazione a
ricrearlo o ripubblicarlo. Nei rilasci successivi aggiornare coerentemente il numero
in tutti i comandi, senza riutilizzare un tag già pubblicato.

Se il tag esiste gia e si scopre che non rappresenta il pacchetto corretto, non spostare il tag con force push.
Creare invece un tag progressivo libero (da Beta 1 a 1.8 i tag sono già occupati).
In quel caso la versione applicativa resta `0.1.0.beta.1`, mentre il suffisso
aggiuntivo `.1` indica solo la revisione del pacchetto deploy. Un nuovo rilascio
applicativo usa invece `.beta.2`, allineando backend e frontend.

Gli archivi `.tar` creati localmente servono solo per il trasferimento sul server. Possono rimanere non tracciati nel repo deploy e non vanno aggiunti al commit.

La soglia di 50 MiB e intenzionalmente superiore alla dimensione normale osservata del codice. Non aumentarla per far passare il controllo: prima identificare e documentare quali file hanno aumentato il pacchetto.

## Copiare archivio sul server

Esempio storico da PowerShell locale. Prima di ogni trasferimento autorizzato,
verificare destinazione e nome nuovo, spazio disponibile e hash del pacchetto:

```powershell
scp -i "$env:USERPROFILE\.ssh\certi_nt_admcerti01_ed25519" `
  C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy\alpha-produzione-v0.1.0-beta.1-deploy.tar `
  admcerti01@certi-test.forgialluminio.it:/srv/certi_nt/backup/
```

Confrontare sempre SHA-256 locale e server prima di estrarre:

```powershell
(Get-FileHash -Algorithm SHA256 `
  C:\Users\sireb\VScodeProjects\certi_nt\deploy_repo\certi_nt_deploy\alpha-produzione-v0.1.0-beta.1-deploy.tar).Hash

ssh -i "$env:USERPROFILE\.ssh\certi_nt_admcerti01_ed25519" `
  admcerti01@certi-test.forgialluminio.it `
  'sha256sum /srv/certi_nt/backup/alpha-produzione-v0.1.0-beta.1-deploy.tar'
```

I due hash devono essere identici, ignorando maiuscole e minuscole. Se non coincidono, non proseguire.

Il contenuto di `SOURCE_COMMIT` può terminare con LF o CRLF. Nei confronti shell
normalizzare soltanto questi fine-riga con `tr -d '\r\n'`, senza cambiare il
file dell'archivio/installato. Il confronto dell'archivio resta sullo SHA-256 completo.

## Backup prima dell'aggiornamento

**Variante backup esterni 18/10:** vedere il [piano a basso consumo](alpha_low_space_plan_20261018.md)
e il [verbale operativo](alpha10_2_preflight_20261018.md). Se il tar binario è
prodotto da un container temporaneo, impostare **`--log-driver none`**: altrimenti
Docker può registrare anche il flusso e saturare il disco. Mount applicativo
readonly, container senza rete, hash end-to-end e guardia sullo spazio.
Non modificare il logging globale. Un backup esterno interrotto non è valido.

Per il deploy soft sono OBBLIGATORI backup app/configurazione,
database e documenti, nella stessa finestra con writer fermi. Prima servono
spazio verificato e OK al fermo. Non eseguire durante il solo audit/preparazione.
Impostare UN SOLO `TS` e conservarlo per backup, report e verifiche: se si cambia
shell riprendere i valori registrati nel verbale, non calcolare un nuovo timestamp.
Esempio per archivi separati: adattare i percorsi alla cartella privata della
manutenzione effettiva. Accertare che nessun altro processo possa scrivere.

```bash
set -euo pipefail
: "${TAG:?Indicare il tag verificato della manutenzione corrente}"
umask 077
TS=$(date +%Y%m%d_%H%M%S)
cd /srv/certi_nt
test "$(pwd -P)" = /srv/certi_nt
test -f app/.env
test -d data/storage
test -d data/postgres
cd app
docker compose --env-file .env -f docker-compose.alpha.yml stop backend frontend
cd ..
test ! -e "backup/app_before_${TAG}_${TS}.tgz"
test ! -e "backup/db_before_alpha_${TS}.sql"
test ! -e "backup/storage_before_alpha_${TS}.tgz"
test ! -e "backup/manifest_before_alpha_${TS}.sha256"
tar -czf "backup/app_before_${TAG}_${TS}.tgz" app
docker compose --env-file app/.env -f app/docker-compose.alpha.yml exec -T postgres \
  pg_dump -U certi_nt certi_nt \
  > "backup/db_before_alpha_${TS}.sql"
tar -czf "backup/storage_before_alpha_${TS}.tgz" -C /srv/certi_nt/data storage
test -s "backup/db_before_alpha_${TS}.sql"
grep -q '^-- PostgreSQL database dump complete' "backup/db_before_alpha_${TS}.sql"
gzip -t "backup/app_before_${TAG}_${TS}.tgz"
gzip -t "backup/storage_before_alpha_${TS}.tgz"
tar -tzf "backup/app_before_${TAG}_${TS}.tgz" >/dev/null
tar -tzf "backup/storage_before_alpha_${TS}.tgz" >/dev/null
sha256sum "backup/app_before_${TAG}_${TS}.tgz" \
  "backup/db_before_alpha_${TS}.sql" "backup/storage_before_alpha_${TS}.tgz" \
  > "backup/manifest_before_alpha_${TS}.sha256"
sha256sum -c "backup/manifest_before_alpha_${TS}.sha256"
df -h / /srv/certi_nt/app /srv/certi_nt/data /srv/certi_nt/backup /var/lib/docker
```

L'archivio app contiene anche `.env`: accessi protetti, mai Git/web. Lo storage
contiene la radice `storage/`, non il PostgreSQL fisico: il DB si salva con
`pg_dump`, non copiando la directory di un database acceso.
Leggibilità, hash e completamento del dump non provano da soli il ripristino:
verificarne la ripristinabilità in un DB isolato prima delle scritture critiche,
mai effettuare prove di restore sul DB operativo Alpha.

Usare esplicitamente `pg_dump -U certi_nt certi_nt`, senza dipendere da variabili
POSTGRES nella shell del container. Se un backup fallisce, non sostituire il
codice né riaprire automaticamente: diagnosticare e concordare la ripresa.

## Aggiornamento soft

**Ordine storico del pacchetto 09/10, già eseguito:** dopo fermo writer,
backup e build senza avvio, preparare colonne/baseline Word standard; verificare
e creare i nuovi standard 7003 T6 come sotto, senza cambiare le selezioni OL; preparare
schema archivio DDT; preview/OK/applicazione archivio se autorizzati; NUOVA
preview/OK/recupero Word se autorizzati; verifiche; riapertura e soli job
autorizzati. Le due approvazioni dati restano separate. Non ripetere il primo
recupero snapshot del 01/10. I comandi dettagliati sono nelle sezioni dedicate.

**Per il prossimo deploy:** seguire il punto di ingresso aggiornato. La semplice
presenza di queste funzionalità nel pacchetto NON richiede di rieseguire migrazioni,
creazioni standard, archiviazioni o recuperi già conclusi. Le varianti sotto
valgono solo per un ambiente ancora privo delle preparazioni o per un nuovo
intervento dati esplicitamente concordato. Verificare lo schema prima di decidere.

**Se è incluso il perimetro operativo DDT**, applicare PRIMA del recupero Word
la sezione «Perimetro operativo e storico persistente»: nuova tabella, preview,
OK e archiviazione controllata sul database Alpha. Non saltare la preparazione
schema anche quando l'archiviazione viene rinviata. Poi rifare la preview Word.

**Se il deploy include la correzione Word per DDT successivi**, seguire anche la
sezione dedicata del 08/10/2026: stop dei writer, backup DB/storage, build senza
avvio, preview e OK separato al recupero prima della riapertura. Non eseguire
alcun avvio prima dei passaggi dati. La procedura dedicata deve
essere stata implementata e collaudata: questo Markdown non la sostituisce.

**Se è autorizzato anche il primo recupero DDT**, applicare la variante sopra:
backup con writer fermi e pausa prima della riapertura separata, per
preview/import con la nuova immagine. Non avviare prima l'app, che aggiorna la
cache utilizzata per recuperare lo storico.

**Verifiche preliminari sul server**, non un comando di installazione:

```bash
set -euo pipefail
: "${TAG:?Riprendere TAG della manutenzione}"
: "${TS:?Riprendere TS dei backup verificati}"
ARCHIVE=alpha-produzione-${TAG}.tar
: "${EXPECTED_SOURCE_COMMIT:?Indicare il commit app verificato}"

cd /srv/certi_nt
test -f "backup/$ARCHIVE"
test -f app/.env
test -d data/postgres
test -d data/storage
test "$(tar -xOf "backup/$ARCHIVE" SOURCE_COMMIT | tr -d '\r\n')" = "$EXPECTED_SOURCE_COMMIT"

test -s "backup/app_before_${TAG}_${TS}.tgz"
test -s "backup/db_before_alpha_${TS}.sql"
test -s "backup/storage_before_alpha_${TS}.tgz"
sha256sum -c "backup/manifest_before_alpha_${TS}.sha256"

cd app
test "$(pwd -P)" = "/srv/certi_nt/app"
```

**Installazione con servizi applicativi ancora fermi.** Non svuotare la
directory dell'app. Prima di estrarre controllare che tutti i percorsi
siano interni e non attraversino link o mount. Estrarre il pacchetto
verificato in un'area privata nuova. Confrontare con il codice installato e la versione di partenza.
In presenza di file inattesi, rimossi o rinominati, fermarsi e concordare
la gestione puntuale: non lasciarli attivi né cancellarli in blocco.
Applicare solo i file previsti, senza toccare configurazione o dati, quindi
ricontrollare l'intero albero e `SOURCE_COMMIT`. Usare le immagini verificate
o costruire senza avvio secondo i vincoli sui runtime; collaudare la candidata.

**FERMARSI QUI:** non avviare l'app.
Eseguire ora le sole nuove preparazioni/preview autorizzate e le verifiche del
punto di ingresso; non ripetere quelle già concluse.
Nei comandi dedicati sostituire `TIMESTAMP` con il `TS` dei backup verificati.
Non avviare bootstrap per aggirare un errore di migrazione o preview.

### Riapertura separata, solo dopo tutte le verifiche

Controllare `.env` e configurazione effettiva senza stamparne i segreti:
mapping PostgreSQL, [tre flag DDT e avvisi](#ddt-e-integrazioni-in-beta)
preservati. Decisione successiva del 09/10: l'utente ha
autorizzato `DDT_WORD_REUSE_ENABLED=true` anche con OL1232 ancora da correggere,
senza blocchi speciali; non ripristinare false per quel caso nei deploy futuri.
Pacchetto/preparazioni incompleti impediscono
la riapertura. Solo al termine della manutenzione autorizzata:

```bash
cd /srv/certi_nt/app
docker compose --env-file .env -f docker-compose.alpha.yml up -d --no-deps --no-build --pull never backend frontend
docker compose --env-file .env -f docker-compose.alpha.yml ps
```

Si usano le immagini già costruite, senza ricreare PostgreSQL o altri servizi.
Completare i controlli seguenti, pianificazione DDT ed export; non forzare
né attendere la lettura delle 18 e non chiudere PDF reali per fare smoke test.
Non usare `docker compose down -v`.

## Controlli dopo aggiornamento

Sul server:

```bash
cd /srv/certi_nt/app
docker compose --env-file .env -f docker-compose.alpha.yml ps
docker compose --env-file .env -f docker-compose.alpha.yml logs --tail=120 backend
docker port app-postgres-1 5432/tcp
ss -ltn | grep ':5432 '
curl -I http://127.0.0.1:8080/
curl -I http://127.0.0.1:8001/docs
```

Il controllo PostgreSQL deve corrispondere al valore conservato nel `.env`:

- con `POSTGRES_BIND_HOST=127.0.0.1` deve comparire `127.0.0.1:5432`;
- con `POSTGRES_BIND_HOST=10.10.1.10` deve comparire `10.10.1.10:5432`;
- se `docker port` non restituisce il mapping previsto, il deploy non è concluso;
- se il mapping è cambiato, fermarsi e riferire. Non correggere il Compose
  sul server né ricreare PostgreSQL. Un intervento di configurazione richiede
  nuova verifica e autorizzazione distinta.

Quando la vista eSolver è attiva, controllare inoltre che il ruolo read-only esista ancora e
che la vista sia presente:

```bash
docker compose --env-file .env -f docker-compose.alpha.yml exec -T postgres \
  psql -U certi_nt -d certi_nt -P pager=off \
  -c "select to_regclass('esolver_export.certi_certificati_pdf') as export_view;" \
  -c "select rolname from pg_roles where rolname in ('certi_esolver_reader', 'certi_quarta_reader');"
```

La query non mostra password. I nomi effettivi dei ruoli devono essere aggiornati nel comando
se Matteo sceglie nomi diversi.

Verifica 30/10/2026: su Alpha il ruolo effettivo e **solo
`certi_esolver_reader`**, senza privilegi amministrativi e con solo `SELECT`
sulla vista; il dump predeploy conferma lo stesso grant. `certi_quarta_reader`
non era presente: l'elenco di nomi nel comando sopra NON implica che debbano
esistere entrambi. Non creare ruoli per soddisfare un controllo ipotetico;
confrontare sempre grant/assetto correnti con configurazione e backup precedenti.
Il collegamento Quarta esterno non richiede di inventare un secondo ruolo locale.

Controllare che i file installati corrispondano all'archivio. Le differenze di UID e GID sono normali nel passaggio da archivio Windows a server Linux; qualsiasi altra differenza deve bloccare la chiusura del deploy:

```bash
set -e
: "${TAG:?Indicare il tag verificato della manutenzione corrente}"
ARCHIVE=alpha-produzione-${TAG}.tar
: "${EXPECTED_SOURCE_COMMIT:?Indicare il commit app verificato}"

cd /srv/certi_nt/app
test "$(tr -d '\r\n' < SOURCE_COMMIT)" = "$EXPECTED_SOURCE_COMMIT"
test ! -e backend/tmp
test ! -e backend/tmp_eval
test ! -e backend/app/modules/supplier_lab
test ! -e frontend/src/pages/supplierLab
! grep -R -E 'SUPPLIER_LAB_ENABLED|GENERAL_SUPPLIER_RUNTIME_ENABLED' \
  backend/app frontend/src docker-compose.alpha.yml

content_differences=$(
  tar --compare \
    --file="/srv/certi_nt/backup/$ARCHIVE" \
    --directory=/srv/certi_nt/app 2>&1 |
  grep -Ev ': (Uid|Gid) differs$' || true
)
if [ -n "$content_differences" ]; then
  printf '%s\n' "$content_differences"
  exit 1
fi
```

Controllare insieme versione backend e versione realmente incorporata nel bundle frontend servito da Nginx:

```bash
cd /srv/certi_nt/app
EXPECTED_APP_VERSION=0.1.0.beta.1
BACKEND_VERSION=$(
  docker compose --env-file .env -f docker-compose.alpha.yml exec -T backend \
    python -c "from app.main import app; print(app.version)"
)
FRONTEND_VERSION=$(
  docker compose --env-file .env -f docker-compose.alpha.yml exec -T frontend \
    grep -REoh 'Versione sistema [0-9][0-9A-Za-z._-]*' /usr/share/nginx/html |
    sed 's/^Versione sistema //' |
    sort -u
)

printf 'Backend: %s\nFrontend: %s\n' "$BACKEND_VERSION" "$FRONTEND_VERSION"
test -n "$BACKEND_VERSION"
test -n "$FRONTEND_VERSION"
test "$BACKEND_VERSION" = "$EXPECTED_APP_VERSION"
test "$BACKEND_VERSION" = "$FRONTEND_VERSION"
```

Entrambi devono riportare la versione appena installata, per esempio:

```text
Backend: 0.1.0.beta.1
Frontend: 0.1.0.beta.1
```

### Controlli HTTP pubblici

Dal PC locale, se la rete/VPN lo consente:

```powershell
C:\Windows\System32\curl.exe -I -s http://certi-test.forgialluminio.it/
C:\Windows\System32\curl.exe -I -s http://certi-test.forgialluminio.it/api/auth/me
```

Interpretazione:

- `/` deve rispondere `200 OK`: frontend pubblico raggiungibile;
- `/api/auth/me` con `HEAD` puo rispondere `405 Method Not Allowed` con `allow: GET`: e comunque utile, perche dimostra che la richiesta arriva al backend attraverso Nginx;
- non usare `/api/docs` come controllo: puo rispondere `404` perche la documentazione FastAPI non e esposta sotto `/api/docs`;
- non usare `/docs` come prova backend pubblica: puo essere servito dal frontend, quindi non dimostra che il proxy API funzioni.

Da browser:

- login;
- pagina `Carica documenti`;
- pagina `Incoming materiale`;
- pagina `Certificazione`;
- pagina `Registro certificazione`;
- pagina `Connettori eSolver/Quarta`, se serve verificare i collegamenti.

## Rollback codice

**Lezione del pacchetto cumulativo 09/10:** non riaprire automaticamente.
Il codice anteriore a quel pacchetto ignora archivio DDT/base A50mm e perde i
controlli sulla provenienza Word. Il solo rollback codice non annulla nuove
associazioni/file. Tenere writer/riuso fermi, salvare lo stato del fallimento
e concordare compatibilità DB/storage prima della ripresa.

Se il codice non parte o introduce una regressione, comunicare l'incidente.
Con il via al ripiego, verificare inattività e fermare i soli servizi
applicativi. Conservare stato e prove dell'errore. Verificare che pacchetto
e immagini **della versione attiva prima di questa manutenzione** siano
compatibili con schema, lavori pendenti, ritiri PDF e dati aggiornati.
In caso di dubbio non procedere. Ripristinare solo il codice verificato e le
relative immagini senza build implicite, senza rinominare la directory app,
sovrascrivere `.env` o toccare `/srv/certi_nt/data`. Ripetere le verifiche di
[riapertura](#riapertura-separata-solo-dopo-tutte-le-verifiche), inclusi export
e link ai PDF ritirati. Annotare quale versione è rimasta in servizio.

## Rollback database

Se gli utenti hanno ripreso a lavorare, il vecchio dump perderebbe il lavoro
successivo: NON ripristinarlo senza nuova decisione esplicita, backup dello stato
attuale e piano concordato. Dopo recupero Word trattare DB e storage insieme;
nessuna cancellazione automatica di file o associazioni.

Una migrazione additiva compatibile non richiede da sola un ripristino.
Se i dati sono danneggiati, mantenere fermi gli scrittori con manutenzione
autorizzata. Salvare anche lo stato del guasto. Provare dump e storage della
stessa finestra **su un ambiente isolato**, mai ricreando il database in uso.
Confrontare righe, sequenze, documenti, job, ritiri e permessi della vista;
identificare le modifiche successive e le conseguenze per Qualità ed eSolver.
Preferire una correzione mirata se preserva le nuove attività. Sottoporre
il piano con differenze, rischi e via di ritorno a un OK esplicito distinto.
Nessun ripristino né riavvio automatico; riaprire solo dopo verifica della
coerenza fra codice, database, storage ed export.

## Caso colonne nuove nel DB

### Cambio standard e Word (09/10/2026)

Installato e preparato su Alpha il 09/10. Non ripetere la preparazione in un
normale deploy; procedura conservata per ambienti legacy o nuove necessità
verificate/autorizzate. La modifica aggiunge
`quarta_taglio_final_certificates.word_standard_snapshot` (JSON).
Nel pacchetto cumulativo aggiunge prima anche
`normative_standards.elongation_basis` nullable (vedere sezione 7003 sotto):
necessaria per leggere gli standard con il nuovo modello, anche se la creazione
dei due standard viene rinviata. Nessuno standard viene creato dal bootstrap.
Nuovi Word/rigenerazioni salvano standard e limiti; copie/riusi conservano la
provenienza della sorgente. Standard diverso o limiti modificati rendono il
Word da aggiornare e bloccano nuova chiusura PDF/riuso, non il download del
documento precedente. I PDF chiusi non sono rivalutati o riscritti; alla
riapertura tornano applicabili i controlli.

**Storico concordato:** niente rigenerazione generale. La preparazione salva
per i Word precedenti una `legacy_baseline` dello standard corrente: è il
punto d'inizio del monitoraggio, NON una prova dello standard originario del
documento. Preserva `updated_at`, file, numero, stato, conformità e versioni.
Ripetere la preparazione non sostituisce snapshot già presenti. Il bootstrap
esegue la stessa inizializzazione idempotente quando l'app parte normalmente.

Audit 09/10: singolo disallineamento certo OL2026001232, Word 7033_01_00/26
(ID 174 in quella fotografia): standard corrente 7075 T62, Word 7150 T76.
L'utente ha scelto correzione esplicita da operatore: ricontrollare al deploy
se già sistemato e segnalarlo se ancora aperto, NON considerarlo risolto dalla
baseline. **La successiva decisione esplicita dell'utente il 09/10 revoca il
fermo cautelativo generale:** attivare il worker anche per OL1232, senza
esclusioni speciali; la correzione è affidata al cliente avvisato da Silvano.
Non esiste una quarantena automatica del solo OL1232 e la baseline non riconosce
retroattivamente l'errore. Finché non corretto, un futuro riuso sullo stesso OL
può copiare l'incoerenza nota. Non rimuovere le normali verifiche applicative
né modificare i report: le preview dati e le relative approvazioni restano
obbligatorie. Preservare `DDT_WORD_REUSE_ENABLED=true` autorizzato e la raccolta
snapshot DDT già attiva. PDF Metalba verificato: 7075 F, prove su T62.
**Aggiornamento 11/10:** per ID174 è registrata una successiva rigenerazione
riuscita il 09/10 alle 20:23 italiane, con nuova provenienza `generated`,
standard 7075 T62. Il paragrafo precedente descrive il rischio storico, non
un blocco ancora da introdurre né una correzione automatica da rieseguire.
Non è stato ripetuto il controllo visivo del file in questo audit.
OL0986/OL1012 non sono errori di cambio standard: materiali aggiunti dopo il
Word, lasciarli invariati. Audit completo: `docs/tasks/word_standard_alignment_20261009.md`.

Con manutenzione già concordata, writer/job fermi e backup DB/storage verificati,
usare l'immagine nuova in container one-off (non avvia job né bootstrap):

```bash
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/data/storage:/app/storage:ro \
  -v /srv/certi_nt/backup:/audit:ro \
  backend python -m scripts.prepare_word_standard \
  --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql
```

La preparazione esegue ALTER e baseline nella stessa transazione, con lock NOWAIT;
se trova writer/conflitti interrompere e verificare, non forzare. Nessun dato
proviene dal DB locale. Dopo `committed`, verificare colonna, conteggi baseline,
timestamp e hash documenti protetti; poi rifare tutte le preview archivio/Word
previste dal deploy con il nuovo codice e i dati Alpha. Il codice del planner
è incluso nelle impronte del report: report antecedenti non sono validi.

Distribuire backend/frontend insieme. Smoke test senza creare PDF reali:
Registro e dettaglio mostrano `Word da aggiornare` dove applicabile; la coda
non propone `Genera PDF` per quei documenti. Verificare riuso ordinario e file
chiusi invariati. Il rollback del solo codice conserva la colonna aggiunta ma
perde i nuovi blocchi: fermare writer/worker e concordare la ripresa; non
presentarlo come rollback operativo trasparente, non eliminare snapshot o file.

Ricontrollo locale 09/10: coperti anche selezione rimossa/ripristinata, limiti
meccanici sullo stesso standard, più quote/F3 dello stesso OL con PDF chiusi e
Word aperti, isolamento dagli altri OL, baseline senza selezione e rollback
atomico ALTER/baseline. Esiti aggiornati nel documento di audit citato sopra.

### 7003 T6: A e A50mm — installato/preparato il 09/10/2026

Standard creati su Alpha ID39/40 all'esecuzione, con ID19/selezioni preservati.
La procedura sotto resta per ambienti non preparati: verificare i codici stabili,
non imporre ID storici e non ricreare o sovrascrivere gli standard ai prossimi deploy.

Configurazione approvata: SOLO 7003, due nuovi standard T6 BARRE/diametro,
uno A minimo 10%, l'altro A50mm minimo 8%. Fasce <=50 e >50 fino a 150 mm;
Rp0.2 290/280 e Rm 350/340. Conferma finale sempre all'operatore. Il valore 9%
è un indizio, non una prova della base di misura; non viene convertito.
Dettagli e test: `docs/tasks/7003_elongation_a50mm_20261009.md`.

Audit Alpha in SOLA LETTURA del 09/10: unico 7003 ID19, T62 BARRE, A minimo 8%,
quattro selezioni OL. Nessun altro 7003 creato dagli utenti rilevato in quella
fotografia. **Ricontrollare al deploy:** utenti e dati possono essere cambiati.
Non correggere ID19, non sostituire le selezioni esistenti né rigenerare file.

Ordine nella stessa manutenzione del deploy, dopo backup verificati e build,
senza avviare l'app e con writer/job fermi:

1. Inventario degli standard 7003 Alpha, limiti, selezioni e codici nuovi già
   presenti. Se esistono equivalenti creati dall'utente, fermarsi e confrontarli;
   non duplicarli o sovrascriverli. Identificare lo standard sorgente della chimica
   nel DB Alpha; ID19 è il risultato dell'audit, non un ID da imporre a priori.
2. Eseguire `prepare_word_standard` della sezione precedente: aggiunge la
   colonna nullable prima della baseline. I vecchi standard restano NULL:
   nessun nuovo campo entra nel loro snapshot e nessun Word diventa obsoleto
   soltanto per questa migrazione. Il bootstrap esegue la stessa aggiunta
   idempotente, ma non va usato per anticipare avvio/job durante la manutenzione.
3. Preview dei due nuovi standard usando lo standard sorgente Alpha verificato.
   Controllare chimica copiata, limiti e stato attivo. Niente database/ID/file locali.
4. Con configurazione ancora approvata e report coerente, applicare il comando
   protetto sotto. Se i dati differiscono da quelli approvati, chiedere prima.
5. Verificare due nuovi standard, sei limiti meccanici ciascuno, chimica uguale
   alla sorgente Alpha, vecchi record/selezioni/file invariati. Ripetere preview:
   entrambi `existing_unchanged`, non nuove creazioni. Continuare poi con le altre
   preview/approvazioni archivio e riuso Word previste dal deploy cumulativo.

Sostituire `ID_SORGENTE_VERIFICATO` e `TIMESTAMP`, non incollare i segnaposto:

```bash
docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  backend python -m scripts.prepare_7003_standards \
  --source-standard-id ID_SORGENTE_VERIFICATO --activate

docker compose --env-file .env -f docker-compose.alpha.yml run --rm --no-deps \
  -e DDT_SNAPSHOT_ENABLED=false -e DDT_WORD_REUSE_ENABLED=false \
  -v /srv/certi_nt/backup:/audit:ro \
  backend python -m scripts.prepare_7003_standards \
  --source-standard-id ID_SORGENTE_VERIFICATO --activate --apply \
  --maintenance-confirmed --backup /audit/db_before_alpha_TIMESTAMP.sql
```

La preview è read-only e richiede la colonna già preparata. L'applicazione
usa una sola transazione/lock NOWAIT e verifica il backup. Non avvia job,
non legge eSolver e non scrive certificati. Codici stabili:
`7003_t6_barre_a_20261009`, `7003_t6_barre_a50mm_20261009`.
Se già presenti non ne modifica limiti, note o attivazione; confrontarli nel
report e nel DB, non considerare la sola uscita zero prova di configurazione corretta.

Compatibilità DB molto vecchi: se esistono ancora colonne non mappate
`regola_tipo`/`is_active` senza default, la preparazione assegna default
`generale`/TRUE per i SOLI futuri inserimenti; non cambia i valori precedenti.
Queste colonne non erano presenti su Alpha all'audit, ma esistevano in locale.

Verifiche dopo deploy: etichette A/A50mm distinguibili; selezioni storiche
invariate; proposta A50 con 9% solo nel contesto compatibile e conferma utente;
7055 e altre leghe invariate. Per Word/PDF di prova usare un ambiente isolato,
non generare certificati reali di collaudo in Alpha. Il nuovo header A50mm (%)
ha 50mm a pedice; documenti già generati non sono riscritti.
Cambiare base di allungamento di uno standard già usato rende i Word aperti
da aggiornare secondo la protezione standard esistente; PDF chiusi invariati.

Rollback: conservare colonna e dati, non cancellare standard referenziati.
Il vecchio codice non conosce A50mm e può stampare A: non riaprire generazione,
riuso o chiusura PDF con codice precedente finché non concordata una gestione
compatibile. Un rollback codice non è quindi un rollback operativo trasparente.

### Gemba: riferimento caricamento — distribuito con Alpha.10 il 01/10/2026

Conservare dati e filtro esistenti; i passi seguenti descrivono la preparazione
per un database legacy, non un nuovo riempimento da forzare a ogni deploy.

Il bootstrap aggiunge `datimaterialeincoming.incoming_loaded_at` e il relativo
indice. Valorizza soltanto i riferimenti mancanti: upload DDT, altrimenti upload
certificato, altrimenti creazione riga. Non copiare valori dal DB locale.
Fare il backup DB Alpha prima di avviare questa versione. Dopo l'avvio verificare
presenza colonna, nessun riferimento mancante e filtro Gemba con ore italiane.
Controllare una riga solo certificato e una abbinata: una sola data `Caricato`
nello spazio esistente. Non richiede riletture AI o ricalcoli dei match.
Preservare colonna e dati nel rollback del solo codice. Piano e test:
`docs/tasks/gemba_upload_time_filter.md`. Questo aggiornamento del Markdown
non autorizza il deploy, che resta da eseguire soltanto su richiesta.

### Nuove modifiche dello schema in Beta

Non presumere che il bootstrap aggiorni automaticamente le tabelle esistenti.
Se una nuova versione introduce colonne, indici o tabelle:

1. va capito prima quali modifiche DB servono;
2. va fatto dump DB;
3. va preparata una piccola migrazione SQL o una procedura controllata;
4. su un ripristino isolato verificare avvio, ripetibilità, vincoli, indici,
   sequenze e conservazione dei dati;
5. solo dopo verifica e autorizzazione si aggiorna il server.

Il rischio e questo: il codice nuovo parte aspettandosi una colonna che nel DB server non esiste ancora.

## Cose da non fare

Non fare:

- preparare `alpha-produzione` copiando soltanto i file dell'ultimo commit;
- copiare nel deploy la working tree locale invece del contenuto di un commit Git;
- creare o pubblicare il tag prima del confronto integrale tra app e deploy;
- accettare file deploy aggiuntivi diversi da `README_ALPHA.md` e `SOURCE_COMMIT`;
- creare un pacchetto Alpha dal futuro branch `feature/supplier-lab` o da qualsiasi branch diverso da `main`;
- unire o installare il modulo Lab prima dell'audit conclusivo e del nuovo `procedi` esplicito;
- rimuovere i controlli temporanei di esclusione Lab senza autorizzazione;
- includere `backend/tmp`, `backend/tmp_eval`, `.env`, storage, cache, `node_modules` o `dist` nell'archivio;
- verificare soltanto `app.version` senza controllare anche il bundle frontend servito;
- cancellare `/srv/certi_nt/data`;
- cancellare `/srv/certi_nt/data/postgres`;
- cancellare `/srv/certi_nt/data/storage`;
- sovrascrivere `.env`;
- aggiungere il mapping PostgreSQL soltanto al compose presente sul server;
- esporre PostgreSQL su `0.0.0.0`;
- concludere il deploy senza verificare `docker port app-postgres-1 5432/tcp`;
- usare `docker compose down -v`;
- pulire database o documenti senza decisione esplicita;
- aggiornare mentre un caricamento AI lungo e in corso.

## Aggiornamento pulito completo (storico Alpha, escluso da Beta)

Questa ipotesi riguardava un ambiente di prova. Non applicarla alla Beta
operativa. Anche in un ambiente di prova serve una decisione esplicita.

In quel caso si puo:

- salvare dump DB;
- salvare storage;
- pulire dati applicativi caricati;
- mantenere hardcoded, standard, fornitori base e configurazioni necessarie;
- riavviare una alpha pulita per test.

Questo non e l'aggiornamento soft.
