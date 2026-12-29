<h1>
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/header-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/header-dark.svg">
    <img src="assets/portfolio/header-dark.svg" width="820" alt="Bagdan Gafurov">
  </picture>
</h1>

**Junior AI Developer · AI Agents & Web Integrations**

I study software engineering at the University of Science and Advanced Technology (USAT) in Tashkent, Uzbekistan. At Vevivo Studio, I define product workflows, write scenarios for AI assistants, and test how they work on the website and in Telegram.

[Selected projects](#selected-projects) · [29-second demo](https://github.com/popa-vevivo/popa-vevivo/blob/main/assets/demo/studio-agents-walkthrough.gif) · [Live studio](https://vevivo.cc.cd/?lang=en) · [Contact](#contact) · [Dashboard](#developer-dashboard)

## Selected Projects

<h3>
  <a href="https://github.com/popa-vevivo/vevivo-studio-agents">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/agents-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/agents-dark.svg">
      <img src="assets/portfolio/agents-dark.svg" width="820" alt="Vevivo Studio Agents">
    </picture>
  </a>
</h3>

The intake assistant turns a client conversation into a brief and an estimate. Clients can continue in Telegram. A separate tool filters duplicate project listings and drafts replies for review.

[Open the demo at full size](https://github.com/popa-vevivo/popa-vevivo/blob/main/assets/demo/studio-agents-walkthrough.gif) · [See a sample chat](#project-walkthroughs)

<a href="https://github.com/popa-vevivo/popa-vevivo/blob/main/assets/demo/studio-agents-walkthrough.gif">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/demo/studio-agents-poster.jpg">
    <img src="assets/demo/studio-agents-walkthrough.gif" width="600" alt="Screen recording of the intake assistant, saved brief, and submitted client request">
  </picture>
</a>

The screen demo uses the local preview with fictional data. It follows the conversation, the saved brief, and the client's submitted request. [MP4 file](https://github.com/popa-vevivo/popa-vevivo/blob/main/assets/demo/studio-agents-demo.mp4)

**My contribution**  
I wrote intake scenarios and tested them from a second account. I found a loop on answers like “one month” and verified the updates to deadline handling and contact details on submitted briefs.

JavaScript · Node.js · Telegram Bot API  
[Run the local demo](https://github.com/popa-vevivo/vevivo-studio-agents#quick-demo) · [View tests](https://github.com/popa-vevivo/vevivo-studio-agents/blob/main/test/agents.test.mjs)

<h3>
  <a href="https://github.com/popa-vevivo/Vevivo-Studio">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/studio-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/studio-dark.svg">
      <img src="assets/portfolio/studio-dark.svg" width="820" alt="Vevivo Studio">
    </picture>
  </a>
</h3>

A studio website with live estimates, project requests, and a workspace for messages, files, and design review.

**My contribution**  
I defined requirements for the estimator and client workspace, reviewed the request flow, and reported issues with submissions, navigation, and theme switching.

JavaScript · Cloudflare Workers · D1 · R2 · Telegram Bot API  
[Read the case study](https://github.com/popa-vevivo/Vevivo-Studio/blob/main/docs/case-study.md) · [Open the site](https://vevivo.cc.cd/?lang=en) · [View CI](https://github.com/popa-vevivo/Vevivo-Studio/actions/workflows/ci.yml)

<h3>
  <a href="https://github.com/popa-vevivo/FinanceFlow">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/finance-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/finance-dark.svg">
      <img src="assets/portfolio/finance-dark.svg" width="820" alt="FinanceFlow">
    </picture>
  </a>
</h3>

A desktop app for tracking income, expenses, and savings goals, with local category suggestions, currency conversion, and Excel reports.

**My contribution**  
I defined the daily tracking workflow, reviewed how the app fit day-to-day use, and specified a Windows installer so it could be installed directly.

Python · CustomTkinter · SQLite · Matplotlib · openpyxl  
[Try the Excel demo](https://github.com/popa-vevivo/FinanceFlow#quick-demo) · [Windows installer](https://github.com/popa-vevivo/FinanceFlow/releases/latest)

## Project Walkthroughs

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/intake-flow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/intake-flow-dark.svg">
  <img src="assets/portfolio/intake-flow-dark.svg" width="820" alt="Vevivo Studio intake workflow: a client message becomes a brief and an estimate">
</picture>

<details>
<summary><strong>Open the Studio Agents chat demo</strong></summary>

**Client:** I need a landing page for a coffee shop.  
**Assistant:** What sections or features do you need?  
**Client:** A menu and a contact form.  
**Assistant:** When do you need it?  
**Client:** No deadline.

**Demo result:** A landing-page brief with a menu, a contact form, and a preliminary estimate of **480,000 UZS**.

[Run the demo](https://github.com/popa-vevivo/vevivo-studio-agents#quick-demo) · [See the scenario tests](https://github.com/popa-vevivo/vevivo-studio-agents/blob/main/test/agents.test.mjs)

</details>

<details>
<summary><strong>See a submitted request in Vevivo Studio</strong></summary>

A client configures the estimate, fills out a request, and opens the saved project in the client workspace. This screenshot uses a fictional coffee shop.

![The Vevivo Studio client workspace shows the new landing page request, estimated price, and selected options](https://raw.githubusercontent.com/popa-vevivo/Vevivo-Studio/main/docs/images/client-workspace.jpg)

[Open the estimator](https://vevivo.cc.cd/?lang=en#calculator) · [Read the case study](https://github.com/popa-vevivo/Vevivo-Studio/blob/main/docs/case-study.md)

[![Vevivo Studio build and test status](https://github.com/popa-vevivo/Vevivo-Studio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/popa-vevivo/Vevivo-Studio/actions/workflows/ci.yml)

</details>

<details>
<summary><strong>Reveal the FinanceFlow Excel demo</strong></summary>

The demo records fictional transactions, reserves part of the balance for a laptop, and generates an Excel workbook with six sheets.

- Income: **4,000,000 UZS**
- Expenses: **1,120,000 UZS**
- Reserved for savings: **500,000 UZS**
- Available to spend: **2,380,000 UZS**

[Generate the demo workbook](https://github.com/popa-vevivo/FinanceFlow#quick-demo) · [Windows installer](https://github.com/popa-vevivo/FinanceFlow/releases/latest)

</details>

## Additional Projects

<h3>
  <a href="https://arsenograf.pages.dev/">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/arsenograf-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/arsenograf-dark.svg">
      <img src="assets/portfolio/arsenograf-dark.svg" width="820" alt="Arsenograf">
    </picture>
  </a>
</h3>

A Russian-language encyclopedia of arms history, with thematic articles, timelines, and source references.

<h3>
  <a href="https://github.com/popa-vevivo/School-System">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/school-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/school-dark.svg">
      <img src="assets/portfolio/school-dark.svg" width="820" alt="School System">
    </picture>
  </a>
</h3>

Python desktop app for schedules, student and teacher records, grades, and CSV exports.

<h3>
  <a href="https://github.com/popa-vevivo/LibrarySRM">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/library-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/library-dark.svg">
      <img src="assets/portfolio/library-dark.svg" width="820" alt="LibrarySRM">
    </picture>
  </a>
</h3>

Tkinter app for managing a book catalog, loans, returns, and due dates.

<h3>
  <a href="https://github.com/popa-vevivo/SuperMarketSRM">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/market-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/market-dark.svg">
      <img src="assets/portfolio/market-dark.svg" width="820" alt="SuperMarketSRM">
    </picture>
  </a>
</h3>

Python command-line tool for inventory, sales, barcodes, and receipts.

<h3>
  <a href="https://github.com/popa-vevivo/COCONUT-WEBSITE">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/coconut-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/coconut-dark.svg">
      <img src="assets/portfolio/coconut-dark.svg" width="820" alt="Coconut">
    </picture>
  </a>
</h3>

Landing page concept for a fictional mobile carrier, with pricing plans and animations.

## Currently Building

<h3>
  <a href="https://vevivo.calmcivet257.chatgpt.site/app">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/portfolio/messenger-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/messenger-dark.svg">
      <img src="assets/portfolio/messenger-dark.svg" width="820" alt="vevivo messenger">
    </picture>
  </a>
</h3>

I’m working on everyday messaging and mobile usability for student communities. I also explore game development with Unity and C#.

## Contact

Open to junior AI developer roles and internships.

[Email](mailto:vevivotop62@gmail.com) · [Telegram @vevivo_studio](https://t.me/vevivo_studio) · [Message on vevivo](https://vevivo.calmcivet257.chatgpt.site/app#user=vevivo)

## Developer Dashboard

<details>
<summary><strong>Expand GitHub activity and project stack</strong></summary>

<!-- dashboard-assets:start -->

<picture>
  <source media="(prefers-color-scheme: light) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/focus-light.svg?v=e13f700bdc15">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/focus-dark.svg?v=211e85ad7457">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/focus-light.gif?v=fcb648ce8cee">
  <img src="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/focus-dark.gif?v=0f1aa2e79e50" width="820" alt="Current focus: studio agents and vevivo messenger">
</picture>

<picture>
  <source media="(prefers-color-scheme: light) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stack-light.svg?v=4d2f329feafb">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stack-dark.svg?v=d945dab2b97e">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stack-light.gif?v=114d9429ddcc">
  <img src="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stack-dark.gif?v=0c9f4013319d" width="820" alt="Tech stack: JavaScript, Node.js, Python, Cloudflare Workers, SQLite, and Telegram Bot API">
</picture>

<picture>
  <source media="(prefers-color-scheme: light) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stats-light.svg?v=f70e9222bc77">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stats-dark.svg?v=830c8ee322d8">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stats-light.gif?v=67d9a92fa840">
  <img src="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/stats-dark.gif?v=5ec0aeda2a00" width="820" alt="Public GitHub statistics for repositories, stars, followers, and contributions">
</picture>

<picture>
  <source media="(prefers-color-scheme: light) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/languages-light.svg?v=d8df84d53fb7">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/languages-dark.svg?v=522405665f1e">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/languages-light.gif?v=754459129728">
  <img src="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/languages-dark.gif?v=ff90502f88ff" width="820" alt="Languages by source volume in the three featured repositories">
</picture>

<picture>
  <source media="(prefers-color-scheme: light) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/activity-light.svg?v=4248ac8a3bd7">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/activity-dark.svg?v=240857f8d18a">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/activity-light.gif?v=f9238c013337">
  <img src="https://raw.githubusercontent.com/popa-vevivo/popa-vevivo/main/assets/portfolio/dashboard/activity-dark.gif?v=791711c7bc5e" width="820" alt="GitHub contribution activity across the last 26 weeks">
</picture>

Data snapshot 2026-12-29 11:41 UZT.

<!-- dashboard-assets:end -->

[GitHub contributions](https://github.com/popa-vevivo#js-contribution-activity-description) · [Dashboard updates](https://github.com/popa-vevivo/popa-vevivo/actions/workflows/update-profile-dashboard.yml)

</details>
