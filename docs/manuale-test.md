---
type: guide
title: "Manuale per fare i test"
description: "Esercizi guidati, con i risultati attesi, per provare in locale il ciclo selezione → snapshot → regole → patch → rapporto con Oxigraph e ROBOT (snapshot-2026-12-21)."
tags: [guida, manuale, esercizi, Oxigraph, ROBOT, WSL2]
updated: 2026-12-28
lang: it
---

# Manuale per fare i test

Questo manuale accompagna, passo per passo, le prove sul ciclo **selezione → snapshot → patch → regole → diff → reasoner → rapporto**. Ogni esercizio dice che cosa fare, che cosa dovresti vedere (i risultati attesi valgono per `snapshot-2026-12-21`) e che cosa significa. Per l'installazione vedi la [guida locale](local-guide.md) (in inglese).

Convenzioni:
- i comandi vanno dati nel terminale di Ubuntu (WSL2), **dentro la cartella del repository** (`cd ~/sa-test-cycle`);
- *as-is* è la fotografia di Wikidata così com'è; *to-be* è la stessa fotografia con le nostre patch applicate.

## 0. Preparazione

```bash
cd ~/sa-test-cycle
git pull                         # aggiorna la tua copia del repository
bash scripts/local.sh all        # snapshot + controlli + database
```

Poi, in tre finestre separate del terminale:

```bash
bash scripts/local.sh serve asis     # http://localhost:7878
bash scripts/local.sh serve tobe     # http://localhost:7879
bash scripts/local.sh serve both     # http://localhost:7880
```

Apri le tre pagine nel browser di Windows. Per fermare un server: `Ctrl+C` nella sua finestra.

**Attenzione.** I server leggono i database costruiti da `local.sh`. Dopo aver cambiato una patch o la selezione bisogna:
1. fermare i server;
2. rifare `bash scripts/local.sh check` e `bash scripts/local.sh load`;
3. riavviare i server.

## 1. Leggere il rapporto

Apri `reports/summary.md`: da Windows si trova in `\\wsl$\Ubuntu\home\giovanni\sa-test-cycle\reports\`, oppure con `less reports/summary.md`. Ha quattro sezioni:

| Sezione | Che cosa dice | Atteso |
|---|---|---|
| Patches | quali patch sono state applicate, e se i riferimenti fissati sono cambiati | patch-001: *applied* |
| Diff | che cosa cambia fra as-is e to-be | 1 riga: *titolario di classificazione* — P279 — *file classification scheme* |
| Rules | quante violazioni per regola, in as-is e in to-be | regola 2: 1 in as-is, 0 in to-be; regola 3: 300; regola 4: 7; le regole bloccanti passano tutte |
| OWL | classi, assiomi di disgiunzione, classi impossibili | 1.134 / 1.135 classi, 121 assiomi, 48 classi impossibili |

**Che cosa significa.** Le regole *block* si giudicano sul to-be: la nostra proposta deve essere pulita, anche se Wikidata così com'è non lo è. Le regole *report* elencano problemi da esaminare senza bloccare. I dettagli sono nei CSV di `reports/rules/` e nelle spiegazioni del reasoner, in `reports/owl/unsatisfiable-asis.md`.

## 2. La stessa domanda a as-is e a to-be

Incolla questa query nella pagina **7878** (as-is) e poi nella **7879** (to-be):

```sparql
PREFIX wd:   <http://www.wikidata.org/entity/>
PREFIX wdt:  <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Le superclassi del titolario di classificazione (Q3991915)
SELECT ?superclasse ?etichetta WHERE {
  wd:Q3991915 wdt:P279+ ?superclasse .
  OPTIONAL { ?superclasse rdfs:label ?etichetta FILTER(LANG(?etichetta) = "en") }
}
```

**Atteso.**
- *As-is*: **nessun risultato**. Su Wikidata il titolario è isolato.
- *To-be*: **21 superclassi**, da *file classification scheme* fino a *entity*, passando per *classification scheme*, *scheme* e *abstract proposition*. ***Knowledge organization system* non compare.**

**Che cosa significa.** La patch-001 risolve l'isolamento ma rivela un problema più profondo: in Wikidata *classification scheme* non è sottoclasse di KOS ([caso del titolario](cases/titolario.md)).

## 3. Il diff in un colpo d'occhio

Nella pagina **7880** (both) incolla il testo di [`queries/05-diff.rq`](../queries/05-diff.rq).

**Atteso.** Una riga: `added`, titolario, P279, *file classification scheme*. È la stessa informazione della sezione *Diff* del rapporto, ma qui puoi modificarla: per esempio, togli le righe `OPTIONAL` per vedere solo gli identificatori.

**Che cosa significa.** La base *both* contiene i due snapshot come grafi separati (`GRAPH <https://example.org/graph/asis>` e `…/tobe`): ogni confronto fra as-is e to-be si scrive così.

