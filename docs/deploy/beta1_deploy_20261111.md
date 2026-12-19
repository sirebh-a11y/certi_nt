# Beta 1 — deploy operativo 11/11/2026

Passaggio da Alpha a Beta autorizzato per questa manutenzione.
Beta `0.1.0.beta.1` installata e riaperta alle **20:37 italiane** sul dominio
esistente. Controlli immediati e visivi
superati; anche il primo timer naturale è verificato, senza sync manuale.

## Pacchetto e perimetro

- Sorgente app `db083aae3950fc262341a8f130f5167db4edbc59`, main pubblicato.
- Commit deploy `e073fe27f74e2354f71c9b5c455cd7bca54bb130`, tag nuovo e immutabile
  `v0.1.0-beta.1-deploy`, main e tag pubblicati atomicamente.
- 502 file sorgente più README_ALPHA e SOURCE_COMMIT: alberi/hash verificati,
  nessun Lab, `.env`, dipendenza locale, build o temporaneo nel pacchetto.
- SHA256 archivio:
  `eec35f9b7313aef35c7aa3903b07719270eceb92942b1034bc2325615a1f49be`.

Installato il cumulativo approvato: altezza DDT/Quantity e allegati PDF,
filtro requisiti in Certificazione, etichette DDT, numerazione nuova per F3
a sette cifre, requisito Nome PDF particolare, gruppi Leichtmetall, versione
Beta e attesa esterna senza scadenza temporale. Nessuna modifica applicativa
improvvisata durante il deploy. Questo verbale è successivo al commit installato.

## Sicurezza e backup

Nuovo preflight serale: sorgenti operativi verificati, tre controlli di quiete
prima del fermo, assenza di operazioni utenti/AI/upload/conversione attive.
Fermati soltanto backend e frontend CERTI. PostgreSQL e altro stack mai fermati
o ricreati; `.env`, mount, porte e configurazione verificati invariati.

Unico identificatore della manutenzione: **`20261111_200236`**.
Backup server `/srv/certi_nt/backup/beta1_deploy_20261111_200236`; copia privata
PC `backups/beta1_deploy_20261111_200236`, ACL limitata all'utente.

| Archivio | Byte | Verifica |
| --- | ---: | --- |
| App/configurazione | 7.334.578 | SHA, gzip, contenuti, 474 file |
| Database SQL | 21.332.952 | SHA e ripristino completo |
| Storage | 2.154.753.903 | SHA, gzip, contenuti, 4.789 file |

Manifest con SHA integrali e baseline privata conservati. Restore reale su
PostgreSQL locale usa-e-getta, rete disabilitata e dati in tmpfs; **nessuna
copia del DB locale sull'app/server**. Il clone usa credenziali fittizie,
nessun collegamento eSolver/Quarta/AI. I backup app includono la configurazione
privata per rollback, non vanno pubblicati o usati come ambiente del clone.

Una copia aggiuntiva dell'ambiente runtime è stata prodotta dal coordinatore
già in esecuzione prima del rifiuto della revisione di sicurezza; non è stata
usata ed è stata rimossa dal solo percorso generato. Il confronto finale
ambiente/Compose è eseguito sul server; al clone passano solo tre parametri
pubblici non segreti e chiavi fittizie. Non ripristinare tale esportazione.

## Candidata e prove

Riutilizzati gli esatti runtime backend e Nginx operativi per ID/layer,
senza aggiornamenti apt/pip. Frontend compilato dal Dockerfile Node con digest
immutabile e lock npm invariato. Nessuna modifica del proxy IT.

- Backend: `sha256:48775c168432e48cdb415d894b18a6c06f43f50ad3fba5a0756b426ac601cdc2`.
- Frontend: `sha256:1052914b744b101244f5a858b0da5165b360948f0bb79219df78b7b0c96bfe74`.
- Candidata effettiva: **1.085 test backend superati**, 234 opt-in saltati,
  zero fallimenti. Le prove PostgreSQL del clone sotto sono separate.
- **66 test frontend** e **6 rendering reali LibreOffice** superati.
- Restore/clone: 46 tabelle originali identiche; bootstrap ripetibile,
  due tabelle additive inizialmente vuote, nuovo campo falso.
- Riutilizzate tutte le **243 letture persistite**, protetti i **7 manuali**,
  invariati i **45 record consumo AI**; nessuna chiamata AI.
- Quattro identità Leichtmetall ricostruite soltanto nel risultato in memoria
  dai dati grezzi già salvati. Verificate contro evidenza indipendente e regola approvata;
  non sono un backfill dei dati o una rilettura AI. Tutti i dati DB invariati.
- Smoke reale del protocollo background PostgreSQL sul clone, con ruolo
  applicativo e ACL equivalenti al server, superato.

Due problemi del solo collaudo sono stati corretti nei helper, non nell'app:
mount della fixture condivisa mancante nel primo comando test frontend;
OpenAPI cercato inizialmente sotto `/api` anziché sull'endpoint interno corretto.
Il selettore UI dell'intestazione richiedeva inoltre le frecce di ordinamento.
Tutte le relative prove sono state ripetute con esito positivo.
L'ultimo health check verifica lo stato HTTP, non un campo versione assente
da quel semplice endpoint: versione verificata separatamente su OpenAPI/bundle.

