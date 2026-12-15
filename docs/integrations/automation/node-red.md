---
layout: default
title: "Node-RED Integration"
nav_title: Node-RED
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 38
description: "Use Node-RED with NetLicensing: an importable flow with an HTTP In node that receives NetLicensing notifications and an HTTP Request node that creates licenses through the REST API. For embedded and IoT setups."
permalink: node-red
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: a Node-RED flow can start from a NetLicensing notification (the *HTTP In* node) and can call the NetLicensing REST API (the *HTTP Request* node). Node-RED runs on your own hardware, which makes it the automation option for embedded and IoT setups, next to [offline validation](offline-license-validation) on the device itself. The page ends with a flow that you can import and run.

[Node-RED](https://nodered.org){:target="_blank"}{:rel="noopener nofollow"} is an open-source, flow-based programming tool. NetLicensing does not provide Node-RED nodes, so the core HTTP nodes and a small function node do the work.

## Install Node-RED and import the flow

1. Install Node-RED as described in [Running Node-RED locally](https://nodered.org/docs/getting-started/local){:target="_blank"}{:rel="noopener nofollow"}: `sudo npm install -g node-red`. Node-RED also runs in Docker and on a Raspberry Pi.
2. In the Management Console, open *Settings / API Access* and create an [API key](security#api-key-identification). Use `ROLE_APIKEY_OPERATION` to create customers and licenses.
3. Start Node-RED with the key in an environment variable, so that it stays out of the flow:

   ```bash
   export NETLICENSING_API_KEY="YOUR_API_KEY"
   node-red
   ```

4. Open `http://localhost:1880`, choose the menu **Import**, paste the [flow below](#the-flow) as *Clipboard* and click **Import**.

The flow has two parts, described next. Nothing runs against NetLicensing until you edit the placeholders in it and deploy.

## React to NetLicensing events: HTTP In node

The first part of the flow is an **HTTP In** node (method `POST`) followed by an **HTTP Response** node. The *HTTP In* node does not answer by itself, so the flow answers `200` with the body `OK`, and in parallel passes the notification on.

1. In the **HTTP In** node, change the path `/netlicensing-REPLACE-WITH-A-LONG-RANDOM-STRING` to a long random string of your own.
2. Expose the flow over HTTPS with a public certificate, for example behind a reverse proxy. NetLicensing requires an HTTPS endpoint for notifications; a Node-RED instance on a local network is not reachable until you publish it. Publish only this path, not the Node-RED editor.
3. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification) of type `WEBHOOK`. Enter the public URL with the path as the endpoint and select the events you need.
4. The notification body arrives as an object in `msg.payload` (Node-RED parses `application/json`). The *Read event* function node copies the event name to `msg.event`: `LICENSEE_CREATED`, `LICENSE_CREATED`, `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure) for each payload. The *event* debug node shows it in the debug sidebar.

Protect the endpoint: NetLicensing notifications cannot send custom headers, so the unguessable path is the only secret. The function node ignores a request that is not a NetLicensing notification, and you should check the event data in the flow before you act on it. NetLicensing does not guarantee the delivery of a notification, so build the flow to handle a missed or repeated event.

## Act in NetLicensing: HTTP Request node

The second part is a button (an **inject** node), a function node that builds the request, an **HTTP Request** node and a function node that reads the answer. Open **Build request** and replace the three values at the top:

| Value | Replace with |
|-------|--------------|
| `LICENSEE_NUMBER` | the number of an existing customer ([licensee](licensee-services)) |
| `LICENSE_TEMPLATE_NUMBER` | the number of a [license template](license-template-services) of the same product |
| `pay-98765` | your own ID, such as the payment ID, used as the license number |

Then **Deploy** and click the button of the *Create license* node. The *result* debug node shows `created` and the API answer.

How the request is built, from the Node-RED help of the *HTTP Request* node:

- **Form body.** The NetLicensing API expects `application/x-www-form-urlencoded`. When `msg.payload` is an object, the node sends JSON, and the API answers a JSON body with `404`. Setting `msg.headers["content-type"]` to `application/x-www-form-urlencoded` makes the node encode the object as a form, which is what the function node does.
- **Credentials.** The function node reads the key with `env.get("NETLICENSING_API_KEY")` and sends it as a Basic `Authorization` header with the user name `apiKey`. The *HTTP Request* node can also hold the user name and password itself under *Use authentication*; Node-RED then keeps them in its separate credentials file, not in the flow export.
- **Chained nodes.** An *HTTP Request* node puts the response headers in `msg.headers`. If you add a second *HTTP Request* node, reset `msg.headers` before it, or its request reuses the response headers.

The same node creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`), deactivates a license (`POST /license/{licenseNumber}` with `active=false`, see [License Services](license-services#update-license)) and [validates a licensee](licensee-services#validate-licensee) on a schedule, which pairs well with a device that is usually offline: replace the *inject* node's trigger by a repeat interval and post to `/licensee/{licenseeNumber}/validate`.

**A repeated call is an error response.** Creating a license or customer with a `number` that already exists returns HTTP `400` with `DuplicateEntityException` (see [IDs as numbers](billing-platforms#platform-ids)). The *Created or already done* function node turns that answer into the result `already done`, so a repeated run is safe.

## Example: react on the device when a license changes

1. *HTTP In* node, with a NetLicensing notification on `LICENSE_CREATED` and `WARNING_LEVEL_CHANGED`.
2. A function node that checks `msg.event` and the license number against the device.
3. Any node that updates the device state, for example an MQTT publish or a local file that the licensed software reads.

## The flow

Copy this JSON and import it as described above. The placeholders are `REPLACE-WITH-A-LONG-RANDOM-STRING`, `LICENSEE_NUMBER` and `LICENSE_TEMPLATE_NUMBER`.

```json
[
  {
    "id": "nl-tab",
    "type": "tab",
    "label": "NetLicensing",
    "disabled": false,
    "info": ""
  },
  {
    "id": "nl-in",
    "type": "http in",
    "z": "nl-tab",
    "name": "NetLicensing notification",
    "url": "/netlicensing-REPLACE-WITH-A-LONG-RANDOM-STRING",
    "method": "post",
    "upload": false,
    "swaggerDoc": "",
    "x": 150,
    "y": 80,
    "wires": [
      [
        "nl-body",
        "nl-event"
      ]
    ]
  },
  {
    "id": "nl-body",
    "type": "change",
    "z": "nl-tab",
    "name": "Body: OK",
    "rules": [
      {
        "t": "set",
        "p": "payload",
        "pt": "msg",
        "to": "OK",
        "tot": "str"
      }
    ],
    "action": "",
    "property": "",
    "from": "",
    "to": "",
    "reg": false,
    "x": 390,
    "y": 40,
    "wires": [
      [
        "nl-ok"
      ]
    ]
  },
  {
    "id": "nl-ok",
    "type": "http response",
    "z": "nl-tab",
    "name": "Answer 200",
    "statusCode": "200",
    "headers": {},
    "x": 550,
    "y": 40,
    "wires": []
  },
  {
    "id": "nl-event",
    "type": "function",
    "z": "nl-tab",
    "name": "Read event",
    "func": "// The event name is LICENSEE_CREATED, LICENSE_CREATED,\n// PAYMENT_TRANSACTION_PROCESSED or WARNING_LEVEL_CHANGED\nconst event = msg.payload?.entities?.Event?.[0]?.name;\nif (!event) {\n    node.warn('Not a NetLicensing notification, ignored');\n    return null;\n}\nmsg.event = event;\nreturn msg;",
    "outputs": 1,
    "x": 390,
    "y": 120,
    "wires": [
      [
        "nl-event-debug"
      ]
    ]
  },
  {
    "id": "nl-event-debug",
    "type": "debug",
    "z": "nl-tab",
    "name": "event",
    "active": true,
    "tosidebar": true,
    "complete": "event",
    "targetType": "msg",
    "x": 590,
    "y": 120,
    "wires": []
  },
  {
    "id": "nl-start",
    "type": "inject",
    "z": "nl-tab",
    "name": "Create license",
    "props": [],
    "repeat": "",
    "once": false,
    "x": 140,
    "y": 240,
    "wires": [
      [
        "nl-build"
      ]
    ]
  },
  {
    "id": "nl-build",
    "type": "function",
    "z": "nl-tab",
    "name": "Build request",
    "func": "// Replace the three values below before you click the inject button.\nconst licenseeNumber = 'LICENSEE_NUMBER';\nconst licenseTemplateNumber = 'LICENSE_TEMPLATE_NUMBER';\nconst number = 'pay-98765'; // your own ID: a second run fails instead of creating a duplicate\n\nmsg.url = 'https://go.netlicensing.io/core/v2/rest/license';\nmsg.method = 'POST';\nmsg.headers = {\n    'Accept': 'application/json',\n    'Content-Type': 'application/x-www-form-urlencoded',\n    'Authorization': 'Basic ' + Buffer.from('apiKey:' + env.get('NETLICENSING_API_KEY')).toString('base64')\n};\nmsg.payload = { number, licenseeNumber, licenseTemplateNumber };\nreturn msg;",
    "outputs": 1,
    "x": 340,
    "y": 240,
    "wires": [
      [
        "nl-call"
      ]
    ]
  },
  {
    "id": "nl-call",
    "type": "http request",
    "z": "nl-tab",
    "name": "NetLicensing API",
    "method": "use",
    "ret": "obj",
    "paytoqs": "ignore",
    "url": "",
    "tls": "",
    "persist": false,
    "proxy": "",
    "insecureHTTPParser": false,
    "authType": "",
    "senderr": false,
    "headers": [],
    "x": 540,
    "y": 240,
    "wires": [
      [
        "nl-result"
      ]
    ]
  },
  {
    "id": "nl-result",
    "type": "function",
    "z": "nl-tab",
    "name": "Created or already done",
    "func": "const info = msg.payload?.infos?.info?.[0];\nif (msg.statusCode === 200) {\n    msg.result = 'created';\n} else if (msg.statusCode === 400 && info?.id === 'DuplicateEntityException') {\n    msg.result = 'already done';\n} else {\n    msg.result = 'error';\n}\nreturn msg;",
    "outputs": 1,
    "x": 760,
    "y": 240,
    "wires": [
      [
        "nl-result-debug"
      ]
    ]
  },
  {
    "id": "nl-result-debug",
    "type": "debug",
    "z": "nl-tab",
    "name": "result",
    "active": true,
    "tosidebar": true,
    "complete": "true",
    "targetType": "full",
    "x": 970,
    "y": 240,
    "wires": []
  }
]
```

## Example: the calls

<a href="assets/images/integrations/node-red-flow.svg" class="imagelink" data-lightbox="node-red-flow" data-title="NetLicensing notification to a Node-RED flow" data-alt="NetLicensing posts a notification to a Node-RED HTTP In node, which answers 200; the flow reads the event and an HTTP Request node creates a license.">
  <img alt="NetLicensing posts a notification to a Node-RED HTTP In node, which answers 200; the flow reads the event and an HTTP Request node creates a license." src="assets/images/integrations/node-red-flow.svg" width="100%" />
</a>

<!-- diagram-text:node-red-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>NetLicensing → Node-RED flow: notification (HTTP In (POST), HTTP Response 200)</li>
<li>Node-RED flow: function: read event</li>
<li>Node-RED flow → NetLicensing / device: HTTP Request (Basic, apiKey) (POST /license, form body)</li>
</ol>
</details>
<!-- /diagram-text:node-red-flow -->

### 1. Test the HTTP In node

With Node-RED running locally, send a NetLicensing-shaped event to the path you set. Node-RED answers `200` with `OK`, and the debug sidebar shows `LICENSE_CREATED`:

```bash
curl --request POST "http://localhost:1880/netlicensing-REPLACE-WITH-A-LONG-RANDOM-STRING" \
  --header "Content-Type: application/json" \
  --data '{
    "timestamp": "2024-09-19T04:30:26.006Z",
    "origin": "Notification",
    "entities": {
      "Event": [ { "name": "LICENSE_CREATED" } ],
      "License": [ { "number": "LN2TD47QY", "active": true, "licensee": "IKWUYQ9GR", "licenseTemplate": "E27NV3IQD" } ]
    }
  }'
```

The body is the `LICENSE_CREATED` notification from the [Notifications](notifications#payload-structure) page.

### 2. The call behind the HTTP Request node

The *Build request* node sends this request. Run it with curl first to check the API key and the numbers; replace the `YOUR_...` values:

```bash
curl --user "apiKey:YOUR_API_KEY" --header "Accept: application/json" \
  --data "number=pay-98765&licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER" \
  https://go.netlicensing.io/core/v2/rest/license
```

Send the same call twice and the second answer is HTTP `400` with `DuplicateEntityException`. No account yet? The public demo account (user `demo`, password `demo`) works with every endpoint; see [Try the API without an account](faq-try-api-without-account).

## Sources

- [Node-RED: Running Node-RED locally](https://nodered.org/docs/getting-started/local){:target="_blank"}{:rel="noopener nofollow"}
- [Node-RED: Importing and exporting flows](https://nodered.org/docs/user-guide/editor/workspace/import-export){:target="_blank"}{:rel="noopener nofollow"}
- [Node-RED: Writing functions](https://nodered.org/docs/user-guide/writing-functions){:target="_blank"}{:rel="noopener nofollow"}
- [Node-RED: Environment variables](https://nodered.org/docs/user-guide/environment-variables){:target="_blank"}{:rel="noopener nofollow"}
- The help text of the *http in*, *http response* and *http request* nodes, shown in the Node-RED editor sidebar

---

You run this integration yourself; NetLicensing does not host Node-RED nodes. The flow above was run in Node-RED 5.0.10, and the NetLicensing calls it makes were tested against the live API. Node-RED changes its product, so verify the details against the linked pages before you go live. Back to [Automation and Alerts](automation-platforms).
