---
name: complementary-plugins
description: List and install plugins that complement aliexpress-israel-skills: aliexpress-shopper. Use on "related plugins".
---

# Complementary plugins

Plugins that split a job with `aliexpress-israel-skills` or hand work to and from it.

| Plugin | Marketplace | What it adds | Repo |
|--------|-------------|--------------|------|
| `aliexpress-shopper` | `danielrosehill` | Browser-driven AliExpress shopping assistant for Claude in Chrome | https://github.com/danielrosehill/Aliexpress-Shopper |

## Procedure

1. Show the table above. Mark any plugin already installed (`claude plugins list`).
2. For each one the user wants, install it:
   ```bash
   claude plugins marketplace add danielrosehill/Claude-Code-Plugins   # once per machine
   claude plugins install aliexpress-shopper@danielrosehill
   ```
3. If the user's setup discovers skills on demand instead of installing plugins (a skills catalogue or
   gateway), say so and don't install: search the catalogue for the plugin name instead.

## How they fit

- aliexpress-shopper drives AliExpress for any locale, aliexpress-israel-skills adds Israel delivery and customs.
