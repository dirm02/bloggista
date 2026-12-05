---
title: TeamCity on-prem build agents hijacked via CVE-2026-136858
date: "2026-12-04 09:55:00 -0500"
link: "https://www.bleepingcomputer.com/news/security/critical-jetbrains-teamcity-flaw-exploited-to-hijack-build-agents/"
source: BleepingComputer
tags: [security, on-prem]
image: /assets/og/2026-12-04-teamcity-build-agent-hijack.png
---

Another on-premises server exploited in the wild, another reminder that self-hosting moves the patch clock onto you. A CI server is the worst thing to leave behind: build agents hold deploy keys and registry credentials, so hijacking one is a quiet path to production.

If you run a CI server yourself — TeamCity, Jenkins, Gitea Actions — the order of operations on any critical CVE is: patch, then rotate every secret those agents can reach, then read the logs for the compromise window.
