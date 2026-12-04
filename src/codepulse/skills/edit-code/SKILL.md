---
name: edit-code
description: Modify an existing root-level source file at the user's request. Inspect existing code for reviews and explanations.
---

Use `inspect_workspace` to find and read the target. For an explicit edit, preserve unrelated content, then call `write_code_file` with the same filename, the full updated text, `overwrite: true`, and the inspected `sha256` as `expected_sha256`. If the file changed since inspection, read it again before retrying. Re-read the file to confirm the saved content. If the target is in a subdirectory, explain that writes are limited to the workspace root.

For a review or explanation, report findings in chat and cite the relevant files. Call the writer only when the request includes a change.
