# Istruzioni operative CERTI

- Alla ripresa, anche su un altro PC/account, leggere `CERTI_RIPRESA.md`.
  Rispondere in italiano semplice, distinguendo dati verificati e ipotesi.
  Su WSubuntu leggere anche `docs/development/wsubuntu.md` prima di avviare
  Docker: la porta host 8000 è riservata al tunnel di ALLIA.
- Prima di modificare codice: audit, proposta con esempio e rischi, attendere
  il «procedi» di Silvano. Sviluppo e prove in locale. Commit/push e deploy
  richiedono indicazioni esplicite distinte. Mai includere modifiche estranee.
- Beta è operativa con dati reali, anche se il dominio contiene “test”.
  Per accesso e rilascio leggere `docs/deploy/beta_da_ubuntu.md` e seguire
  `docs/deploy/alpha_soft_update_server.md`. Senza autorizzazione al deploy
  niente fermi o modifiche server. Nessun recupero dati, pulizia, spesa AI
  o trasferimento di documenti reali implicito in un audit o in un deploy.
- Per i controlli visivi locali su Windows leggere
  `docs/development/browser_verification_windows.md`: Playwright/Chromium già
  installati hanno funzionato anche quando Computer Use non si avviava.
  Distinguere errore del browser, errore di avvio del processo protetto e codice
  Vite non aggiornato; non dichiarare impossibile il controllo visivo senza
  verificare il percorso documentato. Rispettare sempre permessi e autorizzazioni.
