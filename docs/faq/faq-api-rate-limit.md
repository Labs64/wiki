---
layout: post
title: "How many API calls does my NetLicensing plan include, and what happens if I use more?"
parent: FAQ & Troubleshooting
nav_order: 100
description: "Each NetLicensing plan includes a number of API calls per month. Going over never blocks license validation. Every REST API request counts, and short bursts may receive HTTP 429."
permalink: faq-api-rate-limit
faq_category: Getting started
last_modified_at: 2026-11-27
---

{{ page.title }}
=============

- [Included API calls](#included-api-calls)
- [Which requests count](#which-requests-count)
- [What happens if you use more](#what-happens-if-you-use-more)
- [Short bursts and HTTP 429](#short-bursts-and-http-429)
- [What the monthly numbers mean in practice](#what-the-monthly-numbers-mean-in-practice)
- [How to send fewer requests](#how-to-send-fewer-requests)
- [Getting more API calls](#getting-more-api-calls)

## Question

How many API calls can I make, and will my customers be locked out if I use more?

## Answer

Each plan includes a number of API calls per calendar month. Going over **never blocks license validation**.

Included API calls
------------------

| Plan | API calls per month |
|------|---------------------|
| Community | 10,000 |
| Basic | 100,000 |
| Premium | 1,000,000 |
| Select | Customizable |

The number applies per **vendor account**. All your products, API keys and client applications share it.

It is separate from the number of products, licensees or licenses your plan allows.

Which requests count
--------------------

Every request to the NetLicensing REST API counts, whatever the endpoint: license validation, creating and updating
licensees and licenses, tokens, and so on. It makes no difference whether the request comes from your own code, one of
the [client libraries](client-libraries), the [MCP server](netlicensing-mcp) or a
[NetLicensing Agent](netlicensing-agent) in proxy mode.

What happens if you use more
----------------------------

- License validation keeps working.
- If you regularly need more, [move to a higher plan](#getting-more-api-calls).

Short bursts and HTTP 429
-------------------------

Separately from the monthly number, NetLicensing protects the service when it is busy. Requests that arrive in a short
burst may then be rejected with HTTP `429 Too Many Requests`. The `Retry-After` header gives the number of seconds to
wait before you try again (see [API Conventions](api-conventions#errors)).

Your application should:

1. Treat `429` as "try again later", not as an invalid license.
2. Wait for the number of seconds in `Retry-After`, then retry.
3. Meanwhile, keep using the last successful validation result while its `ttl` is valid, as you would during a
   [network outage](faq-service-unreachable).

Never lock the user out because of a `429`. It says nothing about the license.

What the monthly numbers mean in practice
-----------------------------------------

One validation is one request. A single call to
[`POST /licensee/{licenseeNumber}/validate`](licensee-services#validate-licensee) returns the result for every product
module of the licensee, so you never need one call per module.

| Plan | Per day, over 30 days |
|------|-----------------------|
| Community | about 330 calls |
| Basic | about 3,300 calls |
| Premium | about 33,000 calls |

How to send fewer requests
--------------------------

- **Validate when it matters, not on every action.** Validate at start-up, when a session begins or when the user opens
  a licensed feature. See [How often should my application validate the license?](faq-validation-frequency)
- **Reuse the result until its TTL.** Every validation response contains a `ttl`. Cache the response and don't call the
  API again until it expires. You set the TTL in the Management Console settings. See
  [Offline validation using TTL](faq-offline-validation-ttl).
- **Validate once for all modules.** One validate call covers every product module of the licensee.
- **Put a NetLicensing Agent in front of many clients.** In proxy mode (`run-agent`), the Agent caches validation
  results (locally or in Redis), so clients on the same network don't each call the cloud. See
  [Validation Cache in Proxy Mode](netlicensing-agent#validation-cache-in-proxy-mode).
- **Don't poll for changes.** Use [webhook notifications](notifications) to find out about purchases and license changes
  instead of calling the API repeatedly.

Getting more API calls
----------------------

Move to a higher plan. If you need more than Premium includes, the **Select** plan is set to match your load:
[contact us](https://netlicensing.io/contact/){:target="_blank"}{:rel="noopener"}.

Related
-------

- [FAQ: What do HTTP 400, 401, 402, 403 and 404 mean in NetLicensing API responses?](faq-validation-errors-http-status)
- [FAQ: What happens if NetLicensing is unreachable?](faq-service-unreachable)
- [API Conventions: Errors](api-conventions#errors)
