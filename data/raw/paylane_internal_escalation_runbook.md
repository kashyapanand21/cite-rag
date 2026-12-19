---
source: paylane_internal_escalation_runbook.md
doc_type: internal_runbook
last_updated: 2025-12-11
access_level: internal
---

# Support escalation runbook

INTERNAL - on-call + support

## severity

| Sev | means | acknowledge within |
|---|---|---|
| 1 | payments failing for many merchants | 15 minutes |
| 2 | one merchant can't take payments | 2 hours |
| 3 | everything else | normal queue |

## sev 1

- page the on-call engineer. dont wait for a second report
- open an incident channel
- post a merchant update every 30 minutes until it is fixed

## sev 2

- check the boring stuff first: revoked key, wrong mode, rate limit
- then page if it's still failing

## sev 3

normal queue. public target is first reply in 8 hours (email, Mon-Fri 08:00-20:00 UTC).

## handover

write down: what broke, since when, who is affected, what you tried, what is next. no essays.

## notes

Scale merchants have 24/7 chat so nights and weekends reach us through chat, not email.