## Installazione e database

Overlay completo non distruttivo, albero verificato prima/dopo, `.env`
preservato. Nessuna cancellazione di file destinazione o dati.
Applicate in un'unica transazione soltanto le addizioni approvate:

- `integration_background_jobs`;
- `integration_background_receipts`;
- `customer_requirements.requires_custom_pdf_name`, NOT NULL, default false.

46 tabelle originali invariate, salvo la nuova colonna falsa verificata
separatamente su tutte le 183 schede. Nessun nuovo permesso SELECT del lettore
eSolver sulle tabelle tecniche. Nessun seed storico, recupero, rinumerazione,
reset cache, rilettura AI, riscrittura Word/PDF, taglio/archiviazione DDT o pulizia.
Confermati `DDT_SNAPSHOT_ENABLED=true` e `DDT_WORD_REUSE_ENABLED=true`.

## Riapertura e controlli

Compose avviato senza build/pull e senza dipendenze: solo servizi applicativi.
Backend/footer/bundle Beta 1 allineati, Lab assente. Health pubblico/interno
backend/frontend tutti HTTP 200. Provato sul proxy pubblico il vero ticket202
e successivo completamento autenticato di una lettura del registro; token
temporaneo solo in memoria sul server, nessuna variazione last_login.

PDF chiuso preesistente scaricato e confrontato: **identico byte per byte**.
Nessun PDF nuovo generato. Tutti i dati applicativi, storage ed export invariati
al controllo immediato; cambiate soltanto le due tabelle tecniche del test.

Browser separato sul frontend realmente pubblicato, **tutte le API simulate**:
attesa e cambio pagina/ritorno senza reinvio, completamento, tre scelte filtro,
entrambi i tag, nuova colonna, footer Beta, 1440/1920 px; zero errori JavaScript
e zero scritture. Questa prova UI non sostituisce le prove reali server sopra.
Screenshot conservati separatamente in area privata.

Primo timer naturale **20:52–20:53 italiano**, senza chiamate manuali di sync.
Dalla [Beta 1.3](beta13_deploy_20261125.md) gli orari dei due processi sono distinti:

- Job di sistema concluso con successo.
- eSolver DDT run **3795**, success: 653 righe lette/aggiornate, zero nuove e
  zero scomparse, 20:52:20–20:52:21.
- Quarta run **11503**, ok, 16.151 OL / 25.430 righe CDQ, 20:52:21–20:52:51;
  job completo alle 20:53:02. La lettura Quarta di circa 30,65 s è terminata
  senza il vecchio errore legato al superamento dei 30 s.
- Tutti i **4.789 file storage preesistenti identici**, zero nuovi file,
  export identico e nessuna nuova AI. Variazioni limitate alle cinque normali
  tabelle sync e alle due nuove tabelle tecniche; tutti gli altri dati identici.

Ricontrollo pubblico finale dopo il timer: frontend e API HTTP200,
PostgreSQL originale e altro stack sempre invariati. Dieci piccoli verbali/
risultati copiati dal server sotto `deployment_reports` nel backup privato PC,
hash di trasferimento verificati; nessuna seconda copia degli archivi grandi.

Spazio subito dopo la riapertura: **7,17 GB liberi su root**, **75,86 GB sul
volume dati** (unità decimali). Nessuna pulizia server necessaria o eseguita.

## Conservazione e rollback

Conservare backup server/PC, candidata, immagini vecchie e prove. Completata
la chiusura/rimozione del solo PostgreSQL QA usa-e-getta dopo verifica dell'ID completo,
rete none, Mounts vuoti e dati tmpfs; assenza del container confermata.
I soli dati eliminati sono quelli sintetici/ripristinati della prova in RAM,
ricreabili dal backup verificato. Non eliminati backup o container dell'utente.
Le copie PC residue sono da valutare e concordare in una pulizia successiva.

Rollback codice/runtime verso Alpha 10.9: sorgente `7485ff6e2480cfb21a0d7cdf5e1388a79d51eac1`,
backend `sha256:8ade477031aeca276206d783d7718f35c5ce4d8f449ce01681a0608505582169`,
frontend `sha256:68c981def09c7d01c759114ccbb64e2d57c11bf860ecf70bfe65bce3d7bd0172`.
Prima attendere utenti/job attivi; conservare nuove tabelle/file e lavori
tecnici. Non forzare stati o rigiocare possibili scritture. Dopo attività reali
non ripristinare indiscriminatamente il vecchio DB: proteggere numeri,
documenti e nuove scritture. Il backup non è un'autorizzazione al restore.

Per il prossimo deploy ripartire da preflight e baseline nuovi, misurare lo
spazio, chiedere l'OK specifico per eventuali pulizie. Non riutilizzare i
conteggi odierni come soglie fisse e non ripetere vecchi recuperi.
