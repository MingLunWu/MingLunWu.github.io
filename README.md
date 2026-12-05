# Byte and Ink

This repository contains the Hugo source for [minglunwu.com](https://minglunwu.com).

## Collaboration

- [BACKLOG.md](./BACKLOG.md): 重構與版面優化候選工作。

## Local development

Use Hugo **0.110.0**, matching `.hugo-version` and the pinned version in
`.github/workflows/gh-pages.yml`. Before previewing or building, check `hugo version`.
If your system Hugo differs, install the matching binary from the
[Hugo 0.110.0 release](https://github.com/gohugoio/hugo/releases/tag/v0.110.0)
outside this repository and put its directory first in your shell's `PATH`.
The version file records the required version; it does not switch binaries automatically.
When changing versions, update both pins and verify URLs, RSS and Algolia output.

For a fresh checkout, initialize the pinned theme:

```bash
git submodule update --init --recursive
```

Preview the site locally:

```bash
hugo serve
```

Create a production build locally if needed:

```bash
hugo --minify
```

`public/` is a generated build artifact and should not be committed.

Verify Markdown image loading and local image dimensions:

```bash
python3 tests/check_image_loading.py
```

The image render hook keeps the first Markdown image eager and lazy-loads later images.
It reads JPEG/PNG/GIF dimensions from page bundles and local files under `content/` or `static/`, including URLs pointing to the site's own host. External images keep their URLs without a build-time fetch.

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
4. `layouts/partials/post-about.html`

「About Byte & Ink」由 `post-about.html` 自動附加在 `notes` 文章正文後，
新文章不需再複製此段；共用文字與連結統一修改該 partial。
獨立頁面不顯示，既有 `#about-byte--ink` 錨點保留；RSS 仍使用文章摘要。
建置後可執行 `python3 tests/check_post_about.py public` 檢查是否重複或套用到其他頁面。

Article-page integrations are configured in `config.toml`:

1. `params.utterances`
2. `params.newsletter`

Utterances loads automatically within 600px of the comment section using
`static/js/post-comments.js`. Browsers without IntersectionObserver load it immediately.
The existing repository and issue mapping remain configured in `params.utterances`.
Verify the loader with `node tests/check_comment_loading.js`.

Sidebar structure is overridden locally in `layouts/partials/sidebar.html` and split into:

1. `layouts/partials/sidebar-profile.html`
2. `layouts/partials/sidebar-links.html`
3. `layouts/partials/sidebar-featured-tags.html`
4. `layouts/partials/sidebar-friends.html`

## Tags and related articles

Active article tags use the 16 topics defined on [the tags page](content/tags/_index.md).
Use one or two tags for the main subjects; mixed-topic articles may use up to three.
Use `AI` for generative AI and collaboration, `Machine Learning` for model/data work;
use `Obsidian` for tool-specific content and `Knowledge Management` for general methods.
Avoid format labels such as `Tool`, `thought`, `Note` and `Book`. Categories retain their
existing role as series/navigation entries.

See Also matches shared tags and shows up to three other notes. With no matches, it
keeps a link to explore other topics. Legacy tag aliases are maintained in the tag
`_index.md` files; broad retired tags lead to the tags overview.

Verify with `python3 tests/check_related.py` (or pass the Hugo binary path).

For a clean production build, validate tag coverage and legacy redirects with
`python3 tests/check_tags.py /path/to/public`. This check expects published repository
content; untracked local notes and ignored templates may still use old tags.
Aliases preserve canonical legacy tag URLs and actual numbered pages; old automatic
`/page/1/` aliases and retired tag-specific RSS feeds are not migrated.
