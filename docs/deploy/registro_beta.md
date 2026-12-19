# CERTI — registro dei rilasci Beta

Un solo registro nel repository **app** per Windows e Ubuntu. I verbali sono
fotografie datate, non autorizzazioni né procedure da ripetere. Per il prossimo
intervento partire dal [manuale operativo](alpha_soft_update_server.md#sequenza-per-ogni-deploy-beta).

## Ultimo rilascio documentato

[Beta 1.8 del 17/12/2026](beta18_deploy_20261217.md), sorgente `d7829450`,
pacchetto `v0.1.0-beta.1.8-deploy`. Il collaudo SSH Ubuntu del 19/12
comunicato da Silvano ha riscontrato questa versione, senza nuovo deploy.
Il footer `0.1.0.beta.1` è comune a più pacchetti. Per identificare ciò che
è in servizio, verificare quando autorizzati `SOURCE_COMMIT`, file, immagini
e bundle. Un commit documentale successivo non cambia la versione installata.

## Cronologia

Aprire la data per il verbale con le evidenze di quel rilascio. Gli hash
abbreviati indicano due repository distinti: `certi_nt` e `certi_nt_deploy`.

| Beta | Data e verbale | App | Distribuzione | Cosa è cambiato |
|---|---|---|---|---|
| 1.8 | [17/12/2026](beta18_deploy_20261217.md) | `d7829450` | `68997b8c` | Chimica 6111A LST 02-A, Impol, isolamento degli errori di lettura. |
| 1.7 | [15/12/2026](beta17_deploy_20261215.md) | `d13d8e22` | `199c47c0` | Pesi e misure numeriche nell'Excel KPI. |
| 1.6 | [15/12/2026](beta16_deploy_20261215.md) | `6fbe245a` | `ec44ee24` | Filtri e prime cinque righe bloccate nei fogli di dettaglio. |
| 1.5 | [14/12/2026](beta15_deploy_20261214.md) | `d78ef14a` | `c5abbbf8` | Acquisizione e abbinamenti Bozen. |
| 1.4 | [10/12/2026](beta14_deploy_20261210.md) | `b28ade5d` | `bf318943` | Virgola decimale nell'Excel KPI. |
| 1.3 | [25/11/2026](beta13_deploy_20261125.md) | `07fa1c8d` | `3ace5602` | DDT alle 18, filtro requisiti, impaginazione Word e firma. |
| 1.2 | [23/11/2026](beta12_deploy_20261123.md) | `1cd71cb6` | `0f284347` | Tempi KPI anche sui lotti idonei in attesa. |
| 1.1 | [22/11/2026](beta11_deploy_20261122.md) | `e9218c89` | `c311678a` | Revisioni DDT, ritiro PDF, avvisi Qualità e recupero 2866. |
| 1 | [11/11/2026](beta1_deploy_20261111.md) | `db083aae` | `e073fe27` | Passaggio da Alpha a Beta, letture in background, nome PDF, Word e Incoming. |

Il 19/12/2026 per questi nove rilasci sono stati confrontati i tag pubblicati
con i commit di distribuzione, `SOURCE_COMMIT` e i rispettivi alberi Git
(percorsi, contenuti e modi, salvo i due file aggiuntivi previsti). Non è
una nuova verifica dei TAR storici, dei backup o dei dati del server.

## Decisioni da non perdere

- [DDT 2866](beta_ddt_revisions_2866.md): recupero **già eseguito** in 1.1.
  Non ripetere né ripubblicare il PDF ritirato. Un ritiro non annulla una copia già prelevata.
- [Impol, caricamento 87](impol_run87_preflight.md): **non recuperato nel deploy 1.8**.
  Non è un'operazione pendente da eseguire al prossimo deploy. Occorrono un nuovo
  controllo e un consenso specifico. Resta il limite OCR sul riquadro delle firme.
- I valori di spazio, gli identificativi di backup e le immagini di ripiego
  valgono per la singola manutenzione. Non sommare lo spazio di dischi distinti,
  riusare i vecchi valori come soglie o dedurre che un backup sia eliminabile.

## Chiusura obbligatoria di ogni deploy

1. Sul PC che ha effettuato il rilascio, scrivere in `docs/deploy/` un
   verbale Markdown distinto e collegarlo qui. Se il tentativo si interrompe
   o si torna indietro, registrare l'esito reale e cosa è rimasto attivo;
   non promuovere la candidata a «ultimo rilascio». Non riscrivere i vecchi verbali.
2. Indicare data e orari italiani, perimetro, versione visibile, commit app,
   tag e commit di distribuzione, SHA-256 del TAR, versione precedente e
   ripiego. Riportare spazio prima/dopo, verifica di inattività, backup e
   prova di ripristino, effetti su DB/documenti/export, eventuali operazioni
   autorizzate separatamente, test superati/saltati, riapertura, programmazione
   ed esiti realmente osservati. Dichiarare limiti e prossimi passi.
3. Lasciare in area privata log, manifest completi, prove, documenti,
   credenziali, indirizzi di notifica, dati cliente, configurazioni e backup.
   Nel verbale solo riferimenti tecnici indispensabili e risultati aggregati.
   Verificare anche la diff: i Markdown tracciati entreranno nei futuri pacchetti.
4. Aggiornare questo indice e le sole istruzioni cambiate. Verificare link e
   riferimenti Git. Aggiungere solo i file scelti e **chiedere il via a commit
   e push** se non già esplicito. Fino alla pubblicazione segnalare «verbale
   locale, non ancora disponibile sull'altro PC». Non ricreare il pacchetto,
   spostare il tag o fare un secondo deploy per il solo verbale.
5. Sull'altro PC verificare repository, ramo, stato e remoto; su indicazione
   aggiornare `main` solo con albero pulito e avanzamento lineare. In caso
   di modifiche o divergenze fermarsi e confrontare. Verificare il commit
   ricevuto e aprire il verbale. Git non sincronizza database o documenti locali.
