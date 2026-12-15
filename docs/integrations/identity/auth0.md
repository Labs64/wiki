---
layout: default
title: "Auth0 Integration: License Claims in Tokens"
nav_title: "Auth0"
parent: Identity Providers
grand_parent: Integrations
nav_order: 5
description: "Add NetLicensing entitlements to Auth0 tokens: a Post Login Action validates the user's licensee and sets a custom claim, or denies the login."
permalink: auth0
last_modified_at: 2026-11-20
---

{{ page.title }}
================

In short: an Auth0 **Post Login Action** runs while Auth0 signs a user in. The Action asks NetLicensing whether the user's customer has a valid license, then puts the answer into the ID and access tokens as a custom claim, so your application sees the entitlement right after sign-in. The Action can also deny the login.

This guide uses Auth0 **Actions**, the replacement for the older Auth0 *Rules*. The older Labs64 [NetLicensing-Auth0 sample](https://github.com/Labs64/NetLicensing-Auth0){:target="_blank"}{:rel="noopener"} is built on Rules, which are read-only since November 18, 2024 and reach end of life on January 31, 2028 ([Auth0](https://auth0.com/docs/customize/rules){:target="_blank"}{:rel="noopener nofollow"}). Start new work with an Action.

## What Auth0 runs and when

The `post-login` trigger runs when a user successfully authenticates against an application on your tenant, including authentication after signup, and **when a refresh token is exchanged**. Actions in this flow are blocking: Auth0 waits for the Action before it finishes the login. The Action is a JavaScript function:

```javascript
exports.onExecutePostLogin = async (event, api) => { /* ... */ };
```

| Auth0 object | What you use it for |
|--------------|---------------------|
| `event.user` | Who signs in: `email`, `email_verified`, `app_metadata` and more |
| `event.organization` | The Auth0 Organization of the login, if any: `id`, `name`, `display_name`, `metadata` |
| `event.secrets` | Secret values you store with the Action, such as the NetLicensing API key |
| `api.idToken.setCustomClaim(key, value)` | Adds a custom claim to the ID token |
| `api.accessToken.setCustomClaim(key, value)` | Adds a custom claim to the access token |
| `api.access.deny(reason)` | Stops the login; no further Actions run |
| `api.cache.get / set` | A short-lived cache, see below |

## What your Action does

| Auth0 step | What the Action does |
|------------|----------------------|
| The user signs in | The Action reads the customer's identifier and calls [validate licensee](licensee-services#validate-licensee) (`POST /licensee/{licenseeNumber}/validate`) |
| NetLicensing answers | The Action reads `valid` (and `expires`, for time-based models) of the product module you sell |
| Auth0 builds the tokens | The Action sets the custom claim, or denies the login |

## Choose the licensee number

- **One customer per Auth0 Organization.** Use the organization's `name` or `id` as the licensee `number` (`event.organization`). All users of the organization share one license.
- **One customer per user.** Use the user's email (`event.user.email`, unique in Auth0) as the licensee `number`, or add it as an [alias](aliases) so you can validate by it.
- **Your own mapping.** Store the NetLicensing licensee number in the user's `app_metadata` and read it from `event.user.app_metadata`.

NetLicensing numbers accept letters, digits and `@ + % & $ : . - _`, so an email address works as a number.

## Secure the call

Use an [API key](security#api-key-identification) with the role `ROLE_APIKEY_LICENSEE`, the lowest role that may validate. Store it as a **Secret** of the Action and read it with `event.secrets`. Each secret key may be up to 128 characters and each value up to 4096 characters.

For a sign-in check, send `dryRun=true`: the validation then runs without saving any changes on the NetLicensing side.

## Name the claim

Auth0 recommends a collision-resistant, namespaced name for custom claims: any non-Auth0 `http://` or `https://` URL that you control, followed by the claim name, for example `https://example.com/licensed`. The URL does not have to point to anything. Auth0 domains such as `auth0.com` cannot be used as a namespace. To read custom claims in an access token, your application must use JWTs and pass an `audience` in the OIDC login flow.

Return small, explicit claims, for example whether the customer is licensed and until when. A claim is a snapshot at sign-in time; keep the entitlement logic in your product.

## Time, limits and failures

- **20 seconds.** Each execution of a trigger must complete in 20 seconds or less, or the processing ends in an error. Auth0 says that limiting HTTP requests is the best way to stay within this time, and that requests without a timeout must be avoided, so always set a timeout on the call to NetLicensing (the example uses 5 seconds).
- **An unknown customer is HTTP 400.** Validating a licensee that does not exist returns HTTP `400` with the message `NotFoundException`. Catch the error and decide what it means for you.
- **Refresh tokens run the Action too.** The trigger also runs when a refresh token is exchanged, so a busy tenant calls NetLicensing often. `api.cache` stores a string for the same Trigger, with a default lifetime of 15 minutes. Auth0 calls this cache short-lived and ephemeral: items may not be there in later transactions even within their lifetime. Use it to save calls, never as the only source of truth. Cache limits: 20 entries per trigger, keys up to 64 bytes, values up to 4 kB, 8 kB in total, at most 24 hours. Also [cache the validation result](faq-validation-frequency) in your product.
- **Size and code.** An Action may be up to 100 kB (not counting `npm` modules). TypeScript is not supported; write JavaScript. Calls to external services come from [these IP addresses](https://auth0.com/docs/secure/security-guidance/data-security/allowlist){:target="_blank"}{:rel="noopener nofollow"}, which you can allow in a firewall.
- **Deny with care.** `api.access.deny(reason)` blocks the login completely and stops further Actions, but it does not undo other changes that Actions requested (such as metadata). Most products are better served by a claim that the application evaluates; deny only if nobody without a license may sign in at all.

## Example: the calls

<a href="assets/images/integrations/auth0-flow.svg" class="imagelink" data-lightbox="auth0-flow" data-title="Auth0 Post Login Action with a license check" data-alt="A user signs in; the Auth0 Post Login Action validates the licensee in NetLicensing and adds a custom claim to the tokens, or denies the login.">
  <img alt="A user signs in; the Auth0 Post Login Action validates the licensee in NetLicensing and adds a custom claim to the tokens, or denies the login." src="assets/images/integrations/auth0-flow.svg" width="100%" />
</a>

<!-- diagram-text:auth0-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>User → Auth0: sign in</li>
<li>Auth0 → NetLicensing: POST .../validate (dryRun=true, within the 20 s limit)</li>
<li>NetLicensing → Auth0: valid, expires</li>
<li>Auth0 → User: tokens with custom claim (or api.access.deny)</li>
</ol>
</details>
<!-- /diagram-text:auth0-flow -->

### 1. Create the Action

In the Auth0 Dashboard open *Actions > Library*, choose *Create Action > Build from scratch*, name it, and select the trigger **Login / Post Login**. Then:

1. Add a **Secret** named `NETLICENSING_API_KEY` with your API key.
2. Add the `axios` package as a **dependency** of the Action (Actions can use `npm` packages).
3. Paste the code below, then *Save Draft*, test it with the Test Runner, and *Deploy*. Auth0 runs only the deployed version.
4. Open *Actions > Flows*, select the **Login** flow, drag your Action into it, and select *Apply*.

### 2. The Action code

```javascript
const axios = require("axios");

const NLIC = "https://go.netlicensing.io/core/v2/rest";
const MODULE = "MGZRTP4UR"; // the product module you sell
const NS = "https://example.com/"; // a namespace you control

const prop = (node, name) => (node.property || []).find((p) => p.name === name)?.value;

exports.onExecutePostLogin = async (event, api) => {
  // The customer: the Auth0 organization if there is one, else the user's email.
  const licensee = event.organization ? event.organization.name : event.user.email;
  const key = `nl:${licensee}`;

  let result;
  const cached = api.cache.get(key);
  if (cached) {
    result = JSON.parse(cached.value);
  } else {
    result = { valid: false, expires: null };
    try {
      const res = await axios.post(
        `${NLIC}/licensee/${encodeURIComponent(licensee)}/validate`,
        "dryRun=true",
        {
          auth: { username: "apiKey", password: event.secrets.NETLICENSING_API_KEY },
          headers: { Accept: "application/json", "Content-Type": "application/x-www-form-urlencoded" },
          timeout: 5000,
        }
      );
      const item = (res.data.items?.item || []).find((i) => prop(i, "productModuleNumber") === MODULE);
      if (item) {
        const nested = item.list || [];
        result.valid =
          prop(item, "valid") === "true" || nested.some((l) => prop(l, "valid") === "true");
        result.expires = prop(item, "expires") || null;
      }
    } catch (err) {
      // An unknown licensee is HTTP 400 (NotFoundException); a network error or a timeout
      // lands here too. Here we treat all of them as "not licensed".
    }
    api.cache.set(key, JSON.stringify(result), { ttl: 5 * 60 * 1000 });
  }

  api.idToken.setCustomClaim(NS + "licensed", result.valid);
  api.accessToken.setCustomClaim(NS + "licensed", result.valid);
  if (result.expires) {
    api.accessToken.setCustomClaim(NS + "license_expires", result.expires);
  }
};
```

We ran this code against a real validation response from the NetLicensing API (with a stand-in for `axios` and for the Auth0 objects): a customer with a valid module got `licensed: true`, and an unknown customer got `false`. To refuse the login instead, add `if (!result.valid) api.access.deny("No valid license for this account.");` before the claims.

### 3. What the Action sends to NetLicensing

```bash
export NETLICENSING_LICENSEE_KEY="YOUR_NETLICENSING_LICENSEE_KEY"
curl --user "apiKey:$NETLICENSING_LICENSEE_KEY" --header "Accept: application/json" \
  --data "dryRun=true" \
  https://go.netlicensing.io/core/v2/rest/licensee/jane%40example.com/validate
```

The response has one `ProductModuleValidation` item per product module. Each item has a `valid` property; models such as Rental and Multi-feature also return `valid` per license or feature inside the item's `list`, which is why the code checks both. Time-based models add `expires`.

### 4. What your application receives

The ID token and the access token carry the claim, for example:

```json
{
  "https://example.com/licensed": true
}
```

## Sources

- [Auth0: Post Login trigger](https://auth0.com/docs/customize/actions/explore-triggers/post-login){:target="_blank"}{:rel="noopener nofollow"}
- [Auth0: Post Login event object](https://auth0.com/docs/actions/reference/post-login/post-login-event-object){:target="_blank"}{:rel="noopener nofollow"}
- [Auth0: Post Login API object](https://auth0.com/docs/actions/reference/post-login/post-login-api-object){:target="_blank"}{:rel="noopener nofollow"}
- [Auth0: Actions limitations](https://auth0.com/docs/customize/actions/limitations){:target="_blank"}{:rel="noopener nofollow"}
- [Auth0: Write your first Action](https://auth0.com/docs/customize/actions/write-your-first-action){:target="_blank"}{:rel="noopener nofollow"}
- [Auth0: Create custom claims](https://auth0.com/docs/secure/tokens/json-web-tokens/create-custom-claims){:target="_blank"}{:rel="noopener nofollow"}

---

You run this integration yourself; NetLicensing does not host an Auth0 connector. The Auth0 details on this page are based on the sources above, and the NetLicensing calls it relies on were tested against the live API. Auth0 changes its platform, so verify the details against the linked pages before you go live. Back to [Identity Providers](identity-providers).
