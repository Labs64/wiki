---
layout: default
title: Identity Providers
parent: Integrations
nav_order: 6
has_children: true
has_toc: false
description: "Put NetLicensing entitlements into sign-in tokens: Auth0, Okta, Keycloak and Microsoft Entra ID validate the user and add claims."
permalink: identity-providers
last_modified_at: 2026-11-20
---

{{ page.title }}
================

An identity provider can call your service while it builds a token. Your service asks NetLicensing whether the user's customer has a valid license and returns the answer as a claim, so the application receives the entitlement together with the identity.

<a href="assets/images/integrations/identity-flow.svg" class="imagelink" data-lightbox="identity-flow" data-title="Sign-in with a license check" data-alt="A user signs in; the identity provider calls your service through a hook while it builds the token, and your service validates the license in NetLicensing and adds claims.">
  <img alt="A user signs in; the identity provider calls your service through a hook while it builds the token, and your service validates the license in NetLicensing and adds claims." src="assets/images/integrations/identity-flow.svg" width="100%" />
</a>

<!-- diagram-text:identity-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>The user signs in at the identity provider.</li>
<li>While it builds the token, the identity provider calls your service through a hook.</li>
<li>Your service validates the licensee in NetLicensing and adds the license claims to the token.</li>
</ol>
</details>
<!-- /diagram-text:identity-flow -->

| Identity provider | Hook | Guide |
|-------------------|------|-------|
| Auth0 | Post Login Action (`onExecutePostLogin`) | [Auth0](auth0) |
| Okta | Token inline hook (`com.okta.oauth2.tokens.transform`) | [Okta](okta) |
| Keycloak | User attribute written through the Admin REST API, copied into the token by a token mapper | [Keycloak](keycloak) |
| Microsoft Entra ID | Custom claims provider, event `OnTokenIssuanceStart` | [Microsoft Entra ID](entra-id) |

Keycloak has no hook of this kind in the documentation we read, so its guide pushes the license status into a user attribute ahead of the sign-in instead.

The older Labs64 sample, [NetLicensing-Auth0](https://github.com/Labs64/NetLicensing-Auth0){:target="_blank"}{:rel="noopener"}, is built on Auth0 *Rules*. [Auth0 states](https://auth0.com/docs/customize/rules){:target="_blank"}{:rel="noopener nofollow"} that Rules are read-only since November 18, 2024 and reach end of life on January 31, 2028. Use the [Auth0 guide](auth0), which is based on Actions.

## What your service does

1. Receive the hook call and read the user's identifier (for example the email).
2. Call [validate licensee](licensee-services#validate-licensee) with an [API key](security#api-key-identification) that has the role `ROLE_APIKEY_LICENSEE`. The licensee `number` can be the identifier itself, or the identifier can be an [alias](aliases).
3. Return a small, explicit claim, such as the validation result.

## Plan for the limits

The identity providers set their own limits for the call. Auth0 gives a Post Login Action 20 seconds in total, and the trigger also runs when a refresh token is exchanged. Okta's token inline hook has a default timeout of 3 seconds and no retries, and if your service is too slow Okta continues with the original token. Entra ID restricts the returned claims to strings and string arrays with a total size of 3 KB. Read the limits on each guide, keep the service fast, and [cache validation results](faq-validation-frequency) instead of validating on every token.
