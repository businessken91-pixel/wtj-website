# Deploying and editing this site

The site is nine static pages generated from one source file. Pushing to `main`
publishes it to Cloudflare Pages automatically.

## One-time setup

The workflow needs three values before it can publish. Until they exist it still
runs: it rebuilds, checks the output, and passes — it just skips the publish
step and prints what is missing. Nothing else is required — no build service, no
npm, no Node toolchain.

**1. Create a Cloudflare API token**

In the Cloudflare dashboard: My Profile → API Tokens → Create Token → use the
**Edit Cloudflare Workers** template, or a custom token with:

| Scope | Permission |
|---|---|
| Account → Cloudflare Pages | Edit |

**2. Add the secrets** in GitHub: Settings → Secrets and variables → Actions →
*Secrets* tab:

| Name | Value |
|---|---|
| `CLOUDFLARE_API_TOKEN` | the token from step 1 |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare dashboard → Workers & Pages → Account ID in the right sidebar |

**3. Add the project name** on the same page, under the *Variables* tab:

| Name | Value |
|---|---|
| `CLOUDFLARE_PROJECT_NAME` | the Pages project name, e.g. `wtj-website` |

That last one is a variable rather than a secret because it is not sensitive and
it is useful to see it in the workflow logs.

### If the Pages project is already connected to GitHub

Cloudflare can build from Git directly, without this workflow. If that is how the
project is set up, either delete `.github/workflows/deploy.yml` and let
Cloudflare handle it, or disconnect the Git integration in the Pages project so
the two do not both deploy and race each other. Running both is the one
configuration to avoid.

If you keep Cloudflare's Git integration instead, set the build command to
`python3 build.py` and the output directory to `/`.

## What happens on a push

1. Rebuilds the nine pages from `src/site.html`.
2. **Fails the build if the committed output does not match** — this catches the
   case where someone edited a generated `index.html` instead of the source, a
   change that would otherwise be silently overwritten on the next build.
3. Assembles a `dist/` containing only what the browser needs. `src/` and
   `build.py` are deliberately left out so they are not served publicly.
4. Checks all fifteen expected files are present.
5. Publishes to Cloudflare Pages.

Pull requests deploy to their own preview URL, so a change can be viewed before
it reaches the live site.

## Editing the site

**Page content** — edit `src/site.html`, then run:

```bash
python3 build.py
```

Commit both the source and the regenerated files. Do not edit `index.html` or
any `<subdirectory>/index.html` directly; they are generated, and the build will
reject the change.

**Page titles, meta descriptions, and URLs** — these are *not* in
`src/site.html`. They live in the `PAGES` dictionary at the top of `build.py`,
one entry per page:

```python
'athletes': ('athletes/', 'athletes',
             "National Athletes | World Taekwondo Jamaica",
             "Team Jamaica: the athletes who compete for Jamaica ..."),
```

The four values are the URL path, the nav id, the `<title>`, and the meta
description. Changing the first value changes the page's URL — update
`sitemap.xml` expectations and any inbound links if you do.

**Adding a page** — add a `<div id="page-yourslug" class="page">` block to
`src/site.html`, add a matching entry to `PAGES`, add a nav link, then rebuild.

## Files

| Path | |
|---|---|
| `src/site.html` | **source of truth** — edit this |
| `build.py` | generator; also holds per-page titles and descriptions |
| `index.html`, `about/`, … | generated, committed so the site works without a build step |
| `styles.css`, `app.js` | generated, shared across all pages |
| `_headers` | Cloudflare Pages caching and security headers |
| `logo.jpg`, `og-image.jpg` | images referenced by absolute paths |
| `robots.txt`, `sitemap.xml` | search engine directives; sitemap is generated |

## Verifying a deploy

After it completes, check that a sub-route loads directly rather than only via
the nav — that is what the routing work exists for:

```
https://worldtaekwondojamaica.com/athletes/
```

A 404 there means the subdirectories did not upload.
