# digistorehub.app — sito DIGISTORE Hub FZ-LLC

Sito statico in 4 lingue (inglese `/`, italiano `/it/`, spagnolo `/es/`, cinese `/zh/`) con form contatti salvato su Supabase.

## Struttura

```
docs/            ← il sito pubblicato da GitHub Pages (generato da build.py)
  index.html     inglese
  it/index.html  italiano
  es/index.html  spagnolo
  zh/index.html  cinese
  assets/fonts/  font Archivo (self-hosted, niente Google Fonts → ok anche in Cina e GDPR)
  CNAME          dominio per GitHub Pages
.github/workflows/keepalive.yml   tiene sveglio Supabase (vedi sotto)
src/i18n/*.json  tutti i testi, una lingua per file
src/styles.css   stile
src/app.js       slider, menu, schede, form
build.py         rigenera docs/ dai sorgenti
```

## Modificare testi, telefono, WhatsApp

1. Testi: modifica `src/i18n/en.json`, `it.json`, `es.json`, `zh.json` (stessa struttura in tutti e quattro).
2. Telefono / WhatsApp / email: in cima a `build.py`, blocco `CONFIG` (`phone` e `whatsapp` vuoti = non mostrati).
3. Rigenera: `python3 build.py` → aggiorna `docs/`, poi commit e push: GitHub Pages pubblica da solo.

## Pubblicare con GitHub Pages (come corsiblsdsardegna.it)

Supabase non ospita pagine HTML sul suo dominio: Supabase fa da backend (form), il sito va su GitHub Pages (gratis, HTTPS incluso).

Repository: `hermesgroupcagliari/digistorehub`.

1. Repo → Settings → Pages → Source: *Deploy from a branch*, branch `main`, cartella `/docs`.
2. Custom domain: `digistorehub.app` → Save. Quando il DNS è propagato, spunta **Enforce HTTPS**.
   Nota: `.app` funziona **solo in HTTPS** (i browser lo impongono): il sito si apre appena GitHub ha emesso il certificato, di solito entro un'ora dalla propagazione DNS.

## DNS su Namecheap

Domain List → digistorehub.app → Manage → **Advanced DNS**:

- elimina i record di parcheggio (CNAME `www` → parkingpage, URL Redirect `@`)
- aggiungi:

| Tipo  | Host | Valore                          |
|-------|------|---------------------------------|
| A     | @    | 185.199.108.153                 |
| A     | @    | 185.199.109.153                 |
| A     | @    | 185.199.110.153                 |
| A     | @    | 185.199.111.153                 |
| CNAME | www  | hermesgroupcagliari.github.io.  |

(sostituisci `hermesgroupcagliari` con l'account GitHub che usi)

## Email info@digistorehub.app

Il sito mostra `info@digistorehub.app`: va attivata una casella (Namecheap Private Email) oppure un inoltro gratuito
(Advanced DNS → Mail Settings → Email Forwarding → `info` → tua email).

## Dove arrivano le richieste

Supabase → progetto **digistorehub** → Table Editor → tabella `contact_requests`.
Colonne utili: `inquiry_type` (buy/sell/retire/partnership), `credit_types`, `volume_tco2e`, `vintage`, `language`, `status` (new → contacted → qualified → closed / spam), `notes` per gli appunti interni.

Sicurezza: dal sito si può solo **inserire** una richiesta (con consenso privacy obbligatorio). Nessuno può leggerle, modificarle o cancellarle senza accesso al pannello Supabase.

## Piano gratuito Supabase: pausa dopo 7 giorni

I progetti Free vengono messi in pausa dopo una settimana senza attività sul database: in pausa il form non salva.
Il file `.github/workflows/keepalive.yml` chiama la funzione `ping()` ogni 3 giorni. GitHub può disattivare i workflow pianificati
dopo 60 giorni senza commit: in quel caso riattivalo da repo → Actions. In alternativa passa al piano Pro (nessuna pausa).

## Foto

Foto da Unsplash (licenza Unsplash: uso commerciale gratuito), caricate dal loro CDN. Per sostituirle cambia gli ID `photo-…` in `build.py` (`HERO` e `PHOTOS`).

## Da far verificare

L'informativa privacy (in tutte e 3 le lingue) è un testo base: falla controllare da un consulente prima della messa online.
