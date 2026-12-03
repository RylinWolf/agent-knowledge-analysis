#!/usr/bin/env python3
"""检查并构建 knowledge-analysis 技能分发包。

作者：Rylin Wolf。
"""

import argparse
from pathlib import Path
import re
import sys
import tempfile
from typing import Any
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml


SKILL_NAME = "knowledge-analysis"
# 显式限定发布内容，避免将私有记录或开发文件带入安装包。
PACKAGE_FILES = (
    "SKILL.md",
    "LICENSE",
    "VERSION",
    "agents/openai.yaml",
    "references/classification.md",
    "references/handoff.md",
    "references/session-routing.md",
    "references/setup.md",
)
PROJECT_DOCS = (
    "README.md",
    "README.en.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "docs/maintenance.md",
    "tests/scenarios.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
)
ALLOWED_FRONTMATTER = {"name", "description", "license", "metadata", "allowed-tools"}
FRONTMATTER_PATTERN = re.compile(r"\A---\n(.*?)\n---(?:\n|\Z)", re.DOTALL)
VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
LINK_PATTERN = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")
MAX_DESCRIPTION_LENGTH = 1024
MIN_UI_DESCRIPTION_LENGTH = 25
MAX_UI_DESCRIPTION_LENGTH = 64
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
ZIP_FILE_MODE = 0o100644


def source_path(root: Path, relative: str) -> Path:
    """取得 root 下的普通源文件，拒绝符号链接与越界读取。"""
    candidate = root / relative
    components = [candidate, *candidate.parents]
    for component in components:
        if component == root:
            break
        if component.is_symlink():
            raise ValueError(f"{relative}：源文件或父目录不能是符号链接")

    resolved = candidate.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"{relative}：源文件超出项目目录")
    if not candidate.is_file():
        raise ValueError(f"{relative}：缺少源文件")
    return candidate


def yaml_mapping(text: str, label: str, errors: list[str]) -> dict[str, Any]:
    """解析 YAML 映射，将带位置的错误加入 errors。"""
    try:
        value = yaml.safe_load(text)
    except yaml.YAMLError as error:
        errors.append(f"{label}：YAML 无法解析：{error}")
        return {}
    if not isinstance(value, dict):
        errors.append(f"{label}：YAML 顶层必须是映射")
        return {}
    return value


def check_frontmatter(text: str, errors: list[str]) -> None:
    """检查技能的必需字段与元数据类型。"""
    match = FRONTMATTER_PATTERN.match(text)
    if match is None:
        errors.append("SKILL.md：缺少有效的 YAML frontmatter")
        return
    metadata = yaml_mapping(match.group(1), "SKILL.md", errors)
    unexpected = set(metadata) - ALLOWED_FRONTMATTER
    if unexpected:
        fields = ", ".join(str(field) for field in unexpected)
        errors.append(f"SKILL.md：不支持的字段：{fields}")
    if metadata.get("name") != SKILL_NAME:
        errors.append(f"SKILL.md：name 必须为 {SKILL_NAME}")

    description = metadata.get("description")
    if not isinstance(description, str):
        errors.append("SKILL.md：description 必须是非空字符串")
        return
    valid_length = 0 < len(description.strip()) <= MAX_DESCRIPTION_LENGTH
    has_angle_brackets = "<" in description or ">" in description
    if not valid_length or has_angle_brackets:
        errors.append("SKILL.md：description 为空、过长或含尖括号")
    if metadata.get("license") != "MIT":
        errors.append("SKILL.md：license 必须与项目 MIT 许可证一致")


def check_interface(text: str, errors: list[str]) -> None:
    """检查界面字段，避免无法被客户端解释的基础元数据。"""
    metadata = yaml_mapping(text, "agents/openai.yaml", errors)
    interface = metadata.get("interface")
    if not isinstance(interface, dict):
        errors.append("agents/openai.yaml：缺少 interface 映射")
        return
    display_name = interface.get("display_name")
    if not isinstance(display_name, str) or not display_name.strip():
        errors.append("agents/openai.yaml：display_name 必须是非空字符串")
    description = interface.get("short_description")
    if not isinstance(description, str):
        errors.append("agents/openai.yaml：short_description 必须是字符串")
        return
    valid_length = MIN_UI_DESCRIPTION_LENGTH <= len(description) <= MAX_UI_DESCRIPTION_LENGTH
    if not valid_length:
        errors.append("agents/openai.yaml：short_description 必须为 25–64 个字符")


