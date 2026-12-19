# CERTI Beta — collegamento da WSubuntu e consegna per i deploy

**Beta è usata per lavoro reale.** Il nome `certi-test`, la cartella
`alpha-produzione` e il file `docker-compose.alpha.yml` sono storici. Non
indicano un ambiente sacrificabile. Collegarsi, preparare e distribuire sono
tre autorizzazioni diverse. Questa guida **non** autorizza nessuna operazione.

## Prima di intervenire: qual è la versione?

Aprire il [registro condiviso Windows/Ubuntu](registro_beta.md) e l'ultimo
verbale. I dati della 1.8 sotto servono per riprodurre quel pacchetto in
locale, non come valori predefiniti per i prossimi rilasci.
La versione visibile **0.1.0.beta.1** non è il numero progressivo del pacchetto.
Il riferimento sul server è `/srv/certi_nt/app/SOURCE_COMMIT`, da confrontare
con il tag di distribuzione, i file installati, le immagini e il bundle in uso.

| Riferimento | [Beta 1.8 del 17/12/2026](beta18_deploy_20261217.md) |
| --- | --- |
| App, `sirebh-a11y/certi_nt` | `d78294504d6fce4ba37bdf0252529063de02738f` |
| Distribuzione, `sirebh-a11y/certi_nt_deploy` | `v0.1.0-beta.1.8-deploy` → commit `68997b8cf13af31b8631f8dc24c1c4dac48eae21` |
| Archivio 1.8 SHA-256 | `4eff83014abebec4686ec54eac4f1b7f83ce5437e881ed42d1c2b936897c02ce` |
| Backup 1.8 sul server | `/srv/certi_nt/backup/beta18_20261217_220514` — non pulire |
| Ripiego **di quel rilascio** | Beta 1.7 `199c47c0434e443aab4df6b451d1150b1c2fc10e`, backend `app-backend:beta17-candidate-20261215_210938` e frontend `app-frontend:beta13-candidate-20261125_195257` |

