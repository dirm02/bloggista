---
title: "Browsers that do not get blocked"
date: 2026-12-05
query: "headless browser stealth anti-detect automation scraping"
repo_count: 19
layout: study
---

Pulled from my own 19 starred repos — the scraping and automation corner of the library — after Indeed served a block page to a plain HeadlessChrome user agent from a Rogers home connection.

Ranked by how well each one hides that it is a robot, not by stars.

## What I would try first

**Kaliiiiiiiiii-Vinyzu/patchright-python** (1,617★) — Undetected Playwright. Patches the CDP leaks that give automation away — the drop-in fix if we stay on Playwright.

**daijro/camoufox** (14,212★) — Anti-detect Firefox with source-level fingerprint patches. Strongest stealth story here, and Firefox itself is rarer than Chromium.

**CloakHQ/CloakBrowser** (35,476★) — Stealth Chromium, drop-in Playwright replacement, claims 30/30 bot-detection tests passed.

**remorses/playwriter** (4,157★) — Drives YOUR real browser through an extension. Real fingerprint, real session — no spoofing to detect.

## The whole list

| Repository | Stars | Language | What it is for | My lists |
|---|---|---|---|---|
| [Kaliiiiiiiiii-Vinyzu/patchright-python](https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python) | 1,617 | Python | Undetected Playwright. Patches the CDP leaks that give automation away — the drop-in fix if we stay on Playwright. | Exten Plug Cron Scrap Capcha |
| [daijro/camoufox](https://github.com/daijro/camoufox) | 14,212 | C | Anti-detect Firefox with source-level fingerprint patches. Strongest stealth story here, and Firefox itself is rarer than Chromium. | Exten Plug Cron Scrap Capcha |
| [CloakHQ/CloakBrowser](https://github.com/CloakHQ/CloakBrowser) | 35,476 | Python | Stealth Chromium, drop-in Playwright replacement, claims 30/30 bot-detection tests passed. | Exten Plug Cron Scrap Capcha |
| [autoscrape-labs/pydoll](https://github.com/autoscrape-labs/pydoll) | 7,162 | HTML | Chromium automation with no WebDriver at all — nothing to fingerprint, realistic input events. | Exten Plug Cron Scrap Capcha |
| [omkarcloud/botasaurus](https://github.com/omkarcloud/botasaurus) | 5,887 | TypeScript | All-in-one undetected scraping framework: profiles, human-like behaviour, retries, captcha hooks. | Exten Plug Cron Scrap Capcha |
| [remorses/playwriter](https://github.com/remorses/playwriter) | 4,157 | TypeScript | Drives YOUR real browser through an extension. Real fingerprint, real session — no spoofing to detect. | API Documentation, CLI TOOLS Term UI MCP, Exten Plug Cron Scrap Capcha |
| [itbrowser-net/undetectable-fingerprint-browser](https://github.com/itbrowser-net/undetectable-fingerprint-browser) | 877 | — | Open-source Multilogin alternative: canvas / WebGL / UA spoofing profiles. | Exten Plug Cron Scrap Capcha |
| [botswin/BotBrowser](https://github.com/botswin/BotBrowser) | 2,683 | TypeScript | Privacy browser core with fingerprint defence aimed at Cloudflare, Akamai, DataDome, Kasada. | Bots honeypots, Exten Plug Cron Scrap Capcha |
| [pinchtab/pinchtab](https://github.com/pinchtab/pinchtab) | 10,632 | Go | Automation bridge and multi-instance orchestrator with stealth injection and a dashboard. | AI automation web2 3SmartC Agent, Exten Plug Cron Scrap Capcha, Home automation IoT |
| [seleniumbase/SeleniumBase](https://github.com/seleniumbase/SeleniumBase) | 13,311 | Python | Selenium/Playwright hybrid with an undetected mode and a test framework around it. | AI automation web2 3SmartC Agent, Management Engineering SocialM |
| [lightpanda-io/browser](https://github.com/lightpanda-io/browser) | 42,908 | Zig | Headless browser in Zig, tiny memory footprint, built for agents. Fast, not stealthy. | AI automation web2 3SmartC Agent, Serv Prod Tools, Very important |
| [h4ckf0r0day/obscura](https://github.com/h4ckf0r0day/obscura) | 39,006 | Rust | Headless browser aimed at AI agents and scraping. | Exten Plug Cron Scrap Capcha |
| [browser-use/browser-use](https://github.com/browser-use/browser-use) | 122,822 | Python | What Hermes drives today. Agent-first, not stealth-first — hence the block page. | AI automation web2 3SmartC Agent, Exten Plug Cron Scrap Capcha |
| [browserbase/stagehand](https://github.com/browserbase/stagehand) | 26,262 | TypeScript | AI browser automation with hosted browsers — the option if we ever need a non-home IP. | AI automation web2 3SmartC Agent, Serv Prod Tools |
| [microsoft/playwright](https://github.com/microsoft/playwright) | 101,885 | TypeScript | Baseline and the most fingerprinted automation stack there is. | Exten Plug Cron Scrap Capcha |
| [apify/fingerprint-suite](https://github.com/apify/fingerprint-suite) | 2,696 | TypeScript | Fingerprint generation for anonymising scrapers. | GreyHate Cyber Security OSINT, Serv Prod Tools |
| [fingerprintjs/fingerprintjs](https://github.com/fingerprintjs/fingerprintjs) | 28,896 | TypeScript | The detection side — use it to test whether a setup actually blends in. | GreyHate Cyber Security OSINT, Serv Prod Tools |
| [sensepost/gowitness](https://github.com/sensepost/gowitness) | 4,577 | Go | Screenshots pages with headless Chrome without a full automation stack. | Exten Plug Cron Scrap Capcha |
| [GodsScion/Auto_job_applier_linkedIn](https://github.com/GodsScion/Auto_job_applier_linkedIn) | 3,076 | Python | Auto job applier for LinkedIn — close to the queue problem we already have. | AI automation web2 3SmartC Agent, Lets try this Personal prefere, Serv Prod Tools |

## The lesson from today

The block was not the network. It was `HeadlessChrome/156.0.0.0` in the user agent plus a Linux desktop header set arriving from a home IP — a combination no real visitor produces. Cookies were valid and still useless. Fingerprint first, network second.
