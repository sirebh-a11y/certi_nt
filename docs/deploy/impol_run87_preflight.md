# Beta - Impol, caricamento 87 del 17/12/2026

**Piano separato dal deploy, non eseguito.** Nessuna migrazione di schema.
Non automatizzare al riavvio. Richiedere conferma esplicita sul riepilogo
aggiornato prima di intervenire sul database Beta.

Il controllo di riservatezza del certificato 31487 ha fermato la lettura.
Il successivo tentativo nella fase dei certificati senza DDT ha interrotto
il caricamento. Cinque file già usati sono rimasti temporanei. Non ripetere
il caricamento, l'AI, gli abbinamenti o le conferme.

## Perimetro verificato in sola lettura

Fornitore 5 (Impol). Le tre righe sono pronte, verdi, con match confermato.
La validazione finale non era registrata alla verifica.

| Incoming | DDT (ID) | Certificato (ID) | Peso registrato kg | Soli ID da consolidare |
|---|---|---|---:|---|
| 438 | 31482-11 (598) | 31482 (601) | 12220 | 598, 601 |
| 439 | 31486-11 (599) | 31486 (602) | 1556 | 599, 602 |
| 440 | 31487-11 (600) | 31487 manuale (604) | 2204 | 600 |

Il 603 non è più presente: non ricrearlo. Il 604 è persistente, letto,
con evidenza `manual_document_entry`: non toccarlo. La differenza fra
12220 e 13492 kg per il 31482 va verificata da Qualità con Impol:
il consolidamento tecnico non risolve né approva il peso.

## Prima e dopo

1. Seguire le cautele del manuale di deploy: verificare spazio, assenza di
   attività, finestra protetta, backup e ripristino verificato. Salvare
   lo stato iniziale dei metadati e delle relazioni per il confronto.
2. In sola lettura risalire al batch da `acquisition_processing_runs.id=87`.
   Run e batch in errore, zero upload attivi, esattamente i cinque ID
   indicati nel batch, tutti temporanei, in errore e senza scadenza.
   Confrontare tipo, nome, fornitore e SHA-256 integrale di ciascun originale
   con `hash_file` e con il rilievo iniziale riportato sotto. Verificare anche
   i riferimenti alle pagine e alle letture salvate dei certificati 601/602.
3. Ricontrollare le relazioni in entrambe le direzioni, incluso
   `match_certificato`, i pesi, le conferme, il manuale e le eventuali
   variazioni dell'operatore. Se cambia qualsiasi presupposto, fermarsi e
   rivalutare. Mostrare l'anteprima e chiedere conferma.
4. Solo dopo autorizzazione, in un'unica transazione, bloccare e ricontrollare
   il perimetro. Aggiornare solo `documenti_fornitore` degli ID 598-602
   filtrando anche per batch, fornitore e stato iniziale:
   `stato_upload=persistente`, `upload_batch_id=NULL`,
   `scadenza_batch=NULL`, `stato_elaborazione=indicizzato`. È lo stato
   previsto al termine del caricamento. Lasciare run e batch in errore
   come traccia storica. Nessun aggiornamento ai PDF, righe, valori,
   letture AI, match, evidenze, valutazioni o certificati emessi.
5. Prima del commit verificare i cinque ID esatti restituiti, nessun altro
   documento coinvolto, batch senza temporanei, riferimenti e dati operatore
   identici al rilievo iniziale. Qualunque differenza richiede rollback.
   Dopo il commit ripetere in sola lettura. Se occorre annullare, a sistema
   ancora protetto e solo se i cinque record non sono ulteriormente cambiati,
   ripristinare i soli metadati iniziali dalla copia verificata; altrimenti
   fermarsi senza sovrascrivere attività successive.

## SHA-256 rilevati (ID 598-602)

```text
598 ee4042e9f54b9266fc3798a820b16673f657210c7c1140559849a920596b6421
599 a034249311729327711b3c40de7bafdba372e42e864c8f644d392fcd3b774652
600 d9cf10037bb3373c11279a8b3869e07f3c11ddfcba5e0fc221709edaa7703436
601 4015848dad235628727eb8fcb8a910e9240e935cd6db0de1b47a20f2dd4676d5
602 a63359a5c81048d99a5deb51c9e8f2204e729c654de66e874e9d47cd51096671
```
