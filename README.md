# amplifier-review

Amplifier-powered code review CLI — pipe in a diff, get a structured review.

## Quick Start

```bash
# Pipe a diff from stdin
cat diff.patch | amplifier-review

# Or read from a file
amplifier-review --file diff.patch
```

## Flags

| Flag | Values | Default | Description |
|------|--------|---------|-------------|
| `--format` | `text`, `markdown` | `text` | Output format |
| `--focus` | `security`, `performance`, `amplifier-conventions` | _(none)_ | Optional focus area |
| `--file` | `PATH` | _(stdin)_ | Read diff from file instead of stdin |

## Examples

```bash
# Review with markdown output
git diff HEAD~1 | amplifier-review --format markdown

# Focus on security issues
git diff main..feature | amplifier-review --focus security

# Review a saved patch file
amplifier-review --file changes.patch --format markdown --focus performance
```
