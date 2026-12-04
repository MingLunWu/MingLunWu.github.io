# Byte and Ink

This repository contains the Hugo source for [minglunwu.com](https://minglunwu.com).

## Local development

Preview the site locally:

```bash
hugo serve
```

Create a production build locally if needed:

```bash
hugo --minify
```

`public/` is a generated build artifact and should not be committed.

## Deployment

Production deployment is handled by GitHub Actions in [`.github/workflows/gh-pages.yml`](./.github/workflows/gh-pages.yml).

The current workflow is:

1. Push source changes to `master`.
2. GitHub Actions runs `hugo --minify`.
3. The generated site is deployed to GitHub Pages.

## Customization

Site-specific styles live in `assets/css/custom.css`. The local `layouts/partials/head.html`
uses Hugo Pipes (`resources.Get | minify | fingerprint`) to publish compressed CSS with a
content hash in its filename. Edit the source file; do not edit or commit generated CSS.
Google Fonts is linked directly from the head rather than imported by the CSS.

`params.custom_css` remains available for extra static or external stylesheets. Do not add
`css/custom.css` there: that path now resolves to the theme's legacy WordPress stylesheet.
The unused `zanshang.css` link has been removed; the theme submodule remains unchanged.

After building, verify stylesheet references with `python3 tests/check_styles.py public`.

Article-page structure customizations should live in `layouts/_default/single.html` and local partials in `layouts/partials/`.

Current article-specific partials:

1. `layouts/partials/post-related-notes.html`
2. `layouts/partials/post-comments.html`
3. `layouts/partials/post-newsletter.html`

Article-page integrations are configured in `config.toml`:

1. `params.utterances`
2. `params.newsletter`

Sidebar structure is overridden locally in `layouts/partials/sidebar.html` and split into:

1. `layouts/partials/sidebar-profile.html`
2. `layouts/partials/sidebar-links.html`
3. `layouts/partials/sidebar-featured-tags.html`
4. `layouts/partials/sidebar-friends.html`
