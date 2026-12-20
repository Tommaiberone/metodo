# Metodo

Il modo unico in cui si costruiscono e si fanno crescere i progetti fatti con Claude: regole comuni, pubblicazione
automatica e modelli per partire. Ogni progetto ne tiene una copia delle regole e richiama da qui la pubblicazione.

## Il ciclo di un progetto

```mermaid
flowchart LR
  I[Idea sulla bacheca] --> F[Fabbrica: prima versione]
  F -->|serve di più: dominio, server, app| R[Repo proprio dai modelli]
  F --> S[Passata settimanale]
  R --> S
  S -->|ramo routine/*, commit con pubblica| P[Pubblicazione automatica]
  P -->|controlli, unione, deploy, sito vero| O[Online]
  P -->|rifiutato o annullato| B[Scheda sulla bacheca]
  O --> B
  B -->|risposte, voti, note| S
  U[Sessione con l'utente] -->|commit e push| O
```

1. **Idea.** Nasce sulla bacheca con «Nuovo progetto»: una breve conversazione la trasforma in una scheda.
2. **Prima versione.** La Fabbrica la costruisce in una passata del mercoledì, come pagina statica a costo zero.
3. **Repo proprio.** Quando un progetto ha bisogno di più (dominio, server, app, dati salvati) passa a un repo suo,
   preparato con i modelli di questa cartella (vedi «Nuovo progetto»).
4. **Ogni settimana.** Il mercoledì sera ogni progetto ha la sua passata, a orari diversi. Ognuna legge la bacheca e
   il registro, sceglie un lavoro, lo fa su un ramo `routine/AAAA-MM-GG` e lo pubblica con `[pubblica]`.
5. **Pubblicazione automatica.** `pubblica.yml` rifiuta ciò che richiede una persona, controlla, unisce, pubblica,
   controlla il sito vero e annulla tutto se non sta bene.
6. **Il giorno dopo.** L'utente apre la bacheca: risponde alle domande, vota i prossimi passi, lascia indicazioni. La
   passata successiva le legge per prime.
7. **Sessioni con l'utente.** In qualunque momento, con le regole della «Sessione con l'utente»: commit e push sul
   ramo principale, che pubblica.

## Cosa c'è qui

| File | A cosa serve |
|---|---|
| `REGOLE-COMUNI.md` | Le regole di tutti i progetti. Ogni repo ne ha una copia identica, richiamata dal CLAUDE.md |
| `.github/workflows/pubblica.yml` | La pubblicazione automatica, richiamata da ogni repo |
| `modelli/CLAUDE.md` | Il CLAUDE.md di un repo nuovo: comandi, struttura, aree, protetti, eccezioni, trappole |
| `modelli/controlla.sh` | Il comando di controllo unico, da adattare in `scripts/controlla.sh` |
| `modelli/pubblicazione-automatica.yml` | Il file corto che ogni repo mette in `.github/workflows/` |
| `modelli/REGISTRO.md` | Il registro delle passate |
| `modelli/prompt-passata.md` | Il prompt dell'attività programmata settimanale |
| `strumenti/sincronizza.sh` | Copia le regole nei repo, o controlla che le copie siano uguali |
| `prove/` | Prove della pubblicazione automatica su repo finti |

## Nuovo progetto

1. Crea il repo e copia: `REGOLE-COMUNI.md` nella radice, `modelli/CLAUDE.md` come `CLAUDE.md`,
   `modelli/controlla.sh` come `scripts/controlla.sh`, `modelli/REGISTRO.md` come `REGISTRO.md`,
   `modelli/pubblicazione-automatica.yml` in `.github/workflows/`.
2. Compila il CLAUDE.md: cos'è, comandi, struttura, aree della passata, file protetti, eccezioni.
3. Adatta `scripts/controlla.sh` e verifica che passi.
4. Un workflow che pubblica a ogni push sul ramo principale e accetta `workflow_dispatch`. Entra nel cloud con un
   ruolo senza chiavi, limitato al progetto, e con un allarme di budget.
5. Compila `pubblicazione-automatica.yml`: `protetti` uguale alla sezione «Protetto» del CLAUDE.md, e un
   `controllo-dal-vivo` che verifichi qualcosa di vero sul sito (non solo che risponda).
6. Aggiungi il progetto alla bacheca e crea l'attività programmata dal modello `prompt-passata.md`, il mercoledì sera
   a un orario libero.
7. Prima passata: guardala. La riga del registro e la scheda `done` devono raccontare ciò che è successo davvero.

## Cambiare le regole comuni

1. Modifica `REGOLE-COMUNI.md` qui e aggiorna la data nella riga «Versione».
2. `bash strumenti/sincronizza.sh ../progetto-a ../progetto-b ...` copia il file in tutti i repo.
3. In ogni repo, commit e push con una sessione: è un file protetto, una passata non può cambiarlo.

Il workflow si richiama con il tag `v1`. Una modifica compatibile sposta il tag `v1`; una che cambia gli input crea
`v2`, e i repo passano a `v2` uno alla volta.

## Prove

```
python3 -m unittest discover -s prove -v   # serve PyYAML
actionlint .github/workflows/*.yml modelli/*.yml
```

Girano anche a ogni push, con `.github/workflows/controlla.yml`.
