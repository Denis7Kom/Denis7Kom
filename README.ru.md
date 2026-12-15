<!-- Графика: .github/assets/flight/*.svg, генерирует .github/scripts/profile_art.py (тёмный и светлый дизайн, контраст WCAG AA). -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/boarding-pass-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/boarding-pass-light.svg">
  <img src="./.github/assets/flight/boarding-pass-light.svg" width="900" alt="Посадочный талон, рейс DEN 777 из Москвы (SVO) в Неаполь (NAP). Пассажир: Денис Комаров. Класс: безопасность приложений и безопасный цикл разработки. Выход: открыт для работы. Место: стажировка, junior-роль или фриланс.">
</picture>

# Точность из Москвы. Мастерство из Неаполя.

Я управляю **Tower и Ground** на Expert Server в Infinite Flight как специалист IFATC **DENISKOM** и летаю в VATSIM. Там я научился работать по процедуре: брифинг, проверка, повтор, контроль. Так же я пишу код.

Ни один сервис не продавал билет на концерт и диск артиста в одной корзине. Я увидел этот пробел, собрал команду, и мы сделали **[VibeShop](https://github.com/Denis7Kom/website-turbo-layout)**.

Студент Computer Science в Университете Салерно · Неаполь · итальянский, английский, русский

## Трафик

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radar-light.svg">
  <img src="./.github/assets/flight/radar-light.svg" width="900" alt="Радар захода вокруг аэропорта Неаполя, полоса 05/23. Каждая цель на экране — проект. VS01 VibeShop: завершён, лидер команды, Java и MySQL. AU02 Appunti Unisa: завершён, правила безопасности в Firestore. FD03 FantaD: завершён, вход и PKCE, React Native и Supabase. AV04 denis-aviation: в работе, один, WebGL и Firebase. BN06 BINARIO: завершён, один, гид по поездам Италии на трёх языках, Three.js. SB05 Spring Boot: изучаю, набор высоты.">
</picture>

| Позывной | Проект | Моя часть |
|---|---|---|
| VS01 | [VibeShop](https://github.com/Denis7Kom/website-turbo-layout) | Идея и лидерство в команде. Java, JSP, Servlets, MySQL |
| AU02 | [Appunti Unisa](https://github.com/Culobomb-Labs/Study) | Система жалоб (segnalazioni): правила Firestore, лимит отправки, тесты правил в CI |
| FD03 | [FantaD](https://github.com/fonzorandy03/Fanta_D) | Вход, роли, профиль, приглашения в лиги, восстановление пароля через PKCE. Командный проект |
| AV04 | [denis-aviation](https://github.com/Denis7Kom/denis-aviation) · [сайт](https://denis7kom.github.io/denis-aviation/) | Один. 3D-самолёты на WebGL, Firebase, Cloudflare Worker для уведомлений в Telegram |
| BN06 | [BINARIO](https://github.com/Denis7Kom/trains_it) · [сайт](https://denis7kom.github.io/trains_it/?lang=ru) | Один. Гид по поездам Италии на русском, английском и итальянском, Three.js, проверки в GitHub Actions |
| SB05 | Spring Boot | Изучаю сейчас |

## Допуски

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/ratings-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/ratings-light.svg">
  <img src="./.github/assets/flight/ratings-light.svg" width="900" alt="Допуски. Допущен, использую в проектах: Java, JSP и Servlets, MySQL, HTML, CSS, JavaScript, TypeScript, React Native, Firebase, Supabase, Git и GitHub Actions. Безопасность, сделано в коде: параметризованные SQL-запросы, фильтры доступа, маршруты по ролям, правила Firestore, восстановление через PKCE, тесты правил в CI. Сети: опыт сисадмина. В обучении: Spring Boot, DevSecOps, DevOps, пентест, SOC, compliance.">
</picture>

Мой фокус: безопасная разработка приложений и сайтов и создание систем защиты. Доказательства по каждому пункту безопасности в чеклисте ниже.

<sub>Где это в коде: [VibeShop](https://github.com/Denis7Kom/website-turbo-layout) (Java, JSP, MySQL, фильтры) · [FantaD](https://github.com/fonzorandy03/Fanta_D) (TypeScript, React Native, Supabase, PKCE) · [Appunti Unisa](https://github.com/Culobomb-Labs/Study) (Firebase, правила Firestore, тесты в Actions) · [denis-aviation](https://github.com/Denis7Kom/denis-aviation) (JS, WebGL)</sub>

## Предполётный чеклист

Каждый пункт ведёт на код, где я это сделал.

- [x] Ввод идёт через **параметризованные запросы** → [VibeShop `UserDAO`](https://github.com/Denis7Kom/website-turbo-layout/blob/main/VibeShop/src/main/java/model/dao/UserDAO.java)
- [x] Сессию и доступ админа **проверяют фильтры** → [фильтры VibeShop](https://github.com/Denis7Kom/website-turbo-layout/tree/main/VibeShop/src/main/java/filter)
- [x] Лимиты действуют **на сервере, а не на странице**: 5 жалоб за 12 часов → [`firestore.rules`](https://github.com/Culobomb-Labs/Study/blob/main/firestore.rules)
- [x] Правила безопасности **проверяются тестами в CI** → [`test-report-rules.mjs`](https://github.com/Culobomb-Labs/Study/blob/main/.github/scripts/test-report-rules.mjs)
- [x] Сброс пароля **проверяет токен**, прежде чем что-то менять (PKCE) → [восстановление в FantaD](https://github.com/fonzorandy03/Fanta_D/blob/main/app/src/account/dao/recuperoCredenzialiDao.ts)
- [x] Экраны **разделены по ролям** → [маршруты FantaD](https://github.com/fonzorandy03/Fanta_D/blob/main/app/src/components/accesso-routes.tsx)

## Доска стрипов

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/strips-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/strips-light.svg">
  <img src="./.github/assets/flight/strips-light.svg" width="900" alt="Полётные стрипы, их текст приведён ниже.">
</picture>

<details>
<summary>Текстовая версия стрипов</summary>

- **Infinite Flight:** специалист IFATC DENISKOM, Expert Server, Tower и Ground, более 1250 часов налёта.
- **Обучение ATC:** VATITA, IFATC и ATCMH. Approach, Departure и Center в процессе обучения. Более 7800 часов на контроле.
- **VATSIM:** пилот, CMEL через VATRUS и VATSTAR, приборный рейтинг M2, океаническая подготовка, более 400 часов.
- **MSFS 2020:** 1830 часов. Fenix, PMDG, FBW. Также летаю в IVAO.
- **Бортовой журнал (Volanta):** 246 часов записано, 53 рейса, 68 аэропортов.

Подробнее на [denis-aviation](https://denis7kom.github.io/denis-aviation/#atc).
</details>

## Разрешение

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/radio-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/radio-light.svg">
  <img src="./.github/assets/flight/radio-light.svg" width="900" alt="Радиообмен с Fiumicino Delivery, расшифровка ниже.">
</picture>

<details>
<summary>Расшифровка</summary>

**DEN777:** Fiumicino Delivery, DEN777, request IFR clearance to Junior Developer.<br>
**DEL:** DEN777, cleared to Junior Developer via INTERN 1A departure, climb flight level 350, squawk 4721.<br>
**DEN777:** Cleared to Junior Developer via INTERN 1A, flight level 350, squawk 4721, DEN777.

<sub>Авиационная фразеология на английском, как в реальном эфире. По-русски: «Запрашиваю разрешение по ППП до Junior Developer». «Разрешено до Junior Developer через выход INTERN 1A, набор эшелона 350, код ответчика 4721».</sub>
</details>

## Полётные данные

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/metar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/metar-light.svg">
  <img src="./.github/assets/flight/metar-light.svg" width="900" alt="Погода в Неаполе Каподикино (LIRN) в реальном времени: последний METAR с ветром, видимостью, температурой, давлением и категорией полёта. Обновляется каждые 6 часов.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api?username=Denis7Kom&amp;show_icons=true&amp;hide_rank=true&amp;bg_color=0E0B0C&amp;title_color=F2B33D&amp;text_color=F4ECE2&amp;icon_color=2FE6D6&amp;border_color=2A2224&amp;border_radius=10&amp;disable_animations=true&amp;locale=ru">
  <source media="(prefers-color-scheme: light)" srcset="https://github-readme-stats.vercel.app/api?username=Denis7Kom&amp;show_icons=true&amp;hide_rank=true&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=ru">
  <img src="https://github-readme-stats.vercel.app/api?username=Denis7Kom&amp;show_icons=true&amp;hide_rank=true&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=ru" width="470" alt="Статистика GitHub: звёзды, коммиты за год, pull request, issue, вклад в проекты">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api/top-langs/?username=Denis7Kom&amp;layout=compact&amp;langs_count=6&amp;bg_color=0E0B0C&amp;title_color=F2B33D&amp;text_color=F4ECE2&amp;icon_color=2FE6D6&amp;border_color=2A2224&amp;border_radius=10&amp;disable_animations=true&amp;locale=ru">
  <source media="(prefers-color-scheme: light)" srcset="https://github-readme-stats.vercel.app/api/top-langs/?username=Denis7Kom&amp;layout=compact&amp;langs_count=6&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=ru">
  <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=Denis7Kom&amp;layout=compact&amp;langs_count=6&amp;bg_color=FBF7F1&amp;title_color=7A4A00&amp;text_color=1B1416&amp;icon_color=0A6F69&amp;border_color=E2D6C6&amp;border_radius=10&amp;disable_animations=true&amp;locale=ru" width="340" alt="Самые используемые языки в публичных репозиториях">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-trophies.vercel.app/?username=Denis7Kom&amp;theme=onedark&amp;column=4&amp;margin-w=6&amp;no-frame=true&amp;no-bg=true&amp;title=Commits%2CPullRequest%2CIssues%2CRepositories">
  <source media="(prefers-color-scheme: light)" srcset="https://github-trophies.vercel.app/?username=Denis7Kom&amp;theme=flat&amp;column=4&amp;margin-w=6&amp;no-frame=true&amp;no-bg=true&amp;title=Commits%2CPullRequest%2CIssues%2CRepositories">
  <img src="https://github-trophies.vercel.app/?username=Denis7Kom&amp;theme=flat&amp;column=4&amp;margin-w=6&amp;no-frame=true&amp;no-bg=true&amp;title=Commits%2CPullRequest%2CIssues%2CRepositories" width="580" alt="Трофеи GitHub за коммиты, pull request, issue и репозитории">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/assets/flight/skyline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./.github/assets/flight/skyline-light.svg">
  <img src="./.github/assets/flight/skyline-light.svg" width="900" alt="Skyline вклада: изометрический вид публичного календаря вклада. Чем выше колонка, тем больше вклада в этот день.">
</picture>

<sub>[Календарь вклада](https://github.com/Denis7Kom) · [3D-модель](./.github/assets/cinema/skyline.stl) · [gh-skyline](https://github.com/github/gh-skyline)</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://quotes-github-readme.vercel.app/api?type=horizontal&amp;theme=dark&amp;backgroundColor=0E0B0C&amp;quoteColor=F4ECE2&amp;authorColor=F2B33D&amp;symbolColor=2FE6D6">
  <source media="(prefers-color-scheme: light)" srcset="https://quotes-github-readme.vercel.app/api?type=horizontal&amp;theme=light&amp;backgroundColor=FBF7F1&amp;quoteColor=1B1416&amp;authorColor=7A4A00&amp;symbolColor=0A6F69">
  <img src="https://quotes-github-readme.vercel.app/api?type=horizontal&amp;theme=light&amp;backgroundColor=FBF7F1&amp;quoteColor=1B1416&amp;authorColor=7A4A00&amp;symbolColor=0A6F69" width="600" alt="Случайная цитата дня">
</picture>

**Выход открыт:** стажировки в Италии, фриланс и международные роли. [Напишите мне в Telegram](https://t.me/dionigi) о роли в двух строках.

<sub>[Read in English](./README.md) · [Leggi in italiano](./README.it.md) · [Портфолио](https://denis7kom.github.io/denis-komarov/) · [Съёмка с дрона и фото](https://denis7kom.github.io/Denis-Komarov-PH/) · Анимации останавливаются, если система просит уменьшить движение.</sub>
