---
layout: default
title: "Activepieces Integration"
nav_title: Activepieces
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 32
description: "Use Activepieces with NetLicensing: a Webhook trigger receives NetLicensing notifications, the HTTP piece creates customers and licenses through the REST API."
permalink: activepieces
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: an Activepieces flow can start from a NetLicensing notification (the *Webhook* trigger) and can call the
NetLicensing REST API (the *HTTP* piece). You get both directions without a dedicated NetLicensing piece, in the
Activepieces cloud or self-hosted.

[Activepieces](https://www.activepieces.com){:target="_blank"}{:rel="noopener nofollow"} is an open-source automation
platform; the community edition is MIT-licensed and self-hostable. NetLicensing does not provide an Activepieces piece,
so the generic **Webhook** and **HTTP** pieces do the work.

## React to NetLicensing events: Webhook trigger

1. In the flow builder add the **Webhook** trigger and copy the generated URL.
2. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification)
   of type `WEBHOOK`. Paste the Activepieces URL as the endpoint and select the events you need. NetLicensing requires an
   HTTPS endpoint with a public certificate, so a self-hosted Activepieces must be reachable over HTTPS.
3. Test the trigger and let NetLicensing send one notification. The event name is in the payload at
   `entities.Event[0].name`: `LICENSEE_CREATED`, `LICENSE_CREATED`, `PAYMENT_TRANSACTION_PROCESSED` or
   `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure) for each payload.

Keep the generated URL secret: NetLicensing notifications cannot send custom headers, so the URL itself is the credential.
NetLicensing does not guarantee delivery of a notification, so build the flow to handle a missed or repeated event.

## Act in NetLicensing: HTTP piece

The **HTTP** piece calls any endpoint of the [REST API](restful-api). Create a license:

| Setting | Value |
|---------|-------|
| Method | `POST` |
| URL | `https://go.netlicensing.io/core/v2/rest/license` |
| Authentication | Basic Auth, user name `apiKey`, password your [API key](security#api-key-identification) |
| Headers | `Accept: application/json`, `Content-Type: application/x-www-form-urlencoded` |
| Body | `licenseeNumber`, `licenseTemplateNumber` (and `number`, see below) |

The same piece creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`) and
deactivates a license (`POST /license/{licenseNumber}` with `active=false`, see
[License Services](license-services#update-license)).

Creating a license or customer with a `number` that already exists returns HTTP `400` with
`DuplicateEntityException`. Treat the duplicate as "already done" so a repeated run is safe; see
[IDs as numbers](billing-platforms#platform-ids).

## Example: create a license when a payment succeeds elsewhere

1. A trigger of the payment platform, or the *Webhook* trigger receiving its webhook.
2. *HTTP* piece: create the licensee.
3. *HTTP* piece: create the license for that licensee.

Platforms differ in how they sign their webhooks. Check the platform's method in the
[billing platform guides](billing-platforms) before you rely on an unsigned receiver.

---

You run this integration yourself; NetLicensing does not host an Activepieces piece. Verify the Activepieces details
against its documentation before you go live. Back to [Automation and Alerts](automation-platforms).
