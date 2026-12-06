---
layout: default
title: Starter Kits and Plugins
parent: Integrations
nav_order: 7
has_children: true
has_toc: false
description: "Open-source starting points that already speak to NetLicensing: a Laravel boilerplate with membership management and a WordPress plugin for licensing plugins and themes."
permalink: starter-kits
last_modified_at: 2026-12-06
---

{{ page.title }}
================

Integrations connect NetLicensing to the systems around you. Starter kits and plugins go one step further: they are open-source projects in which licensing is already wired in, so you start from a working application, theme or plugin instead of a blank page. Each one is maintained by Labs64, and each guide here shows how the kit uses NetLicensing, so that you can adapt it to your own product.

| Starter kit | Built on | What NetLicensing does in it | Guide |
|-------------|----------|------------------------------|-------|
| **Laravel Boilerplate** | Laravel 13, PHP 8.4+ | Membership plans and features, sold in the NetLicensing Shop and checked on every request | [Laravel Membership Management](laravel-membership-management) |
| **PluginPass** | WordPress 6.8+, PHP 8.2+ | Activates, validates and sells licenses for your own WordPress plugins and themes | [WordPress Plugin and Theme Licensing](wordpress-plugin-licensing) |
| **NetLicensing Demo Application** | PHP, Docker | Working code for validating customers and acquiring licenses, to copy snippets from | [Source on GitHub](https://github.com/Labs64/NetLicensing-Demo){:target="_blank"}{:rel="noopener"} |

## Which one do I need?

| You are building | Start here |
|------------------|------------|
| A Laravel application with sign-in, an admin area and paid plans | [Laravel Membership Management](laravel-membership-management) |
| A premium WordPress plugin or theme with a free and a PRO version | [WordPress Plugin and Theme Licensing](wordpress-plugin-licensing) |
| An application on another framework | The [PHP](php-software-licensing), [Java](java-software-licensing), [.NET](dotnet-software-licensing), [JavaScript](javascript-software-licensing) or [Python](python-software-licensing) guide, and the [client libraries](client-libraries) |
| Billing in a system you already run | [Integrations](integrations) |

## What they have in common

Every kit follows the same pattern. You define products, plans and features in NetLicensing, and the kit asks NetLicensing whether a customer may use something. Your code does not store prices, plan rules or expiry dates, so you can change a plan in the console without a release.

- The customer is a [licensee](licensee-services), created automatically on the first check when the product has *Licensee auto-create* switched on.
- The check is a [licensee validation](licensee-services#validate-licensee) with an [API key](security#api-key-identification) that has the role *Licensee*.
- Buying and renewing go through the [NetLicensing Shop](netlicensing-shop).

## Your project is not listed?

Open-source starter kits for other frameworks are welcome. Tell us what you are building at [info@netlicensing.io](mailto:info@netlicensing.io), or start a discussion in the [NetLicensing Community](https://github.com/Labs64/NetLicensing-Community){:target="_blank"}{:rel="noopener"}.
