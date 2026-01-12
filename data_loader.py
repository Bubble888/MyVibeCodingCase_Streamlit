"""
RAG 知识库预处理模块 - 数据加载器

用于扫描、筛选和移动有效知识文件到目标目录。
"""

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple


def ingest_knowledge(source_dir: str, target_dir: str) -> Dict:
    """
    扫描并处理知识库文件

    Args:
        source_dir: 源目录路径，包含待导入的知识文件
        target_dir: 目标目录路径，有效文件将被移动到这里

    Returns:
        包含处理结果的字典，格式：
        {
            "success_count": int,          # 成功处理的文件数
            "skipped_count": int,          # 跳过的无效文件数
            "processed_files": List[str],  # 成功处理的文件名列表
            "skipped_files": List[str]     # 跳过的无效文件名列表
        }
    """
    # 支持的有效文件格式
    VALID_EXTENSIONS = {'.txt', '.doc', '.docx', '.pdf', '.md', '.csv'}

    # 初始化结果统计
    result = {
        "success_count": 0,
        "skipped_count": 0,
        "processed_files": [],
        "skipped_files": []
    }

    # 验证目录是否存在
    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"源目录不存在: {source_dir}")

    # 确保目标目录存在
    os.makedirs(target_dir, exist_ok=True)

    # 扫描源目录下的所有文件
    source_path = Path(source_dir)
    files = [f for f in source_path.iterdir() if f.is_file()]

    if not files:
        print(f"警告: 源目录 {source_dir} 中没有找到任何文件")
        return result

    print(f"开始扫描目录: {source_dir}")
    print(f"找到 {len(files)} 个文件\n")

    # 处理每个文件
    for file_path in files:
        file_ext = file_path.suffix.lower()

        # 检查文件格式是否有效
        if file_ext not in VALID_EXTENSIONS:
            print(f"⚠️  跳过无效格式: {file_path.name} ({file_ext})")
            result["skipped_count"] += 1
            result["skipped_files"].append(file_path.name)
            continue

        # 生成目标文件路径
        target_path = Path(target_dir) / file_path.name

        # 安全移动逻辑：处理文件名冲突
        if target_path.exists():
            # 生成带时间戳的新文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_name = f"{file_path.stem}_{timestamp}{file_ext}"
            target_path = Path(target_dir) / new_name
            print(f"📝 文件冲突，重命名为: {new_name}")

        # 移动文件
        try:
            shutil.move(str(file_path), str(target_path))
            result["success_count"] += 1
            result["processed_files"].append(target_path.name)
            print(f"✅ 成功处理: {file_path.name} -> {target_path.name}")
        except Exception as e:
            print(f"❌ 移动失败: {file_path.name} - {str(e)}")
            result["skipped_count"] += 1
            result["skipped_files"].append(file_path.name)

    # 打印处理摘要
    print("\n" + "=" * 50)
    print("📊 处理完成统计")
    print("=" * 50)
    print(f"✅ 成功处理: {result['success_count']} 个文件")
    print(f"⚠️  跳过文件: {result['skipped_count']} 个文件")
    print("=" * 50)

    return result


if __name__ == "__main__":
    # 测试代码
    test_source = "./test_data/source"
    test_target = "./test_data/target"

    # 创建测试目录和文件
    os.makedirs(test_source, exist_ok=True)

    # 创建一些测试文件
    (Path(test_source) / "doc1.txt").write_text("文档1内容", encoding="utf-8")
    (Path(test_source) / "doc2.pdf").write_text("PDF内容", encoding="utf-8")
    (Path(test_source) / "doc3.md").write_text("# Markdown文档", encoding="utf-8")
    (Path(test_source) / "data.csv").write_text("name,age\nAlice,30", encoding="utf-8")
    (Path(test_source) / "image.png").write_bytes(b"fake_image")

    print("创建测试文件完成\n")

    # 运行导入
    result = ingest_knowledge(test_source, test_target)

    print("\n结果字典:", result)
