"""
测试 API Key 传递问题
"""

from zhipuai import ZhipuAI

# 测试 API Key - 请换成你的真实 API Key
test_key = "your_api_key_here"

print(f"API Key 长度: {len(test_key)}")
print(f"API Key 前4位: {test_key[:4]}")

if test_key == "your_api_key_here" or len(test_key) < 10:
    print("请先在脚本中填入你的真实 API Key")
else:
    try:
        client = ZhipuAI(api_key=test_key)
        response = client.chat.completions.create(
            model='glm-4',
            messages=[{'role': 'user', 'content': 'Hello'}],
            stream=False
        )
        print("测试成功！回复:", response.choices[0].message.content)
    except Exception as e:
        print(f"测试失败: {type(e).__name__}: {e}")