Non usare il ripiego della 1.8 per il rilascio successivo: rilevare e conservare
il **suo** stato di partenza. Prima di procedere controllare le
[decisioni sui recuperi 2866 e Impol](registro_beta.md#decisioni-da-non-perdere).
Spazio, conteggi e immagini vanno rilevati di nuovo.

## Accessi da predisporre una sola volta

1. **GitHub.** Per sviluppo basta il repository app. Per pacchetti serve accesso
   separato a `https://github.com/sirebh-a11y/certi_nt_deploy.git`. Su Ubuntu
   tenerlo in una cartella sorella del clone app, non dentro l'app né dentro
   ALLIA. Controllare identità Git, permessi e remoto di ciascuno. Verificare
   la lettura con `git ls-remote`: non prova la facoltà di push. Non provare
   la scrittura creando tag o commit fittizi.
2. **VPN CERTI.** Su WSubuntu risulta predisposta da ALLIA. Controllare con
   `allia-rete stato` se disponibile, altrimenti `nmcli connection show --active`.
   Non disattivare VPN o tunnel. Non fare login concorrenti con le stesse
   credenziali da Windows senza conferma IT: sono stati segnalati conflitti.
   Per lo stato live di Beta, solo se richiesto:

```bash
getent ahostsv4 certi-test.forgialluminio.it
ip route get 10.10.1.10
```

   Attesi: indirizzo aziendale `10.10.1.10` e rotta VPN CERTI; in caso di
   discordanza fermarsi **prima** di contattare l'host. Solo se coerenti,
   controllare l'health senza credenziali. Il sito raggiungibile non dimostra
   l'accesso SSH.

```bash
curl --noproxy '*' -fsS --connect-timeout 5 http://certi-test.forgialluminio.it/api/health
```

3. **SSH.** Account operativo `admcerti01`, porta 22. Non è l'utente
   applicativo né l'account dello Spark. Avere la VPN o il clone Git non
   significa poter già accedere in SSH.

   **Scelta del 19/12/2026 per le due postazioni personali di Silvano:**
   usare su WSubuntu l'identità CERTI già autorizzata su Windows, se resa
   disponibile da Silvano con la procedura aziendale consentita. Non serve
   aggiungere una seconda chiave sul server per usare la stessa identità.
   **Collaudo già riuscito il 19/12/2026 alle 13:01**, secondo il resoconto
   di WSubuntu: identità e host verificati, accesso in lettura a Beta 1.8.
   Non ripetere il primo accesso né riconfigurare le chiavi per aggiornare
   Git o lavorare in locale. Non prova l'accesso in scrittura a GitHub né
   il funzionamento delle integrazioni esterne. Se la chiave manca, fermarsi:
   Codex non legge, copia o esporta chiavi private. Non usare il pacchetto di
   migrazione, il repository o la chat per trasferirle. Windows resta operativo.

   - Identità Windows: `certi_nt_admcerti01_ed25519`. Confrontare l'impronta
     della **pubblica** corrispondente con quella nota su Windows. Su Ubuntu,
     se presente, usare `ssh-keygen -l -E sha256 -f ~/.ssh/certi_nt_admcerti01_ed25519.pub`.
     Il file pubblico da solo non consente il login.
   - Identità distinta generata su WSubuntu: `certi_beta_wsubuntu_ed25519`.
     Conservarla senza sovrascriverla. Non è stata abilitata in Beta e la
     sua passphrase non sblocca l'identità Windows. Per abilitarla in futuro,
     inviare a Matteo/IT solo il suo `.pub`, mantenendo valido l'accesso Windows.
     Non intervenire sul server per autoabilitarsi né usare la chiave dello Spark.

   Su una nuova postazione o in caso di cambio di identità, far confermare
   da IT l'impronta SHA-256 della **chiave host del server**
   per canale indipendente. Al primo accesso interattivo confrontarla prima
   di accettare. Se diversa o cambiata, fermarsi: niente bypass, rimozione
   automatica da `known_hosts` o fiducia basata sul solo IP. Tenere la chiave
   privata fuori da Git con permessi 600, directory 700, agente locale se serve.

   Dopo approvazione, esempio per l'identità Windows già predisposta su Ubuntu.
   Controllare prima se esiste l'alias; non duplicarlo né sovrascrivere il file
   personale `~/.ssh/config`. Adattare il percorso all'identità verificata:

```sshconfig
Host certi-beta
    HostName certi-test.forgialluminio.it
    User admcerti01
    Port 22
    IdentityFile ~/.ssh/certi_nt_admcerti01_ed25519
    IdentitiesOnly yes
    ForwardAgent no
    ClearAllForwardings yes
    StrictHostKeyChecking ask
```

   Controllare con `ssh -G certi-beta` host, utente, porta, identità effettive
   e assenza di inoltri. Se compaiono altre chiavi, anche da regole generali,
   fermarsi e chiarire la configurazione. Il controllo è locale e non prova
   il login. L'alias è locale al PC. Se manca VPN, risoluzione, chiave
   server verificata o autorizzazione, riferire **quale** manca. Nessuna
   password, token o chiave privata in chat, riga di comando, archivio o log.

## Primo controllo server, esclusivamente su richiesta di audit

Dopo la verifica interattiva dell'host e con chiave sbloccata nell'agente,
eseguire soltanto letture. Se il primo comando non conferma identità e percorso
previsti, non proseguire.

```bash
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes certi-beta 'hostname && id -un && cd /srv/certi_nt/app && pwd -P && cat SOURCE_COMMIT'
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes certi-beta 'cd /srv/certi_nt/app && docker compose --env-file .env -f docker-compose.alpha.yml ps && docker port app-postgres-1 5432/tcp && df -h / /srv/certi_nt/app /srv/certi_nt/data /srv/certi_nt/backup /var/lib/docker'
```

Non stampare `.env`, `docker inspect` completo, configurazione interpolata,
dati cliente o log integrali. Per audit DB autorizzato usare transazioni
`BEGIN READ ONLY`, SELECT mirate e `ROLLBACK`. Non avviare l'app, bootstrap,
sync, login, prove AI o endpoint che scrivono (anche alcune GET possono farlo).
Non trattare lo stato HTTP 200 come prova del funzionamento delle integrazioni.

## Pubblicazione: solo dopo «deploy Beta» e controlli superati

Leggere il [manuale operativo completo](alpha_soft_update_server.md#sequenza-per-ogni-deploy-beta), in
particolare punto di ingresso, esclusione Lab, spazio, attività, confezionamento,
backup e ripristino, riapertura, controlli e rollback. Applicare le cautele,
**non** ripetere operazioni datate. Esempi PowerShell e percorsi Windows
non vanno eseguiti in Bash. Tradurli con anteprima e verifiche equivalenti.
Per istruzioni in conflitto con l'installato fermarsi e chiarire il caso.

### Preparazione del pacchetto da Ubuntu

- Identificare **entrambi** i clone con percorso assoluto verificato e Git remoto.
  Richiedere `main` pubblicato, pulito e coincidente con GitHub. Distinguere
  eventuali commit di sola documentazione dalla versione in servizio. Controllare
  tutto il delta, schema, dipendenze, frontend/versione, job e documenti. Non
  includere il Lab nuovi fornitori, neppure route, flag o riferimenti indiretti.
  Nessun cambiamento runtime implicito per un rilascio di solo codice.
- Preparare in area privata nuova (`mktemp -d`) dal `git archive` del commit
  app, non dal disco di lavoro. Ricostruire **interamente** `alpha-produzione`
  in una copia pulita del repository di distribuzione. Solo due aggiunte:
  `README_ALPHA.md` della distribuzione e `SOURCE_COMMIT` con SHA app completo.
  Niente .env reale, storage, backup, temporanei, test locali non tracciati,
  cache, node_modules o dist. Le modifiche nel repo deploy devono riguardare
  solo quel sottoalbero. Non tradurre alla cieca `robocopy /MIR` in cancellazioni.
- Dopo il commit candidato locale autorizzato, **prima** di tag e push,
  confrontare contenuto, nomi e modi dell'intero albero. Dalla radice app
  impostare `DIST` al percorso del clone deploy, `SORGENTE` al commit app
  verificato e `PACCHETTO` al commit distribuzione. Per una prova in lettura
  si possono usare i riferimenti 1.8 sopra, non come target del prossimo deploy.
  Un tag annotato ha un suo hash: confrontare il **commit** (`^{commit}`).

```bash
(
  set -euo pipefail
  src=$(git rev-parse --verify "${SORGENTE:?}^{commit}")
  rel=$(git -C "${DIST:?}" rev-parse --verify "${PACCHETTO:?}^{commit}")
  dichiarato=$(git -C "$DIST" show "$rel:alpha-produzione/SOURCE_COMMIT" | tr -d '\r')
  test "$dichiarato" = "$src"
  git -C "$DIST" cat-file -e "$rel:alpha-produzione/README_ALPHA.md"
  sorgenti=$(git ls-tree -r "$src")
  distribuiti=$(git -C "$DIST" ls-tree -r "$rel:alpha-produzione" |
    grep -vE $'\t(README_ALPHA\\.md|SOURCE_COMMIT)$')
  test -n "$sorgenti"
  test "$sorgenti" = "$distribuiti"
  printf 'Alberi coerenti: %s -> %s\n' "$src" "$rel"
)
```

Se manca il messaggio finale o l'esito non è zero **stop**. Questo non prova
la correttezza dell'app: testare il pacchetto effettivo, i casi toccati e i
fallback.

**Per il solo collaudo di una release già pubblicata fermarsi qui.** Usare
il commit app registrato nel pacchetto, non il `main` più recente. Nessun
nuovo tag, push o contatto con Beta. L'hash storico identifica il TAR originale:
un TAR rigenerato da un sottoalbero può avere date diverse nelle intestazioni.
Per la simulazione confrontare gli alberi Git, non dichiarare verificato il TAR
storico senza averlo confrontato. Per un trasferimento reale rimane obbligatorio
lo stesso SHA-256 del medesimo archivio prima e dopo la copia.

**Per una nuova distribuzione autorizzata**, scegliere un tag nuovo libero,
mai spostare un tag. Come da manuale,
generare il TAR dal solo `TAG:alpha-produzione`, verificare lista, percorsi,
dimensione (stop sopra 50 MiB), SHA-256 e `SOURCE_COMMIT`. Solo con permesso,
pubblicare commit/tag del repo deploy e verificarli su GitHub. Il trasferimento
avviene via `scp` con lo stesso alias SSH verso `certi-beta:/srv/certi_nt/backup/`,
nome nuovo e destinazione verificata, senza sovrascrivere. Confrontare
`sha256sum` alle due estremità **prima** di estrarre. Mai fare pull nell'app live.

### Condizioni per il fermo, ripristino e chiusura

1. **Prima del trasferimento e di nuovo prima del fermo** riferire spazio per
   filesystem (totale, usato, disponibile, picco e margine). Verificare anche
   dove Docker scrive immagini e log. Se insufficiente, stop. Ogni pulizia
   richiede elenco aggiornato, rischi e OK specifico. Controllare utenti e
   richieste recenti, upload, run AI, conversioni, Word, job accodati/attivi,
   sync e transazioni. Non dedurre l'inattività dall'orario o dalla durata.
2. **Solo a finestra autorizzata e sistema libero**, fermare backend e frontend
   del solo stack Beta. Non fermare PostgreSQL, altri stack, proxy, VPN. Mantenere
   un unico identificativo temporale. Backup privati di app **con configurazione**,
   dump logico DB e storage consistente con scrittori fermi. Verificare hash,
   ripristino in PostgreSQL isolato, dati, file ed export. Evitare copie sul PC;
   se indispensabili richiedere OK prima e concordare pulizia mirata dopo
   verifica. Attenzione al log doppio del TAR, già causa di saturazione.
3. **Prima delle scritture**: confermare app `/srv/certi_nt/app`, proteggere
   `.env`, `/srv/certi_nt/data/postgres`, `/srv/certi_nt/data/storage`, i backup
   e il mapping PostgreSQL. Conservare immagini e percorso di rollback. Non
   eseguire blocchi distruttivi del manuale per copia/incolla. Preparare e
   collaudare immagini candidate **senza avviare l'app sui dati reali**.
   Verificare che non siano cambiate le basi, le dipendenze o i mount.
   Migrazioni solo se necessarie, provate sul ripristino e approvate. Correzioni
   di dati storici solo con nuova anteprima, identificativi, effetti, hash e OK.
4. **Riapertura separata**: confrontare DB, storage, vista export e permessi
   con la fotografia di partenza. Preservare i tre flag operativi
   `DDT_SNAPSHOT_ENABLED`, `DDT_WORD_REUSE_ENABLED`, `DDT_REVISIONS_ENABLED`,
   SMTP, destinatario Qualità, URL, credenziali e mapping. Verificare i valori
   reali prima e dopo, non importare il profilo Ubuntu. Avviare solo backend
   e frontend con immagini verificate senza build/pull impliciti.
5. **Dopo**: HTTP pubblico, bundle effettivamente servito, servizi, log,
   `SOURCE_COMMIT`, porta PostgreSQL e permessi, funzionamento della parte
   cambiata senza produrre documenti reali, stato e prossima lettura DDT,
   spazio. Non forzare né aspettare le 18 per chiudere: distinguere la
   pianificazione dal risultato del prossimo ciclo naturale. Completare il
   [verbale e la consegna tra PC](registro_beta.md#chiusura-obbligatoria-di-ogni-deploy).
6. **Errore**: comunicare subito cosa è attivo/fermo e cosa è cambiato.
   Non proseguire dopo backup, restore o controlli falliti. Valutare il ritorno
   a codice e immagini precedenti compatibili con lo schema. Non sovrascrivere
   DB o storage, specialmente dopo attività successive. Ripristino dati e
   riapertura dopo un incidente richiedono decisione esplicita.
