# AI-Powered SEO Content Production Research

This repository collects high-signal public material from practitioners actively publishing about AI-powered SEO content production, AI search visibility, GEO/AEO, content systems, and content distribution.

## Why this topic

AI is changing how content is created, optimized, discovered, cited, and recommended. I chose this topic because it combines:
- SEO fundamentals
- AI-assisted content workflows
- changing search behavior
- citation / visibility systems
- distribution and brand authority

## Why these experts

I prioritized practitioners who:
- actively publish on AI search / SEO / content systems
- have original frameworks, data, or experiments
- are useful for building a future playbook
- represent different angles:
  - AI visibility
  - optimization
  - search behavior
  - distribution
  - workflow execution
  - scale

## What was collected

- `research/sources.md`
  - 10 experts
  - original profile links
  - recent public source URLs
  - brief annotations
- `research/linkedin-posts/`
  - LinkedIn posts organized by author
  - original URLs + verified summaries
- `research/youtube-transcripts/`
  - transcripts organized by video
  - fetched using API
- `research/other/`
  - notes, themes, and additional materials

## Collection method

- LinkedIn posts:
  - original public URLs identified manually from public web results
  - summarized from publicly visible text unless fully verified
- YouTube transcripts:
  - fetched with `youtube-transcript-api`
- Repo work:
  - intended to be executed with Claude Code or Codex

## Quality rule

If full text is not directly verified, do not invent it.
Store the original URL first, then collect the text with tooling or manual verification.

## Progress checklist

- [x] Topic selected
- [x] 10 experts selected
- [x] Source manifest created
- [x] YouTube video manifest created
- [ ] YouTube transcripts fetched
  - transcript fetch attempted; blocked by YouTube IP restrictions and logged in `data/transcript_errors.csv`
- [x] LinkedIn post files completed
- [x] Additional notes synthesized