## 4. Il percorso fino a KOS

Nella pagina **7878** incolla [`queries/01-path-to-kos.rq`](../queries/01-path-to-kos.rq).

**Atteso.** 5 righe, cioè i passi dal *registro australiano dei donatori di organi* a KOS:
- *organ donor register* → *health registry*;
- *health registry* → *catalog* e *health registry* → *register*;
- *register* → *catalog*;
- *catalog* → *knowledge organization system*.

**Prova tu.** Cambia il QID nella riga `VALUES ?start { wd:Q17000999 }` con un altro item, per esempio `wd:Q611299` (*Art & Architecture Thesaurus*), e confronta i percorsi.

**Che cosa significa.** È il "gancio" che fa diventare KOS un registro: *register* sotto *catalog* ([caso dei registri](cases/registers.md)).

## 5. Perché una classe è impossibile

Nella pagina **7878** incolla [`queries/02-why-unsatisfiable.rq`](../queries/02-why-unsatisfiable.rq), impostata su OPAC (Q1982918).

**Atteso.** 4 righe: OPAC viola quattro *disjoint union* diverse dell'ontologia alta (per esempio *particular*: *independent entity* / *dependent entity*).

**Confronta con il reasoner.** Apri `reports/owl/unsatisfiable-asis.md` e cerca "OPAC": ROBOT spiega la stessa impossibilità, assioma per assioma.

**Che cosa significa.** La regola 3 (SPARQL, mondo chiuso) e il reasoner (OWL, mondo aperto) trovano **le stesse 48 classi impossibili** per strade diverse. Prova con altre classi: `wd:Q33002955` (*knowledge graph*), `wd:Q526334` (*union catalog*).

## 6. Una regola bloccante che scatta

Scopo: vedere che cosa succede quando un QID è sbagliato. Può capitare per un errore di battitura, o per un suggerimento sbagliato di un LLM.

1. Apri `selection/candidates-2026-12-07.csv` con un editor, per esempio con `nano selection/candidates-2026-12-07.csv` o da Windows.
2. Nella prima riga di dati (*Arab Art Authority File*) cambia il QID `Q142299168` in `Q2352616`. Salva.
3. `bash scripts/local.sh check`

**Atteso.** Nel terminale: `✗ fails 5-selected-labels-match: as-is 1, to-be 1`. In `reports/rules/5-selected-labels-match.to-be.csv`: l'etichetta registrata è *Arab Art Authority File*, quella su Wikidata è *catalog | catalogo*.

**Rimetti a posto:** `git restore selection/candidates-2026-12-07.csv`, poi di nuovo `check`.

**Che cosa significa.** Un QID esistente ma sbagliato non passa: in GitHub Actions questa pull request avrebbe la ✗ rossa.

## 7. Scrivere una patch

Scopo: provare l'effetto di una correzione *prima* di proporla. L'esempio toglie *register* sottoclasse di *catalog*.

1. Crea il file `patches/patch-002-register-not-catalog.md` con questo contenuto:

   ````markdown
   ---
   type: patch
   id: patch-002
   title: "register is not a subclass of catalog (exercise)"
   status: proposed
   author: Giovanni Bergamin
   date: 2026-12-28
   pinned:
     - item: Q19386377
       label: register
     - item: Q2352616
       label: catalog
   expected_effect:
     rule: 4-registers-under-kos
   ---

   # register is not a subclass of catalog (exercise)

   ## Rationale

   Exercise from the test manual.

   ## Change

   ```sparql
   PREFIX wd:  <http://www.wikidata.org/entity/>
   PREFIX wdt: <http://www.wikidata.org/prop/direct/>
   DELETE DATA { wd:Q19386377 wdt:P279 wd:Q2352616 . }
   ```
   ````

2. `bash scripts/local.sh check`

