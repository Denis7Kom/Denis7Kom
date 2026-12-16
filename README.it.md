<!-- Grafica: .github/assets/flight/*.svg, generata da .github/scripts/profile_art.py (tema scuro e chiaro, contrasto WCAG AA). -->

<a href="./.github/assets/flight/boarding-pass-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/boarding-pass-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/boarding-pass-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/boarding-pass-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/boarding-pass-light.svg">
  <img src="./.github/assets/flight/boarding-pass-light.svg" width="900" alt="Carta d'imbarco, volo DEN7BEST da Mosca (SVO) a Napoli (NAP). Passeggero: Denis Komarov. Classe: sicurezza delle applicazioni e ciclo di sviluppo sicuro. Gate: disponibile. Posto: stage, ruolo junior o freelance.">
</picture></a>

# Precisione di Mosca. Mestiere di Napoli.

Controllo **Tower e Ground** sull'Expert Server di Infinite Flight come specialista IFATC **DENISKOM** e volo su VATSIM. Lì ho imparato a lavorare per procedure: briefing, controllo, collazione, verifica. Scrivo codice allo stesso modo.

Nessun servizio vendeva nello stesso carrello il biglietto del concerto e il disco dell'artista. Ho visto il vuoto, ho formato un team e abbiamo realizzato **[VibeShop](https://github.com/Denis7Kom/website-turbo-layout)**.

Studente di Informatica all'Università di Salerno · Napoli · italiano, inglese, russo

## Traffico

<a href="./.github/assets/flight/radar-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/radar-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/radar-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radar-light.svg">
  <img src="./.github/assets/flight/radar-light.svg" width="900" alt="Radar di avvicinamento all'aeroporto di Napoli, pista 05/23. Ogni traccia è un progetto; più è vicina all'aeroporto, più è recente il mio lavoro (anelli a 1, 2, 4 e 8 mesi). VS01 VibeShop: concluso, team lead, Java e MySQL. AU02 Appunti Unisa: concluso, regole di sicurezza Firestore. FD03 FantaD: concluso, accesso e PKCE, React Native e Supabase. AV04 denis-aviation: attivo, progetto personale, WebGL e Firebase. BN06 BINARIO: concluso, progetto personale, guida ai treni italiani in tre lingue, Three.js. SB05 Spring Boot: in studio, in salita.">
</picture></a>

| Nominativo | Progetto | Il mio contributo |
|---|---|---|
| VS01 | [VibeShop](https://github.com/Denis7Kom/website-turbo-layout) | Idea e guida del team. Java, JSP, Servlet, MySQL |
| AU02 | [Appunti Unisa](https://github.com/Culobomb-Labs/Study) | Il sistema di segnalazioni: regole Firestore, limite di invio, test delle regole in CI |
| FD03 | [FantaD](https://github.com/fonzorandy03/Fanta_D) | Accesso, ruoli, profilo, inviti alle leghe, recupero password con PKCE. Progetto di team |
| AV04 | [denis-aviation](https://github.com/Denis7Kom/denis-aviation) · [sito](https://denis7kom.github.io/denis-aviation/) | Personale. Aerei 3D in WebGL, Firebase, un Cloudflare Worker per le notifiche Telegram |
| BN06 | [BINARIO](https://github.com/Denis7Kom/trains_it) · [sito](https://denis7kom.github.io/trains_it/it/) | Personale. Guida ai treni italiani in russo, inglese e italiano, Three.js, controlli in GitHub Actions |
| SB05 | Spring Boot | In studio |

## Abilitazioni

<a href="./.github/assets/flight/ratings-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/ratings-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/ratings-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/ratings-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/ratings-light.svg">
  <img src="./.github/assets/flight/ratings-light.svg" width="900" alt="Abilitazioni. Abilitato, usato nei progetti: Java, JSP e Servlet, MySQL, HTML, CSS, JavaScript, TypeScript, React Native, Firebase, Supabase, Git e GitHub Actions. Sicurezza, nel codice: SQL parametrizzato, filtri di accesso, route per ruolo, regole Firestore, recupero con PKCE, test delle regole in CI. Reti: esperienza da sistemista. In addestramento: Spring Boot, DevSecOps, DevOps, penetration testing, SOC, compliance.">
</picture></a>

Il mio focus: sviluppo sicuro di applicazioni e siti e realizzazione di sistemi di protezione. Le prove di ogni voce di sicurezza sono nella checklist qui sotto.

<sub>Dove si trova nel codice: [VibeShop](https://github.com/Denis7Kom/website-turbo-layout) (Java, JSP, MySQL, filtri) · [FantaD](https://github.com/fonzorandy03/Fanta_D) (TypeScript, React Native, Supabase, PKCE) · [Appunti Unisa](https://github.com/Culobomb-Labs/Study) (Firebase, regole Firestore, test in Actions) · [denis-aviation](https://github.com/Denis7Kom/denis-aviation) (JS, WebGL)</sub>

## Checklist pre-volo

Ogni voce rimanda al codice in cui l'ho applicata.

- [x] Gli input passano da **query parametrizzate** → [VibeShop `UserDAO`](https://github.com/Denis7Kom/website-turbo-layout/blob/main/VibeShop/src/main/java/model/dao/UserDAO.java)
- [x] Sessione e accesso admin sono **controllati da filtri** → [filtri di VibeShop](https://github.com/Denis7Kom/website-turbo-layout/tree/main/VibeShop/src/main/java/filter)
- [x] I limiti valgono **sul server, non nella pagina**: 5 segnalazioni ogni 12 ore → [`firestore.rules`](https://github.com/Culobomb-Labs/Study/blob/main/firestore.rules)
- [x] Le regole di sicurezza sono **testate in CI** → [`test-report-rules.mjs`](https://github.com/Culobomb-Labs/Study/blob/main/.github/scripts/test-report-rules.mjs)
- [x] Il recupero password **verifica il token** prima di cambiare qualcosa (PKCE) → [recupero in FantaD](https://github.com/fonzorandy03/Fanta_D/blob/main/app/src/account/dao/recuperoCredenzialiDao.ts)
- [x] Le schermate sono **separate per ruolo** → [route di FantaD](https://github.com/fonzorandy03/Fanta_D/blob/main/app/src/components/accesso-routes.tsx)

## Strip di volo

<a href="./.github/assets/flight/strips-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/strips-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/strips-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/strips-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/strips-light.svg">
  <img src="./.github/assets/flight/strips-light.svg" width="900" alt="Strip di progresso del volo, riportate nel testo qui sotto.">
</picture></a>

<details>
<summary>Versione testuale delle strip</summary>

- **Infinite Flight:** specialista IFATC DENISKOM, Expert Server, Tower e Ground, oltre 1250 ore di volo.
- **Formazione ATC:** VATITA, IFATC e ATCMH. Approach, Departure e Center in formazione. Oltre 7800 ore di controllo.
- **VATSIM:** pilota, CMEL con VATRUS e VATSTAR, abilitazione strumentale M2, formazione oceanica, oltre 400 ore.
- **MSFS 2020:** 1830 ore. Fenix, PMDG, FBW. Anche su IVAO.
- **Diario di volo (Volanta):** 246 ore registrate, 53 voli, 68 aeroporti.

Di più su [denis-aviation](https://denis7kom.github.io/denis-aviation/#atc).
</details>

## Autorizzazione

<a href="./.github/assets/flight/radio-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/radio-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/radio-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radio-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radio-light.svg">
  <img src="./.github/assets/flight/radio-light.svg" width="900" alt="Comunicazione radio con Fiumicino Delivery, trascritta qui sotto.">
</picture></a>

<details>
<summary>Trascrizione</summary>

**DEN7BEST:** Fiumicino Delivery, DEN7BEST, request IFR clearance to Junior Developer.<br>
**DEL:** DEN7BEST, cleared to Junior Developer via INTERN 1A departure, climb flight level 350, squawk 4721.<br>
**DEN7BEST:** Cleared to Junior Developer via INTERN 1A, flight level 350, squawk 4721, DEN7BEST.

<sub>La fraseologia aeronautica è in inglese, come in volo.</sub>
</details>

## Dati di volo

<a href="./.github/assets/flight/metar-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/metar-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/metar-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/metar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/metar-light.svg">
  <img src="./.github/assets/flight/metar-light.svg" width="900" alt="Meteo in tempo reale a Napoli Capodichino (LIRN): l'ultimo METAR con vento, visibilità, temperatura, pressione e categoria di volo. Aggiornato ogni 6 ore.">
</picture></a>

<a href="./.github/assets/flight/logbook-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/logbook-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/logbook-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/logbook-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/logbook-light.svg">
  <img src="./.github/assets/flight/logbook-light.svg" width="900" alt="Diario di bordo degli ultimi 12 mesi: contributi, commit, pull request, issue, stelle e repository pubblici, con la ripartizione dei linguaggi nei repository pubblici. Aggiornato ogni 6 ore.">
</picture></a>

<a href="./.github/assets/flight/skyline-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/skyline-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/skyline-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/skyline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/skyline-light.svg">
  <img src="./.github/assets/flight/skyline-light.svg" width="900" alt="Skyline dei contributi: vista isometrica del calendario pubblico dei contributi. Colonne più alte, più contributi.">
</picture></a>

<sub>[Calendario dei contributi](https://github.com/Denis7Kom) · [Modello 3D](./.github/assets/cinema/skyline.stl) · [gh-skyline](https://github.com/github/gh-skyline)</sub>

<a href="./.github/assets/flight/atis-light.svg" title="Open the image: the animation plays again"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./.github/assets/flight/atis-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="./.github/assets/flight/atis-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/atis-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/atis-light.svg">
  <img src="./.github/assets/flight/atis-light.svg" width="900" alt="Citazione del giorno come bollettino ATIS di Napoli. Ogni giorno una nuova citazione e una nuova lettera ATIS.">
</picture></a>

**Gate aperto:** stage in Italia, freelance e ruoli internazionali. [Scrivimi su Telegram](https://t.me/dionigi) con il ruolo in due righe.

<sub>[Read in English](./README.md) · [Читать по-русски](./README.ru.md) · [Portfolio](https://denis7kom.github.io/denis-komarov/) · [Riprese con drone e foto](https://denis7kom.github.io/Denis-Komarov-PH/) · Le animazioni si fermano se il sistema chiede di ridurre il movimento.</sub>
