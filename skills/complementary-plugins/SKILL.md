---
name: complementary-plugins
description: List and install plugins that complement aliexpress-shopper: aliexpress-israel-skills. Use on "related plugins".
---

# Complementary plugins

Plugins that split a job with `aliexpress-shopper` or hand work to and from it.

| Plugin | Marketplace | What it adds | Repo |
|--------|-------------|--------------|------|
| `aliexpress-israel-skills` | `danielrosehill` | AliExpress shopping skills for Israel-based buyers — honest deep search that resolves true SKU prices behind anchored and bundle cards,… | https://github.com/danielrosehill/Aliexpress-Israel-Skills |

## Procedure

1. Show the table above. Mark any plugin already installed (`claude plugins list`).
2. For each one the user wants, install it:
   ```bash
   claude plugins marketplace add danielrosehill/Claude-Code-Plugins   # once per machine
   claude plugins install aliexpress-israel-skills@danielrosehill
   ```
3. If the user's setup discovers skills on demand instead of installing plugins (a skills catalogue or
   gateway), say so and don't install: search the catalogue for the plugin name instead.

## How they fit

- aliexpress-shopper drives AliExpress for any locale, aliexpress-israel-skills adds Israel delivery and customs.