**Atteso.**
- *Patches*: patch-002 *applied*, con la nota che le revisioni non sono fissate e con il numero di revisione trovato nello snapshot (Q19386377: 2583648118).
- *Diff*: due righe, cioè la patch-001 (*added*) e la patch-002 (*removed*: *register* — P279 — *catalog*).
- *Regola 4*: **da 7 a 5** registri sotto KOS. Escono *register* e *EU INSPIRE Registry*. Restano il registro dei donatori, il registro australiano e i tre "no" (Cultural Inventory, Foto Atlas, bien de interés cultural), che arrivano a KOS per altre strade, per esempio *health registry* → *catalog*.

**Che cosa significa.** Una correzione da sola non basta, ed è meglio scoprirlo qui che dopo una modifica su Wikidata. Per vedere il nuovo to-be nel browser: ferma i server, `bash scripts/local.sh load`, riavviali.

**Per fissare i riferimenti**, cioè per far sì che un cambiamento futuro su Wikidata venga segnalato, aggiungi alle due voci `pinned` le righe `revision: 2583648118` e `revision: 2579059214`, prese dal rapporto.

## 8. Il controllo dei riferimenti fissati

Scopo: vedere che una patch non si applica "alla cieca" se Wikidata è cambiata.

1. Nella patch-002, cambia `label: catalog` in `label: catalogue`, come se Wikidata avesse rinominato l'item. Salva.
2. `bash scripts/local.sh check`

**Atteso.** `patch-002: NOT applied (… Q2352616: label now ['catalog', 'catalogo'] -> review)`. La regola 4 torna a 7.

**Che cosa significa.** Se etichetta o descrizione di un item non corrispondono più a quelle fissate, la patch viene sospesa e segnalata per una revisione.

**Rimetti a posto:** ripristina `label: catalog`, oppure cancella la patch di prova con `rm patches/patch-002-register-not-catalog.md`.

## 9. Da una query a una regola

1. Scrivi e prova una query nel browser, per esempio "item selezionati senza descrizione in italiano".
2. Salvala come `rules/6-nome.rq`, con due righe in testa:
   ```
   # title: Selected items have an Italian description
   # severity: report
   ```
3. `bash scripts/local.sh check`: la nuova regola compare nel rapporto.

Usa `report` finché non sei sicuro che la regola debba bloccare. Ogni riga del risultato conta come una violazione.

## 10. Un nuovo snapshot

Wikidata cambia: per lavorare su dati aggiornati, su GitHub apri **Actions** → *snapshot* → **Run workflow**. Al termine c'è una nuova release, per esempio `snapshot-2027-01-10`. In locale: `bash scripts/local.sh all` prende automaticamente la più recente. Per tornare a una vecchia: `bash scripts/local.sh fetch snapshot-2026-12-21`, poi `check` e `load`.

Con il nuovo snapshot le revisioni fissate nelle patch vengono confrontate con quelle nuove. Il rapporto dice se qualcosa è cambiato.

## 11. Proporre una modifica

Quando una patch o una regola funziona in locale:
- **dal sito GitHub**: *Add file* → *Create new file*, incolla il testo, poi *Propose changes* (crea una pull request);
- **oppure con git**:
  ```bash
  git checkout -b patch-002
  git add patches/patch-002-register-not-catalog.md
  git commit -m "patch-002: register is not a subclass of catalog"
  git push -u origin patch-002
  ```
  Poi su GitHub: *Compare & pull request*.

Il workflow *checks* rifà tutto sullo snapshot più recente e mostra il risultato nella pull request.

## Se qualcosa non va

| Sintomo | Causa probabile | Rimedio |
|---|---|---|
| `Run first: bash scripts/local.sh setup` | ambiente non preparato | `bash scripts/local.sh setup` |
| `Some files like Wikidata dumps contain invalid IRIs…` | è un avviso di Oxigraph | nessuno: non è un errore |
| la pagina `localhost:787x` non si apre | server non avviato, o già occupato | controlla la finestra del server; `Ctrl+C` e riavvia |
| il browser mostra dati vecchi dopo una modifica | i server leggono i database precedenti | ferma i server, `check`, `load`, riavvia |
| `(reasoner skipped: Java or robot.jar missing)` | manca Java | `sudo apt install default-jre`, poi `setup` |
| `$'\r': command not found` | script con fine riga Windows | lavora nella cartella Linux (`~/sa-test-cycle`), non sotto `/mnt/c` |
| hai modificato file per prova e vuoi ripartire | | `git status` mostra cosa è cambiato; `git restore .` annulla le modifiche; i file nuovi si cancellano a mano |
