# Kitful Skills

Free skills for Claude Code, Codex, Cursor, Gemini CLI and other coding agents. Each one does a single writing, SEO or marketing job, runs without a key or an account, and is tested before it ships.

## Install

All skills, any agent:

```bash
npx skills add Kitful/seo-skills
```

One skill:

```bash
npx skills add Kitful/seo-skills --skill article-humanizer
```

Claude Code plugin:

```
/plugin marketplace add Kitful/seo-skills
/plugin install kitful-skills@kitful
```

## Skills

| Skill | What it does |
| --- | --- |
| [article-humanizer](skills/article-humanizer/SKILL.md) | Rewrites an article so it stops reading as AI-written. Facts, numbers, links and the search keyword stay as they are. |
| [seo-title](skills/seo-title/SKILL.md) | Writes article titles for a search phrase in the shapes ranking pages use, or checks a title and fixes only what is wrong with it. |
| [article-intro](skills/article-intro/SKILL.md) | Writes or fixes an article's intro so it opens on the reader's situation and gives the answer early, from the draft's own facts. |
| [listicle](skills/listicle/SKILL.md) | Writes a list article in one of nine shapes from the facts you paste. An item with no sourced fact is left out, never invented. |
| [comparison-article](skills/comparison-article/SKILL.md) | Writes an A vs B article: a summary table, a section per criterion, a review per option and a "choose X if" verdict, from your notes or pages. |
| [how-to-article](skills/how-to-article/SKILL.md) | Writes a how-to from your notes or pages, with numbered steps that read like a help doc. A step no source describes is left out. |
| [brand-voice](skills/brand-voice/SKILL.md) | Learns a voice from three or more samples as rules with quoted evidence, and holds a draft to it without changing its facts. |
| [content-brief](skills/content-brief/SKILL.md) | Reads the pages that rank for a search phrase, picks a model page, and outlines the article with word budgets and sourced facts. |
| [faq-section](skills/faq-section/SKILL.md) | Writes or repairs an article's FAQ and its FAQPage JSON-LD, with questions no section answers and answers from the article only. |
| [youtube-to-article](skills/youtube-to-article/SKILL.md) | Turns a YouTube video or transcript into a blog article with the video embedded, using only what the speaker says. Fetches captions with yt-dlp. |
| [article-images](skills/article-images/SKILL.md) | Plans an article's pictures and writes an image prompt and alt text for each in one style, drawing only what each section says. |
| [search-console-wins](skills/search-console-wins/SKILL.md) | Reads a Search Console export and lists the pages or queries at positions 8 to 30, with a low click rate or losing clicks, each with its fix. |
| [content-refresh](skills/content-refresh/SKILL.md) | Decides from a post's Search Console queries whether it needs an edit and in which section, then drafts each edit from the post and your notes. |
| [internal-links](skills/internal-links/SKILL.md) | Adds internal links to an article from your sitemap, on phrases the article already has, without changing a word. |
| [topical-map](skills/topical-map/SKILL.md) | Plans a site's pillar pages and cluster articles with write order and internal links, or checks a map you already have. |
| [blog-seo-check](skills/blog-seo-check/SKILL.md) | Checks one article against an on-page SEO checklist (title, meta, headings, links, sources) and gives evidence and fixes. |
| [store-blog-ideas](skills/store-blog-ideas/SKILL.md) | Plans blog ideas from a Shopify or WooCommerce store's own products, each with a search phrase, title and the products it features. |
| [buying-guide](skills/buying-guide/SKILL.md) | Writes a how-to-choose guide around a store's own products, from their product data only, with no price, stock, sale or review claims. |
| [product-description](skills/product-description/SKILL.md) | Writes or fixes product page copy from the facts you give, with a details table, search title and meta description, never inventing a spec. |
| [alternatives-page](skills/alternatives-page/SKILL.md) | Writes or fact-checks an "X alternative" page where every rival fact comes from the rival's own site, with its URL and read date. |
| [competitor-teardown](skills/competitor-teardown/SKILL.md) | Works out how a rival gets customers from its llms.txt, sitemap, pricing page and MCP server card, citing the page behind each claim. |
| [launch-directories](skills/launch-directories/SKILL.md) | Plans where to list a new product and in what order, with each directory's rules and listing copy that fits them, or checks your launch plan. |

More are on the way.

## How to use one

Ask in plain words, for example "humanize this article" with the text pasted in or a file path. In Claude Code you can also call a skill by name: `/article-humanizer`.

## How they are made

- One job per skill, named for the job.
- Short: a skill loads in about a thousand words.
- Nothing invented: a skill never adds a fact, a figure or an experience your text does not have.
- Tested: each skill has drafts and a checker under [`tests/`](tests).

## Who makes these

[Kitful](https://kitful.ai) writes and publishes search-ready articles for your site. These skills carry the same writing rules, free.

## License

MIT
