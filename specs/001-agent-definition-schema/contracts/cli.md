# Contract: `agentstudio` CLI (F001 subset)

## Commands

```text
agentstudio validate  <path> [--format text|json]
agentstudio normalize <path> [--output FILE]
agentstudio schema    [--form definition|package] [--output FILE]
agentstudio --version
```

`<path>` is either a **package directory** (containing exactly one manifest) or a **single manifest
file**. In the second case the file's directory is the package root, which lets an already normalized
definition be re-validated (spec US3 scenario 4).

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Success (valid / output written) |
| `1` | Package is invalid (validation issues reported) |
| `2` | Usage error or unexpected system error (bad arguments, cannot write output) |

## Output

**`validate --format text`** (default) writes human-readable lines to stdout:

```text
INVALID  examples/bad-agent  (2 issues)
agent.yaml:7:5  spec.model.temperature  out_of_range  Value must be between 0 and 2 (got 3.5)
agent.yaml:3:3  metadata.slg  unknown_field  Unknown field 'slg' (did you mean 'slug'?)
```

The first line on success is `VALID  <path>`.

**`validate --format json`** writes exactly one JSON document to stdout:

```json
{
  "valid": false,
  "path": "examples/bad-agent",
  "issues": [
    {
      "code": "out_of_range",
      "message": "Value must be between 0 and 2 (got 3.5)",
      "file": "agent.yaml",
      "path": "spec.model.temperature",
      "line": 7,
      "column": 5
    }
  ]
}
```

**`normalize`**:
- When valid, writes the canonical Agent Definition JSON (see research R11) to `--output` or stdout. Exit 0.
- When invalid, writes nothing to stdout or the output file, prints issues (text format) to stderr. Exit 1.

**`schema`** writes the JSON Schema for the chosen form (default `definition`) to `--output` or stdout.

## Guarantees

- No network access, no code execution, no writes except the explicit `--output` file.
- stdout carries only the requested output; diagnostics go to stderr.
