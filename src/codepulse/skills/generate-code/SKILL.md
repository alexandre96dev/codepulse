---
name: generate-code
description: Generate code for a requested program, feature, script, or project and save the deliverables in the workspace root.
---

A request to make code includes saving it. Honor the requested language and filenames. If a name is unspecified, choose a descriptive one with the language's usual extension. Use `inspect_workspace` when project context is needed.

Call `write_code_file` once per deliverable with its filename and complete source text, without Markdown fences. Use root-level filenames for all deliverables and keep references between them consistent. If a file already exists, choose a distinct filename unless the user requested an edit to the existing file.

Before ending the turn, check that each requested deliverable has a successful write result. If a write reports a syntax warning, inspect the saved file and use the edit workflow to correct it. List the confirmed paths and identify any files still pending. Report file operations separately from execution or tests.
