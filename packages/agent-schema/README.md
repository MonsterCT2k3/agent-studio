# agentstudio-schema

The `agentstudio/v1` **Agent Definition** contract for Agent Studio, plus a safe loader, a
validator, a normalizer and the `agentstudio` CLI.

- **Agent Package**: what you author. It is a directory with `agent.yaml` (or `agent.yml` /
  `agent.json`), and its system instructions may live in a separate `.md`/`.txt` file.
- **Agent Definition**: the canonical, self-contained JSON that the runtime consumes. Instructions
  are inlined, defaults are filled, and no file paths remain.

See ADR-0004 (`docs/adr/0004-agent-package-vs-agent-definition.md`) for why both forms exist.

## Writing an agent

Minimal package:

```yaml
# my-agent/agent.yaml
apiVersion: agentstudio/v1
kind: Agent
metadata:
  slug: my-agent            # lowercase letters, digits, hyphens
  name: My Agent
spec:
  model:
    provider: openai        # any provider identifier
    name: gpt-4.1-mini      # any model name
  instructions:
    source: prompts/system.md   # or: text: "You are ..."
```

Every field, its default and its limits are described in the JSON Schemas:

- `schemas/agent-package.v1.schema.json`: the authoring form. Point your editor's YAML schema
  mapping here for autocompletion.
- `schemas/agent-definition.v1.schema.json`: the canonical form.

A fuller example is in `examples/agents/customer-support/`.

The rules are strict by design:
- unknown fields are rejected (with a "did you mean" hint);
- values are not coerced (`"10"` is not a number);
- sections planned for later versions (`tools`, `knowledge`, `workflow`, …) are rejected with
  `unsupported_section`;
- only `execution_mode: autonomous` is supported for now.

## CLI

```bash
uv run agentstudio validate <package-dir-or-manifest> [--format text|json]
uv run agentstudio normalize <package-dir-or-manifest> [--output FILE]
uv run agentstudio schema [--form definition|package] [--output FILE]
```

Exit codes: `0` success, `1` invalid package, `2` usage or system error. Full contract:
`specs/001-agent-definition-schema/contracts/cli.md`.

Every issue has a stable `code`, the `file`, the field `path` and, for YAML, a `line`/`column`.
All codes are listed in `specs/001-agent-definition-schema/contracts/error-codes.md`.

## Safety limits

Loading a package never executes code and never reads outside the package directory:

- absolute paths, `..` segments and symlinks resolving outside the package are rejected;
- YAML anchors/aliases, non-standard tags (e.g. `!!python/...`) and duplicate keys are rejected;
- at most 1 MiB per file, 5 MiB per package and 100 files are read;
- manifests must be `.yaml`/`.yml`/`.json`, prompt files `.md`/`.txt`, and all files UTF-8.

## Library use

```python
from agentstudio_schema import validate_package, to_canonical_json

result = validate_package("examples/agents/customer-support")
if result.valid:
    print(to_canonical_json(result.definition))
else:
    for issue in result.issues:
        print(issue.code, issue.path, issue.message)
```

## Regenerating the JSON Schemas

The schemas are generated from the Pydantic models in `src/agentstudio_schema/models.py`. After
changing a model, run:

```bash
uv run agentstudio schema --form definition --output packages/agent-schema/schemas/agent-definition.v1.schema.json
uv run agentstudio schema --form package --output packages/agent-schema/schemas/agent-package.v1.schema.json
```

CI fails if the committed schemas are stale.
