"""
Gemini API 测试脚本
用于验证 Google AI Studio API Key 是否正常工作
"""

import google.generativeai as genai

def test_gemini_api(api_key):
    """
    测试 Gemini API 连接

    Args:
        api_key: Google AI Studio API Key
    """
    print("=" * 60)
    print("🧪 Gemini API 连接测试")
    print("=" * 60)
    print()

    try:
        # 配置 API Key
        genai.configure(api_key=api_key)
        print("✅ API Key 配置成功")
        print()

        # 创建模型
        model = genai.GenerativeModel('gemini-1.5-flash')
        print("✅ 模型 'gemini-1.5-flash' 加载成功")
        print()

        # 发送测试消息
        print("📤 发送测试消息...")
        response = model.generate_content("你好，请用一句话介绍你自己。")
        print()

        print("📥 AI 回复:")
        print("-" * 60)
        print(response.text)
        print("-" * 60)
        print()

        print("=" * 60)
        print("🎉 Gemini API 测试成功！")
        print("=" * 60)
        return True

    except Exception as e:
        print()
        print("=" * 60)
        print("❌ Gemini API 测试失败")
        print("=" * 60)
        print(f"错误信息: {str(e)}")
        print()

        # 提供诊断建议
        error_str = str(e).lower()

        if 'api key' in error_str or 'invalid' in error_str or 'unauthorized' in error_str:
            print("💡 可能原因：API Key 无效")
            print("   请检查：")
            print("   1. API Key 是否正确复制")
            print("   2. API Key 是否来自 https://aistudio.google.com/app/apikey")
            print("   3. Gemini API 是否已启用")

        elif 'quota' in error_str or '429' in error_str or 'limit' in error_str:
            print("💡 可能原因：API 配额问题")
            print("   免费层每分钟/每天有请求次数限制")

        elif 'model' in error_str or 'not found' in error_str:
            print("💡 可能原因：模型不可用")
            print("   请检查 Gemini API 是否已正确启用")

        else:
            print("💡 请检查网络连接和 API Key 配置")

        return False


if __name__ == "__main__":
    import sys

    print("请输入您的 Google Gemini API Key (从 https://aistudio.google.com/app/apikey 获取):")
    api_key = input().strip()

    if not api_key:
        print("❌ 错误：API Key 不能为空")
        sys.exit(1)

    success = test_gemini_api(api_key)
    sys.exit(0 if success else 1)
