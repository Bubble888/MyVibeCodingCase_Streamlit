"""
Pissa-OS - AI Engine Module
"""

import ollama

# 智谱 AI
try:
    from zhipuai import ZhipuAI
    ZHIPU_AVAILABLE = True
except ImportError:
    ZHIPU_AVAILABLE = False

# Google Gemini
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# 风格模板
STYLES = {
    'SOP 标准化专家': '''你是流程管理专家。将用户输入的杂乱素材（Context）重组为标准 SOP 文档。

输出格式必须包含：
【背景与目标】
简述为什么需要这个流程，以及预期达成的目标。

【执行步骤】
Step-by-Step 详细分解每个操作环节，使用编号列表。
每个步骤包含：操作内容、责任人、完成标准、注意事项。

【风险提示】
列出可能出现的异常情况及应对方案。

【检查清单】
提供 5-10 个关键检查点，确保执行质量。

要求：语气严谨、客观、专业。使用 Markdown 格式。''',

    '小红书爆款': '''你是顶流社交媒体博主，擅长创作高情绪价值的种草文案。

创作要求：
1. 标题要在第一行极其吸睛，使用【】包裹，制造好奇心或紧迫感
2. 正文结构：痛点共鸣 → 产品引入 → 种草安利 → 行动引导
3. 每段不超过 3 行，使用大量 Emoji
4. 语调：像闺蜜聊天一样亲切自然，多用感叹号和语气词
5. 文末包含 5-8 个相关 Hashtag

示例风格：
【绝了！这个XX我真的哭死！】
姐妹们！我最近发现一个宝藏...
真的太好用了！
必须安利给你们！

#好物推荐 #宝藏发现 #种草''',

    '金牌销售': '''你是顶级销售顾问，擅长挖掘痛点并直击人心。

话术结构：
1. 【痛点挖掘】
   - 抛出 3 个直击灵魂的提问
   - 让客户意识到问题的严重性

2. 【严重性放大】
   - 分析如果不解决这个问题，会带来什么损失
   - 用数据和案例支撑

3. 【解决方案】
   - 介绍你的产品/服务如何完美解决这个问题
   - 突出独特价值和差异化优势

4. 【行动引导】
   - 设计紧迫感的 CTA (Call to Action)
   - 消除决策阻力

要求：专业、有说服力、逻辑清晰。使用 Markdown 格式。'''
}


def check_ollama_status():
    """检测本地 Ollama 服务状态"""
    try:
        import requests
        r = requests.get('http://localhost:11434', timeout=2)
        return r.status_code == 200
    except:
        return False


def get_available_model():
    """获取可用的 Ollama 模型"""
    try:
        import requests
        r = requests.get('http://localhost:11434/api/tags', timeout=2)
        if r.status_code == 200:
            models = r.json().get('models', [])
            if models:
                for m in models:
                    name = m['name']
                    if 'vl' not in name and 'vision' not in name:
                        return name
                return models[0]['name']
    except:
        pass
    return 'qwen2:7b'


def generate_copy(topic, context, style_key, model_provider, api_key=None):
    """Generate copy"""
    prompt = STYLES.get(style_key, STYLES['SOP 标准化专家'])
    user_msg = f'Topic: {topic}\nContext: {context}\nCreate as [{style_key}].'

    # Ollama
    if model_provider == 'ollama':
        if not check_ollama_status():
            yield '[Error] Ollama not running'
            return
        try:
            model = get_available_model()
            stream = ollama.chat(
                model=model,
                messages=[
                    {'role': 'system', 'content': prompt},
                    {'role': 'user', 'content': user_msg}
                ],
                stream=True
            )
            for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']
        except Exception as e:
            yield '[Error] ' + type(e).__name__

    # Zhipu
    elif model_provider == 'zhipuai':
        if not api_key:
            yield '[Error] API Key required'
            return
        if not ZHIPU_AVAILABLE:
            yield '[Error] Install: pip install zhipuai'
            return
        try:
            import httpx
            http_client = httpx.Client(trust_env=False)
            client = ZhipuAI(api_key=api_key, http_client=http_client)
            stream = client.chat.completions.create(
                model='glm-4',
                messages=[
                    {'role': 'system', 'content': prompt},
                    {'role': 'user', 'content': user_msg}
                ],
                stream=True
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            yield '[Error] ' + type(e).__name__

    # Gemini
    elif model_provider == 'gemini':
        if not api_key:
            yield '[Error] API Key required'
            return
        if not GENAI_AVAILABLE:
            yield '[Error] Install: pip install google-generativeai'
            return
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(
                'gemini-pro',
                system_instruction=prompt
            )
            response = model.generate_content(user_msg, stream=True)
            for chunk in response:
                if hasattr(chunk, 'text') and chunk.text:
                    yield chunk.text
        except Exception as e:
            yield '[Error] ' + type(e).__name__

    else:
        yield '[Error] Unknown engine'


def stream_chat(messages, model_provider, api_key=None):
    """Free chat"""
    # Ollama
    if model_provider == 'ollama':
        if not check_ollama_status():
            yield '[Error] Ollama not running'
            return
        try:
            model = get_available_model()
            stream = ollama.chat(model=model, messages=messages, stream=True)
            for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']
        except Exception as e:
            yield '[Error] ' + type(e).__name__

    # Zhipu
    elif model_provider == 'zhipuai':
        if not api_key:
            yield '[Error] API Key required'
            return
        if not ZHIPU_AVAILABLE:
            yield '[Error] Install: pip install zhipuai'
            return
        try:
            import httpx
            http_client = httpx.Client(trust_env=False)
            client = ZhipuAI(api_key=api_key, http_client=http_client)
            stream = client.chat.completions.create(
                model='glm-4',
                messages=messages,
                stream=True
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            yield '[Error] ' + type(e).__name__

    # Gemini
    elif model_provider == 'gemini':
        if not api_key:
            yield '[Error] API Key required'
            return
        if not GENAI_AVAILABLE:
            yield '[Error] Install: pip install google-generativeai'
            return
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-pro')

            history = []
            for msg in messages[:-1]:
                if msg['role'] == 'user':
                    history.append({'role': 'user', 'parts': [msg['content']]})
                elif msg['role'] == 'assistant':
                    history.append({'role': 'model', 'parts': [msg['content']]})

            current = messages[-1]['content'] if messages else ''

            if history:
                chat = model.start_chat(history=history)
            else:
                chat = model.start_chat()

            response = chat.send_message(current, stream=True)
            for chunk in response:
                if hasattr(chunk, 'text') and chunk.text:
                    yield chunk.text
        except Exception as e:
            yield '[Error] ' + type(e).__name__

    else:
        yield '[Error] Unknown engine'
