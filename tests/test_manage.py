"""维护工具的输入与分发行为回归测试。

作者：Rylin Wolf。
"""

from pathlib import Path
import shutil
import tempfile
import unittest
from zipfile import ZipFile

from scripts.manage import PACKAGE_FILES, build_package, validate_project


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class MaintenanceTests(unittest.TestCase):
    """使用合成临时工作区验证维护工具，不运行模型或投递资料。"""

    def setUp(self) -> None:
        """为每个测试复制可安装的技能文件，隔离公开源码。"""
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "source"
        self.root.mkdir()
        for relative in PACKAGE_FILES:
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PROJECT_ROOT / relative, destination)

    def test_rejects_missing_description(self) -> None:
        """缺少必需字段时返回问题，不能将可解析 YAML 当作有效技能。"""
        content = "---\nname: knowledge-analysis\nlicense: MIT\n---\n技能说明\n"
        (self.root / "SKILL.md").write_text(content, encoding="utf-8")
        errors = validate_project(self.root)
        self.assertTrue(any("description" in error for error in errors))

    def test_rejects_missing_evidence_link(self) -> None:
        """维护时删掉被引用的参考文件，应使检查失败。"""
        skill = self.root / "SKILL.md"
        with skill.open("a", encoding="utf-8") as stream:
            stream.write("\n[缺失参考](references/missing.md)\n")
        self.assertTrue(validate_project(self.root))

    def test_rejects_link_outside_workspace(self) -> None:
        """即使外部文件存在，也不能把本机文件作为可分发的文档依赖。"""
        outside = self.root.parent / "outside.md"
        outside.write_text("合成的外部文件。", encoding="utf-8")
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as stream:
            stream.write("\n[外部文件](../outside.md)\n")
        self.assertTrue(validate_project(self.root))

    def test_rejects_unshipped_document_dependency(self) -> None:
        """仓库内能打开的链接，若安装包缺少目标，仍然需要拒绝。"""
        (self.root / "development.md").write_text("开发资料。", encoding="utf-8")
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as stream:
            stream.write("\n[开发资料](development.md)\n")
        with self.assertRaises(ValueError):
            build_package(self.root, self.root.parent / "dist")

    def test_rejects_machine_local_links(self) -> None:
        """即使目标在当前源码内，也不能依赖只在本机成立的路径。"""
        target = self.root / "references/classification.md"
        skill = self.root / "SKILL.md"
        original = skill.read_text(encoding="utf-8")
        for destination in (target.as_posix(), target.as_uri()):
            with self.subTest(destination=destination):
                content = original + f"\n[本机文件]({destination})\n"
                skill.write_text(content, encoding="utf-8")
                self.assertTrue(validate_project(self.root))

    def test_rejects_linked_package_source(self) -> None:
        """拒绝通过符号链接将仓库外的内容读入分发包。"""
        target = self.root / "references/classification.md"
        outside = self.root.parent / "outside.md"
        outside.write_text("合成的外部文件。", encoding="utf-8")
        target.unlink()
        target.symlink_to(outside)
        with self.assertRaises(ValueError):
            build_package(self.root, self.root.parent / "dist")

    def test_rejects_version_with_path_components(self) -> None:
        """版本不能改变输出文件名的路径范围。"""
        (self.root / "VERSION").write_text("../../elsewhere\n", encoding="utf-8")
        output = self.root.parent / "dist"
        with self.assertRaises(ValueError):
            build_package(self.root, output)
        self.assertFalse(output.exists())

    def test_package_is_isolated_repeatable_and_installable(self) -> None:
        """不带入额外记录，重复构建一致，解压后仍可独立检查。"""
        # 以下内容均为合成数据，用来证明分发清单不会递归收集目录。
        (self.root / "session.json").write_text('{"synthetic": true}', encoding="utf-8")
        inbox = self.root / "inbox"
        inbox.mkdir()
        (inbox / "synthetic.md").write_text("合成的私有记录。", encoding="utf-8")
        (self.root / "development.md").write_text("开发资料。", encoding="utf-8")

        first = build_package(self.root, self.root.parent / "first")
        second = build_package(self.root, self.root.parent / "second")
        self.assertEqual(first.read_bytes(), second.read_bytes())
        installed = self.root.parent / "installed"
        with ZipFile(first) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertIn("knowledge-analysis/SKILL.md", names)
            self.assertIn("knowledge-analysis/LICENSE", names)
            self.assertIn("knowledge-analysis/references/classification.md", names)
            self.assertFalse(any("inbox/" in name for name in names))
            self.assertFalse(any("session.json" in name for name in names))
            self.assertFalse(any("development.md" in name for name in names))
            archive.extractall(installed)
        self.assertEqual([], validate_project(installed / "knowledge-analysis"))


if __name__ == "__main__":
    unittest.main()
