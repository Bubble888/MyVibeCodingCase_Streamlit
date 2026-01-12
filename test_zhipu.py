"""
测试智谱 API 连接
"""

# 先测试基础连接
import requests

print("=" * 50)
print("1. 测试基础网络连接...")
print("=" * 50)

try:
    r = requests.get('https://open.bigmodel.cn', timeout=5)
    print(f"✅ 基础连接成功: {r.status_code}")
except Exception as e:
    print(f"❌ 基础连接失败: {e}")

print()

# 测试智谱 API
print("=" * 50)
print("2. 测试智谱 API...")
print("=" * 50)

from zhipuai import ZhipuAI

api_key = input("请输入智谱 API Key: ").strip()

if not api_key:
    print("❌ 未输入 API Key")
else:
    try:
        print(f"正在创建客户端...")
        client = ZhipuAI(api_key=api_key)
        print("✅ 客户端创建成功")

        print("正在发送测试请求...")
        response = client.chat.completions.create(
            model='glm-4',
            messages=[{'role': 'user', 'content': '你好，请回复"测试成功"'}],
            stream=False
        )
        print(f"✅ API 调用成功")
        print(f"回复: {response.choices[0].message.content}")

    except Exception as e:
        print(f"❌ API 调用失败: {type(e).__name__}")
        print(f"错误详情: {str(e)}")

        # 打印更详细的错误信息
        import traceback
        print("\n详细堆栈:")
        traceback.print_exc()