def check_links(root: Path, relative: str, text: str, errors: list[str]) -> None:
    """检查内联本地文件链接，确保技能链接在分发后仍然可用。"""
    for destination in LINK_PATTERN.findall(text):
        try:
            parsed = urlsplit(destination)
        except ValueError:
            errors.append(f"{relative}：链接无法解析：{destination}")
            continue
        if parsed.scheme == "file":
            errors.append(f"{relative}：本地链接不能使用 file URI：{destination}")
            continue
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue

        local_path = Path(unquote(parsed.path))
        if local_path.is_absolute():
            errors.append(f"{relative}：本地链接不能使用绝对路径：{destination}")
            continue
        target = (root / relative).parent / local_path
        target = target.resolve()
        if not target.is_relative_to(root):
            errors.append(f"{relative}：链接超出项目目录：{destination}")
            continue
        if not target.is_file():
            errors.append(f"{relative}：本地链接不存在：{destination}")
            continue

        target_relative = target.relative_to(root).as_posix()
        is_package_document = relative in PACKAGE_FILES
        if is_package_document and target_relative not in PACKAGE_FILES:
            errors.append(f"{relative}：链接目标未在分发清单中：{destination}")


def validate_project(root: Path) -> list[str]:
    """检查 root 中的分发文件和已存在的项目文档，返回全部错误。"""
    root = root.resolve()
    errors: list[str] = []
    texts: dict[str, str] = {}
    for relative in PACKAGE_FILES:
        try:
            path = source_path(root, relative)
            texts[relative] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError, ValueError) as error:
            errors.append(str(error))
    if errors:
        return errors

    check_frontmatter(texts["SKILL.md"], errors)
    check_interface(texts["agents/openai.yaml"], errors)
    if VERSION_PATTERN.fullmatch(texts["VERSION"].strip()) is None:
        errors.append("VERSION：必须使用数字形式的主版本.次版本.修订版本")

    for relative in PROJECT_DOCS:
        if not (root / relative).exists():
            continue
        try:
            path = source_path(root, relative)
            texts[relative] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError, ValueError) as error:
            errors.append(str(error))
    for relative, text in texts.items():
        if relative.endswith(".md"):
            check_links(root, relative, text, errors)
    return errors


def build_package(root: Path, output_dir: Path) -> Path:
    """检查 root 后，向 output_dir 原子写入只含指定文件的分发包。"""
    root = root.resolve()
    errors = validate_project(root)
    if errors:
        raise ValueError("检查未通过：\n" + "\n".join(errors))

    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / f"{SKILL_NAME}-{version}.zip"
    with tempfile.NamedTemporaryFile(dir=output_dir, suffix=".zip", delete=False) as temporary:
        temporary_path = Path(temporary.name)

    try:
        # 固定顺序、时间和权限，使同一环境中的重复构建可比较。
        with ZipFile(temporary_path, "w") as archive:
            for relative in sorted(PACKAGE_FILES):
                path = source_path(root, relative)
                info = ZipInfo(f"{SKILL_NAME}/{relative}", date_time=ZIP_TIMESTAMP)
                info.create_system = 3
                info.external_attr = ZIP_FILE_MODE << 16
                info.compress_type = ZIP_DEFLATED
                archive.writestr(info, path.read_bytes())
        temporary_path.replace(destination)
    finally:
        temporary_path.unlink(missing_ok=True)
    return destination


def main() -> int:
    """解析维护命令，返回用于本地与 CI 的退出码。"""
    parser = argparse.ArgumentParser(description="检查或构建 knowledge-analysis 技能")
    parser.add_argument("command", choices=("check", "build"))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path)
    arguments = parser.parse_args()

    try:
        if arguments.command == "build":
            output_dir = arguments.output_dir or arguments.root / "dist"
            destination = build_package(arguments.root, output_dir)
            print(f"分发包已生成：{destination}")
            return 0
        errors = validate_project(arguments.root)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print("技能元数据、版本与本地文件链接检查通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
