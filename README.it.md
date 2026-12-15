<!-- Grafica: .github/assets/flight/*.svg, generata da .github/scripts/profile_art.py (tema scuro e chiaro, contrasto WCAG AA). -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/boarding-pass-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/boarding-pass-light.svg">
  <img src="./.github/assets/flight/boarding-pass-light.svg" width="900" alt="Carta d'imbarco, volo DEN 777 da Mosca (SVO) a Napoli (NAP). Passeggero: Komarov, Denis. Classe: Java e sicurezza delle applicazioni. Gate: disponibile. Posto: stage, ruolo junior o freelance.">
</picture>

# Precisione di Mosca. Mestiere di Napoli.

Controllo **Tower e Ground** sull'Expert Server di Infinite Flight come specialista IFATC **DENISKOM** e volo su VATSIM. Lì ho imparato a lavorare per procedure: briefing, controllo, collazione, verifica. Scrivo codice allo stesso modo.

Nessun servizio vendeva nello stesso carrello il biglietto del concerto e il disco dell'artista. Ho visto il vuoto, ho formato un team e abbiamo realizzato **[VibeShop](https://github.com/Denis7Kom/website-turbo-layout)**.

Studente di Informatica all'Università di Salerno · Napoli · italiano, inglese, russo

## Traffico

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radar-light.svg">
  <img src="./.github/assets/flight/radar-light.svg" width="900" alt="Radar di avvicinamento all'aeroporto di Napoli, pista 05/23. Ogni traccia è un progetto. VS01 VibeShop: concluso, team lead, Java e MySQL. AU02 Appunti Unisa: concluso, regole di sicurezza Firestore. FD03 FantaD: concluso, accesso e PKCE, React Native e Supabase. AV04 denis-aviation: attivo, progetto personale, WebGL e Firebase. SB05 Spring Boot: in studio, in salita.">
</picture>

| Nominativo | Progetto | Il mio contributo |
|---|---|---|
| VS01 | [VibeShop](https://github.com/Denis7Kom/website-turbo-layout) | Idea e guida del team. Java, JSP, Servlet, MySQL |
| AU02 | [Appunti Unisa](https://github.com/Culobomb-Labs/Study) | Il sistema di segnalazioni: regole Firestore, limite di invio, test delle regole in CI |
| FD03 | [FantaD](https://github.com/fonzorandy03/Fanta_D) | Accesso, ruoli, profilo, inviti alle leghe, recupero password con PKCE. Progetto di team |
| AV04 | [denis-aviation](https://github.com/Denis7Kom/denis-aviation) · [sito](https://denis7kom.github.io/denis-aviation/) | Personale. Aerei 3D in WebGL, Firebase, un Cloudflare Worker per le notifiche Telegram |
| SB05 | Spring Boot | In studio |

## Checklist pre-volo

Ogni voce rimanda al codice in cui l'ho applicata.

- [x] Gli input passano da **query parametrizzate** → [VibeShop `UserDAO`](https://github.com/Denis7Kom/website-turbo-layout/blob/main/VibeShop/src/main/java/model/dao/UserDAO.java)
- [x] Sessione e accesso admin sono **controllati da filtri** → [filtri di VibeShop](https://github.com/Denis7Kom/website-turbo-layout/tree/main/VibeShop/src/main/java/filter)
- [x] I limiti valgono **sul server, non nella pagina**: 5 segnalazioni ogni 12 ore → [`firestore.rules`](https://github.com/Culobomb-Labs/Study/blob/main/firestore.rules)
- [x] Le regole di sicurezza sono **testate in CI** → [`test-report-rules.mjs`](https://github.com/Culobomb-Labs/Study/blob/main/.github/scripts/test-report-rules.mjs)
- [x] Il recupero password **verifica il token** prima di cambiare qualcosa (PKCE) → [recupero in FantaD](https://github.com/fonzorandy03/Fanta_D/blob/main/app/src/account/dao/recuperoCredenzialiDao.ts)
- [x] Le schermate sono **separate per ruolo** → [route di FantaD](https://github.com/fonzorandy03/Fanta_D/blob/main/app/src/components/accesso-routes.tsx)

## Strip di volo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/strips-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/strips-light.svg">
  <img src="./.github/assets/flight/strips-light.svg" width="900" alt="Strip di progresso del volo, riportate nel testo qui sotto.">
</picture>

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radio-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radio-light.svg">
  <img src="./.github/assets/flight/radio-light.svg" width="900" alt="Comunicazione radio con Fiumicino Delivery, trascritta qui sotto.">
</picture>

<details>
<summary>Trascrizione</summary>

**DEN777:** Fiumicino Delivery, DEN777, request IFR clearance to Junior Developer.<br>
**DEL:** DEN777, cleared to Junior Developer via INTERN 1A departure, climb flight level 350, squawk 4721.<br>
**DEN777:** Cleared to Junior Developer via INTERN 1A, flight level 350, squawk 4721, DEN777.

<sub>La fraseologia aeronautica è in inglese, come in volo.</sub>
</details>

**Gate aperto:** stage in Italia, freelance e ruoli internazionali. [Scrivimi su Telegram](https://t.me/dionigi) con il ruolo in due righe.

<sub>[Read in English](./README.md) · [Portfolio](https://denis7kom.github.io/denis-komarov/) · [Riprese con drone e foto](https://denis7kom.github.io/Denis-Komarov-PH/) · Le animazioni si fermano se il sistema chiede di ridurre il movimento.</sub>
