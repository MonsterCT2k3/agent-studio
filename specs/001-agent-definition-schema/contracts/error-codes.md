# Contract: Validation Error Codes (agentstudio/v1)

Codes are **stable identifiers**. Messages may change; codes change only via a new contract version.
"Fatal" means validation stops after this issue (FR-014).

| Code | Fatal | Meaning |
|---|---|---|
| `package_not_found` | yes | The given path does not exist |
| `manifest_not_found` | yes | Directory has no `agent.yaml` / `agent.yml` / `agent.json` |
| `manifest_ambiguous` | yes | More than one manifest file in the directory |
| `unsafe_path` | yes | Reference is absolute, contains `..`, or resolves outside the package (symlink escape) |
| `file_not_found` | no | Referenced file does not exist |
| `not_a_file` | no | Referenced path is a directory or special file |
| `file_type_not_allowed` | no* | Extension not allowed for that role (*fatal for the manifest) |
| `file_too_large` | yes | A file exceeds 1 MiB |
| `package_too_large` | yes | Total bytes read exceed 5 MiB |
| `too_many_files` | yes | More than 100 files would be read |
| `encoding_error` | yes | File is not valid UTF-8 |
| `parse_error` | yes | YAML/JSON syntax error (line/column when available) |
| `duplicate_key` | yes | Same key twice in one mapping |
| `yaml_alias_not_allowed` | yes | YAML anchors/aliases are not supported |
| `yaml_tag_not_allowed` | yes | Non-standard YAML tag (e.g. `!!python/...`) |
| `invalid_root` | yes | Document root is not a mapping/object |
| `unsupported_api_version` | yes | `apiVersion` is not `agentstudio/v1` |
| `unsupported_section` | no | Section reserved for a future version (e.g. `tools`) |
| `unsupported_value` | no | Value valid in the contract but not supported yet (e.g. `execution_mode: hybrid`) |
| `missing_field` | no | Required field absent |
| `unknown_field` | no | Field not defined in the schema (message may suggest a close match) |
| `invalid_type` | no | Wrong type (e.g. string where number expected) |
| `invalid_value` | no | Value not in allowed set (e.g. wrong `kind`) |
| `invalid_format` | no | String does not match the required pattern (e.g. `slug`) |
| `out_of_range` | no | Number or length/count outside allowed bounds |
| `empty_value` | no | Required text is empty or whitespace only |
| `invalid_combination` | no | Mutually exclusive fields both set, or neither set (e.g. `instructions.source` and `instructions.text`) |

Every code MUST have at least one test fixture producing it (SC-002).
