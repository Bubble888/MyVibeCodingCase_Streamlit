"""
前端功能自动化测试脚本
"""

import os
import sys
from data_loader import ingest_knowledge


def test_knowledge_engine():
    """测试知识库引擎完整流程"""
    print("=" * 60)
    print("🧪 开始功能测试 - Pissa-OS 知识库引擎")
    print("=" * 60)
    print()

    # 测试场景1：基本功能测试
    print("📋 测试场景1：基本文件清洗功能")
    print("-" * 60)

    source = "raw_data"
    target = "clean_db"

    print(f"源目录: {source}")
    print(f"目标目录: {target}")
    print()

    try:
        result = ingest_knowledge(source, target)

        print("\n✅ 测试场景1 - 通过")
        print(f"   - 扫描文件总数: {result['success_count'] + result['skipped_count']}")
        print(f"   - 成功入库数量: {result['success_count']}")
        print(f"   - 跳过文件数量: {result['skipped_count']}")

        # 验证结果
        assert result['success_count'] == 4, f"预期成功4个文件，实际{result['success_count']}"
        assert result['skipped_count'] == 2, f"预期跳过2个文件，实际{result['skipped_count']}"
        print("   ✅ 所有断言通过")

    except Exception as e:
        print(f"\n❌ 测试场景1 - 失败: {str(e)}")
        return False

    print()

    # 测试场景2：文件名冲突处理
    print("📋 测试场景2：文件名冲突自动重命名")
    print("-" * 60)

    # 创建同名文件
    with open(f"{source}/company_doc1.txt", "w") as f:
        f.write("更新版本的企业文档")
    with open(f"{source}/strategy.md", "w") as f:
        f.write("# 更新后的战略")

    print("已创建同名文件，测试冲突处理...")
    print()

    try:
        result2 = ingest_knowledge(source, target)

        print("\n✅ 测试场景2 - 通过")
        print(f"   - 成功处理文件: {result2['processed_files']}")

        # 检查是否有时间戳文件（格式: filename_YYYYMMDD_HHMMSS.ext）
        import re
        timestamp_pattern = re.compile(r'.*_\d{8}_\d{6}\.\w+$')
        timestamp_files = [f for f in result2['processed_files'] if timestamp_pattern.match(f)]
        assert len(timestamp_files) >= 2, f"预期至少2个时间戳文件，实际{len(timestamp_files)}"
        print(f"   ✅ 检测到 {len(timestamp_files)} 个带时间戳的重命名文件")

    except Exception as e:
        print(f"\n❌ 测试场景2 - 失败: {str(e)}")
        return False

    print()

    # 测试场景3：目录不存在的情况
    print("📋 测试场景3：错误处理 - 源目录不存在")
    print("-" * 60)

    try:
        result3 = ingest_knowledge("nonexistent_dir", target)
        print("\n❌ 测试场景3 - 失败: 应该抛出异常")
        return False
    except FileNotFoundError as e:
        print("\n✅ 测试场景3 - 通过")
        print(f"   ✅ 正确捕获异常: {str(e)}")

    print()

    # 最终统计
    print("=" * 60)
    print("🎉 所有测试场景通过！")
    print("=" * 60)
    print()
    print("📊 最终测试统计:")
    print(f"   ✅ 场景1: 基本文件清洗 - 通过")
    print(f"   ✅ 场景2: 文件名冲突处理 - 通过")
    print(f"   ✅ 场景3: 错误处理 - 通过")
    print()

    # 显示目标目录内容
    print("📁 目标目录 (clean_db) 文件列表:")
    print("-" * 60)
    for file in os.listdir(target):
        file_path = os.path.join(target, file)
        if os.path.isfile(file_path):
            size = os.path.getsize(file_path)
            print(f"   {file:40} ({size} bytes)")

    return True


if __name__ == "__main__":
    success = test_knowledge_engine()
    sys.exit(0 if success else 1)
