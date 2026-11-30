# Site build tools

Scripts used to build Elementor sites over MCP. They read the login from environment variables:
`WP_URL` (e.g. https://example.com), `WP_USER`, `WP_APP_PASSWORD`.

The site needs Elementor 4+ with MCP turned on, and the `wp-plugins/html-sections-mcp.zip` plugin active.

- `wpmcp.py`: small MCP client (`init()`, `tool()`, `ability()`).
- `build_pages.py <export folder>`: creates every page in `PAGES-AND-SLUGS.csv` as a draft, with the right
  parent, slug and template, one full width zero padding container per `NN-*.html` file plus `schema.html` last,
  and verifies each widget by sha256. Resumable via `state.json` in the current folder.

Plugin abilities: `html-sections/add-to-draft`, `html-sections/list`, `html-sections/page-css`,
`html-sections/replace-in-widget`.

Known fixes: a "plain" hero needs page CSS
`.P-hero.P-hero--plain{min-height:0!important;justify-content:flex-start!important}` and
`.P-hero.P-hero--plain .P-hero__inner{padding-top:clamp(32px,4vw,56px)!important}` (P = page class prefix).
