---
layout: default
title: "Node-RED Integration"
nav_title: Node-RED
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 38
description: "Use Node-RED with NetLicensing: an HTTP In node receives NetLicensing notifications, an HTTP Request node creates customers and licenses through the REST API. For embedded and IoT setups."
permalink: node-red
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: a Node-RED flow can start from a NetLicensing notification (the *HTTP In* node) and can call the NetLicensing
REST API (the *HTTP Request* node). Node-RED runs on your own hardware, which makes it the automation option for
embedded and IoT setups, next to [offline validation](offline-license-validation) on the device itself.

[Node-RED](https://nodered.org){:target="_blank"}{:rel="noopener nofollow"} is an open-source, flow-based programming
tool. NetLicensing does not provide Node-RED nodes, so the core HTTP nodes do the work.

## React to NetLicensing events: HTTP In node

1. Add an **HTTP In** node with method `POST` and a path of your choice, followed by an **HTTP Response** node that
   answers `200`.
2. Expose the flow over HTTPS with a public certificate, for example behind a reverse proxy. NetLicensing requires an
   HTTPS endpoint for notifications; a Node-RED instance on a local network is not reachable until you publish it.
3. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification)
   of type `WEBHOOK`. Paste the public URL as the endpoint and select the events you need.
4. The event name is in `msg.payload.entities.Event[0].name`: `LICENSEE_CREATED`, `LICENSE_CREATED`,
   `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure)
   for each payload.

Protect the endpoint: NetLicensing notifications cannot send custom headers, so use an unguessable path and check the
event data in the flow before you act on it. NetLicensing does not guarantee delivery of a notification, so build the
flow to handle a missed or repeated event.

## Act in NetLicensing: HTTP Request node

The **HTTP Request** node calls any endpoint of the [REST API](restful-api). Create a license:

| Setting | Value |
|---------|-------|
| Method | `POST` |
| URL | `https://go.netlicensing.io/core/v2/rest/license` |
| Authentication | Basic, user name `apiKey`, password your [API key](security#api-key-identification) |
| Headers | `Accept: application/json`, `Content-Type: application/x-www-form-urlencoded` |
| Payload | `licenseeNumber`, `licenseTemplateNumber` (and `number`, see below) |

Keep the API key in the node's credential fields or an environment variable, not in the flow export. The same node
creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`), deactivates a license
(`POST /license/{licenseNumber}` with `active=false`, see [License Services](license-services#update-license)) and
validates a licensee on a schedule, which pairs well with a device that is usually offline.

Creating a license or customer with a `number` that already exists returns HTTP `400` with
`DuplicateEntityException`. Treat the duplicate as "already done" so a repeated run is safe; see
[IDs as numbers](billing-platforms#platform-ids).

## Example: react on the device when a license changes

1. *HTTP In* node, with a NetLicensing notification on `LICENSE_CREATED` and `WARNING_LEVEL_CHANGED`.
2. A function node that checks the event and the license number against the device.
3. Any node that updates the device state, for example an MQTT publish or a local file the licensed software reads.

---

You run this integration yourself; NetLicensing does not host Node-RED nodes. Verify the Node-RED details against its
documentation before you go live. Back to [Automation and Alerts](automation-platforms).
