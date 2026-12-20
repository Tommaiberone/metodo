# <Nome del progetto>

@REGOLE-COMUNI.md

<Una o due frasi: cos'è, per chi, dov'è online. Se il repo è pubblico, scrivilo: niente link privati né dati
personali nei file.>

## Comandi

- Controllo unico, prima di ogni commit e nella pubblicazione automatica: `bash scripts/controlla.sh`
- Sviluppo: `<comando>`
- Pubblicazione: un push sul ramo principale avvia `<workflow>.yml`. <Se esiste un deploy dal computer: quando
  serve e con quale comando.>

## Struttura

- `<cartella>/`: <cosa contiene>

## Dove stanno le cose

<Solo ciò che è diverso da REGOLE-COMUNI. Per esempio: compiti in backlog/tasks/, decisioni in docs/decisioni.md,
registro delle passate in docs/growth-log.md.>

## Aree della passata

<Per esempio: condivisione, scoperta (Google e anteprime), primo minuto, contenuti, affidabilità e telefoni.>

## Protetto

Oltre a quanto dice REGOLE-COMUNI, solo una persona cambia: <infra/, dipendenze, ...>. Deve coincidere con
`protetti` in `.github/workflows/pubblicazione-automatica.yml`.

## Eccezioni a REGOLE-COMUNI

<Per esempio: qui si usa npm; nella sessione con l'utente si fa commit ma non push.>

## Trappole note

- <Cosa è successo, perché, cosa fare la prossima volta.>
