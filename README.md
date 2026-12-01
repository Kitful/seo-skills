# Kitful Skills

Free skills for Claude Code, Codex, Cursor, Gemini CLI and other coding agents. Each one does a single writing, SEO or marketing job, runs without a key or an account, and is tested before it ships.

## Install

All skills, any agent:

```bash
npx skills add Kitful/skills
```

One skill:

```bash
npx skills add Kitful/skills --skill article-humanizer
```

Claude Code plugin:

```
/plugin marketplace add Kitful/skills
/plugin install kitful-skills@kitful
```

## Skills

| Skill | What it does |
| --- | --- |
| [article-humanizer](skills/article-humanizer/SKILL.md) | Rewrites an article so it stops reading as AI-written. Facts, numbers, links and the search keyword stay as they are. |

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
