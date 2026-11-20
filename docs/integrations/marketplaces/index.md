---
layout: default
title: Cloud Marketplaces
parent: Integrations
nav_order: 2
has_children: true
has_toc: false
description: "Sell software on AWS Marketplace, the Microsoft commercial marketplace or Google Cloud Marketplace and let subscription events create and revoke licenses."
permalink: cloud-marketplaces
last_modified_at: 2026-11-20
---

{{ page.title }}
================

When a buyer purchases your product through a cloud marketplace, the marketplace tells your system about the subscription. A receiver in your own cloud account turns these notifications into NetLicensing licenses, using the [REST API](restful-api) and the same [event mapping](billing-platforms#event-mapping) as for billing platforms. A marketplace subscription is usually not a fixed paid period, so the license [follows the subscription](billing-platforms#grant-time): create it when the subscription starts and deactivate it when the subscription ends. The marketplace's customer or subscription id becomes the [licensee number](billing-platforms#platform-ids).

<a href="assets/images/integrations/marketplaces-flow.svg" class="imagelink" data-lightbox="marketplaces-flow" data-title="Cloud marketplace purchase to NetLicensing license" data-alt="A buyer purchases in a marketplace; the marketplace notifies your service, which resolves the buyer, approves and maps the purchase, then creates a licensee and license in NetLicensing.">
  <img alt="A buyer purchases in a marketplace; the marketplace notifies your service, which resolves the buyer, approves and maps the purchase, then creates a licensee and license in NetLicensing." src="assets/images/integrations/marketplaces-flow.svg" width="100%" />
</a>

<!-- diagram-text:marketplaces-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>The buyer purchases in a marketplace (AWS, Microsoft or Google).</li>
<li>The marketplace sends a notification to your service (SNS or EventBridge, webhook, or Pub/Sub).</li>
<li>Your service resolves the buyer, approves the purchase and maps it to a plan.</li>
<li>Your service creates a licensee and a license in NetLicensing.</li>
</ol>
</details>
<!-- /diagram-text:marketplaces-flow -->

| Marketplace | How it notifies you | Guide |
|-------------|---------------------|-------|
| AWS Marketplace | SNS topics (sellers registered on or before July 15, 2026) or EventBridge events; `ResolveCustomer` for the buyer | [AWS Marketplace](aws-marketplace) |
| Microsoft commercial marketplace | Connection webhook with a Microsoft Entra JWT: `Subscribe`, `ChangePlan`, `ChangeQuantity`, `Renew`, `Suspend`, `Unsubscribe`, `Reinstate` | [Microsoft Marketplace](azure-marketplace) |
| Google Cloud Marketplace | Pub/Sub events for accounts and entitlements, answered through the Partner Procurement API | [Google Cloud Marketplace](google-cloud-marketplace) |

Each marketplace requires you to be a registered seller with a listing; the guides state what we found in each marketplace's documentation. The marketplaces differ in how much they verify: AWS and Google deliver through services in your own cloud account, while Microsoft calls a public webhook that you must authenticate with the Entra token.
