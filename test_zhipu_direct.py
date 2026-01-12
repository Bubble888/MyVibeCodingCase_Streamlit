"""
直接测试智谱 API - 不通过 Streamlit
"""

from zhipuai import ZhipuAI

# 请在下面填入你的 API Key
api_key = input('请输入你的智谱 API Key: ').strip()

if api_key:
    try:
        print('正在创建客户端...')
        client = ZhipuAI(api_key=api_key)

        print('正在发送测试请求...')
        response = client.chat.completions.create(
            model='glm-4',
            messages=[{'role': 'user', 'content': 'Hello, please reply "test successful"'}],
            stream=False
        )
        print('✅ 测试成功!')
        print('回复:', response.choices[0].message.content)
    except Exception as e:
        print('❌ 测试失败:', type(e).__name__)
        print('错误:', str(e))
else:
    print('未输入 API Key')
