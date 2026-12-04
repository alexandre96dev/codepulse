import ast
import json
from hashlib import sha256
from pathlib import Path, PureWindowsPath

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class InspectWorkspaceInput(BaseModel):
    path: str = Field(default=".", description="Path relative to the workspace root.")


class WriteCodeFileInput(BaseModel):
    filename: str = Field(description="Filename in the project root, such as app.py or Makefile.")
    content: str = Field(description="Complete source text without Markdown fences.")
    overwrite: bool = Field(
        default=False, description="False for a new file. True for a requested edit."
    )
    expected_sha256: str | None = Field(
        default=None, description="For an edit, copy sha256 from inspect_workspace."
    )


def _protected(path: Path) -> bool:
    names = (part.rstrip(" .").lower() for part in path.parts)
    return any(
        name in {".git", ".env"}
        or (name.startswith(".env.") and name != ".env.example")
        for name in names
    )


def _resolve(root: Path, path: str) -> Path:
    relative = Path(path)
    if (
        relative.anchor
        or PureWindowsPath(path).anchor
        or ".." in relative.parts
        or ":" in path
        or any(PureWindowsPath(part).is_reserved() for part in relative.parts)
        or _protected(relative)
    ):
        raise ValueError("Use an allowed path relative to the workspace root.")

    target = (root / relative).resolve()
    if not target.is_relative_to(root) or _protected(target.relative_to(root)):
        raise ValueError("The resolved path must stay inside the workspace.")
    return target


class InspectWorkspaceTool(BaseTool):
    name: str = "inspect_workspace"
    description: str = (
        "Identify a project file or directory. List directory entries or read UTF-8 text."
    )
    args_schema: type[BaseModel] = InspectWorkspaceInput
    root: Path = Field(default_factory=Path.cwd, exclude=True)

    def _run(self, path: str = ".") -> str:
        try:
            root = self.root.resolve(strict=True)
            target = _resolve(root, path)
            if target.is_dir():
                entries = []
                for entry in sorted(target.iterdir()):
                    child = (Path(path) / entry.name).as_posix()
                    try:
                        resolved = _resolve(root, child)
                    except (OSError, RuntimeError, ValueError):
                        continue
                    if resolved.is_dir():
                        entries.append({"path": child, "type": "directory"})
                    elif resolved.is_file():
                        entries.append({"path": child, "type": "file"})
                return json.dumps({"path": path, "type": "directory", "entries": entries})
            if target.is_file():
                try:
                    data = target.read_bytes()
                    content = data.decode("utf-8")
                except UnicodeDecodeError:
                    return json.dumps(
                        {"path": path, "type": "file", "content_error": "Not UTF-8 text."}
                    )
                return json.dumps(
                    {
                        "path": path,
                        "type": "file",
                        "content": content,
                        "sha256": sha256(data).hexdigest(),
                    },
                    ensure_ascii=False,
                )
            raise ValueError("Choose an existing file or directory.")
        except (OSError, RuntimeError, ValueError) as error:
            return json.dumps({"error": str(error)}, ensure_ascii=False)


class WriteCodeFileTool(BaseTool):
    name: str = "write_code_file"
    description: str = (
        "Save complete source text to a filename in the project root, with no "
        "directories in the filename. Editing an existing file requires overwrite "
        "and the sha256 returned by inspect_workspace."
    )
    args_schema: type[BaseModel] = WriteCodeFileInput
    root: Path = Field(default_factory=Path.cwd, exclude=True)

    def _run(
        self,
        filename: str,
        content: str,
        overwrite: bool = False,
        expected_sha256: str | None = None,
    ) -> str:
        try:
            if (
                not filename
                or filename != filename.rstrip(" .")
                or any(char in filename for char in '/\\<>:"|?*')
            ):
                raise ValueError("Provide a filename in the project root.")
            root = self.root.resolve(strict=True)
            target = _resolve(root, filename)
            if target != root / filename or (root / filename).is_symlink():
                raise ValueError("Choose a regular file in the project root.")

            data = content.encode("utf-8")
            if overwrite and expected_sha256 is not None:
                if not target.is_file():
                    raise ValueError("The inspected file no longer exists.")
                with target.open("r+b") as file:
                    saved = file.read()
                    saved.decode("utf-8")
                    if sha256(saved).hexdigest() != expected_sha256:
                        raise ValueError("File contents changed. Inspect the file again.")
                    file.seek(0)
                    file.write(data)
                    file.truncate()
            else:
                if not content.strip():
                    raise ValueError("Supply the complete source text to create a code file.")
                with target.open("xb") as file:
                    file.write(data)
            result: dict[str, str | int] = {"path": filename, "bytes_written": len(data)}
            if target.suffix.lower() == ".py":
                try:
                    ast.parse(content, filename=filename)
                except SyntaxError as error:
                    result["syntax_warning"] = f"Python line {error.lineno}: {error.msg}"
            return json.dumps(result, ensure_ascii=False)
        except FileExistsError:
            return json.dumps({
                "error": "File already exists. Choose a different filename for new code. "
                "For a requested edit, inspect the file and supply its sha256."
            })
        except (OSError, RuntimeError, ValueError) as error:
            return json.dumps({"error": str(error)}, ensure_ascii=False)
