<!-- Grafica: .github/assets/flight/*.svg, generata da .github/scripts/profile_art.py (tema scuro e chiaro, contrasto WCAG AA). -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/boarding-pass-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/boarding-pass-light.svg">
  <img src="./.github/assets/flight/boarding-pass-light.svg" width="900" alt="Carta d'imbarco, volo DEN 777 da Mosca (SVO) a Napoli (NAP). Passeggero: Denis Komarov. Classe: sicurezza delle applicazioni e ciclo di sviluppo sicuro. Gate: disponibile. Posto: stage, ruolo junior o freelance.">
</picture>

# Precisione di Mosca. Mestiere di Napoli.

Controllo **Tower e Ground** sull'Expert Server di Infinite Flight come specialista IFATC **DENISKOM** e volo su VATSIM. Lì ho imparato a lavorare per procedure: briefing, controllo, collazione, verifica. Scrivo codice allo stesso modo.

Nessun servizio vendeva nello stesso carrello il biglietto del concerto e il disco dell'artista. Ho visto il vuoto, ho formato un team e abbiamo realizzato **[VibeShop](https://github.com/Denis7Kom/website-turbo-layout)**.

Studente di Informatica all'Università di Salerno · Napoli · italiano, inglese, russo

## Traffico

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radar-light.svg">
  <img src="./.github/assets/flight/radar-light.svg" width="900" alt="Radar di avvicinamento all'aeroporto di Napoli, pista 05/23. Ogni traccia è un progetto. VS01 VibeShop: concluso, team lead, Java e MySQL. AU02 Appunti Unisa: concluso, regole di sicurezza Firestore. FD03 FantaD: concluso, accesso e PKCE, React Native e Supabase. AV04 denis-aviation: attivo, progetto personale, WebGL e Firebase. BN06 BINARIO: concluso, progetto personale, guida ai treni italiani in tre lingue, Three.js. SB05 Spring Boot: in studio, in salita.">
</picture>

| Nominativo | Progetto | Il mio contributo |
|---|---|---|
| VS01 | [VibeShop](https://github.com/Denis7Kom/website-turbo-layout) | Idea e guida del team. Java, JSP, Servlet, MySQL |
| AU02 | [Appunti Unisa](https://github.com/Culobomb-Labs/Study) | Il sistema di segnalazioni: regole Firestore, limite di invio, test delle regole in CI |
| FD03 | [FantaD](https://github.com/fonzorandy03/Fanta_D) | Accesso, ruoli, profilo, inviti alle leghe, recupero password con PKCE. Progetto di team |
| AV04 | [denis-aviation](https://github.com/Denis7Kom/denis-aviation) · [sito](https://denis7kom.github.io/denis-aviation/) | Personale. Aerei 3D in WebGL, Firebase, un Cloudflare Worker per le notifiche Telegram |
| BN06 | [BINARIO](https://github.com/Denis7Kom/trains_it) · [sito](https://denis7kom.github.io/trains_it/it/) | Personale. Guida ai treni italiani in russo, inglese e italiano, Three.js, controlli in GitHub Actions |
| SB05 | Spring Boot | In studio |

## Abilitazioni

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/ratings-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/ratings-light.svg">
  <img src="./.github/assets/flight/ratings-light.svg" width="900" alt="Abilitazioni. Abilitato, usato nei progetti: Java, JSP e Servlet, MySQL, HTML, CSS, JavaScript, TypeScript, React Native, Firebase, Supabase, Git e GitHub Actions. Sicurezza, nel codice: SQL parametrizzato, filtri di accesso, route per ruolo, regole Firestore, recupero con PKCE, test delle regole in CI. Reti: esperienza da sistemista. In addestramento: Spring Boot, DevSecOps, DevOps, penetration testing, SOC, compliance.">
</picture>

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

## Dati di volo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/metar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/metar-light.svg">
  <img src="./.github/assets/flight/metar-light.svg" width="900" alt="Meteo in tempo reale a Napoli Capodichino (LIRN): l'ultimo METAR con vento, visibilità, temperatura, pressione e categoria di volo. Aggiornato ogni 6 ore.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api?username=Denis7Kom&amp;show_icons=true&amp;hide_rank=true&amp;bg_color=0E0B0C&amp;title_color=F2B33D&amp;text_color=F4ECE2&amp;icon_color=2FE6D6&amp;border_color=2A2224&amp;border_radius=10&amp;disable_animations=true&amp;locale=it">
  <source media="(prefers-color-scheme: light)" srcset="https://github-readme-stats.vercel.app/api?username=Denis7Kom&amp;show_icons=true&amp;hide_rank=true&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=it">
  <img src="https://github-readme-stats.vercel.app/api?username=Denis7Kom&amp;show_icons=true&amp;hide_rank=true&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=it" width="470" alt="Statistiche GitHub: stelle, commit dell'ultimo anno, pull request, issue, contributi">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api/top-langs/?username=Denis7Kom&amp;layout=compact&amp;langs_count=6&amp;bg_color=0E0B0C&amp;title_color=F2B33D&amp;text_color=F4ECE2&amp;icon_color=2FE6D6&amp;border_color=2A2224&amp;border_radius=10&amp;disable_animations=true&amp;locale=it">
  <source media="(prefers-color-scheme: light)" srcset="https://github-readme-stats.vercel.app/api/top-langs/?username=Denis7Kom&amp;layout=compact&amp;langs_count=6&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=it">
  <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=Denis7Kom&amp;layout=compact&amp;langs_count=6&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=it" width="340" alt="Linguaggi più usati nei repository pubblici">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-trophies.vercel.app/?username=Denis7Kom&amp;theme=onedark&amp;column=4&amp;margin-w=6&amp;no-frame=true&amp;no-bg=true&amp;title=Commits%2CPullRequest%2CIssues%2CRepositories">
  <source media="(prefers-color-scheme: light)" srcset="https://github-trophies.vercel.app/?username=Denis7Kom&amp;theme=flat&amp;column=4&amp;margin-w=6&amp;no-frame=true&amp;no-bg=true&amp;title=Commits%2CPullRequest%2CIssues%2CRepositories">
  <img src="https://github-trophies.vercel.app/?username=Denis7Kom&amp;theme=flat&amp;column=4&amp;margin-w=6&amp;no-frame=true&amp;no-bg=true&amp;title=Commits%2CPullRequest%2CIssues%2CRepositories" width="580" alt="Trofei GitHub per commit, pull request, issue e repository">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/skyline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/skyline-light.svg">
  <img src="./.github/assets/flight/skyline-light.svg" width="900" alt="Skyline dei contributi: vista isometrica del calendario pubblico dei contributi. Colonne più alte, più contributi.">
</picture>

<sub>[Calendario dei contributi](https://github.com/Denis7Kom) · [Modello 3D](./.github/assets/cinema/skyline.stl) · [gh-skyline](https://github.com/github/gh-skyline)</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://quotes-github-readme.vercel.app/api?type=horizontal&amp;theme=dark&amp;backgroundColor=0E0B0C&amp;quoteColor=F4ECE2&amp;authorColor=F2B33D&amp;symbolColor=2FE6D6">
  <source media="(prefers-color-scheme: light)" srcset="https://quotes-github-readme.vercel.app/api?type=horizontal&amp;theme=light&amp;backgroundColor=FBF7F1&amp;quoteColor=1B1416&amp;authorColor=7A4A00&amp;symbolColor=0A6F69">
  <img src="https://quotes-github-readme.vercel.app/api?type=horizontal&amp;theme=light&amp;backgroundColor=FBF7F1&amp;quoteColor=1B1416&amp;authorColor=7A4A00&amp;symbolColor=0A6F69" width="600" alt="Citazione casuale del giorno">
</picture>

**Gate aperto:** stage in Italia, freelance e ruoli internazionali. [Scrivimi su Telegram](https://t.me/dionigi) con il ruolo in due righe.

<sub>[Read in English](./README.md) · [Читать по-русски](./README.ru.md) · [Portfolio](https://denis7kom.github.io/denis-komarov/) · [Riprese con drone e foto](https://denis7kom.github.io/Denis-Komarov-PH/) · Le animazioni si fermano se il sistema chiede di ridurre il movimento.</sub>
