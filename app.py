"""
Pissa-OS - Enterprise Second Brain
"""

import streamlit as st
import time
import os
import json
from data_loader import ingest_knowledge
from ai_engine import check_ollama_status, generate_copy, stream_chat


# 页面配置
st.set_page_config(
    page_title="Pissa-OS",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化 session state
if 'current_page' not in st.session_state:
    st.session_state.current_page = "知识库引擎"
if 'source_dir' not in st.session_state:
    st.session_state.source_dir = ""
if 'target_dir' not in st.session_state:
    st.session_state.target_dir = ""
if 'source_expander' not in st.session_state:
    st.session_state.source_expander = False
if 'target_expander' not in st.session_state:
    st.session_state.target_expander = False

# AI 引擎相关
if 'model_provider' not in st.session_state:
    st.session_state.model_provider = 'ollama'

# 自由对话相关
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# API Key 存储（在 session 中，每次重置后需要重新输入）
if 'zhipu_api_key' not in st.session_state:
    st.session_state.zhipu_api_key = ''
if 'gemini_api_key' not in st.session_state:
    st.session_state.gemini_api_key = ''


# 获取当前目录下的子目录列表
def get_subdirectories(path="."):
    """获取指定路径下的所有子目录"""
    try:
        if os.path.exists(path):
            dirs = [d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))]
            return sorted(dirs)
        return []
    except Exception:
        return []


def save_to_knowledge_base(content, metadata=None):
    """
    将生成的内容保存到知识库

    Args:
        content: 生成的文本内容
        metadata: 元数据字典（选题、风格、时间等）
    """
    knowledge_file = 'data/knowledge_base.json'

    # 确保 data 目录存在
    os.makedirs('data', exist_ok=True)

    # 构建知识条目
    entry = {
        'content': content,
        'metadata': metadata or {},
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }

    # 读取现有知识库
    try:
        if os.path.exists(knowledge_file):
            with open(knowledge_file, 'r', encoding='utf-8') as f:
                knowledge = json.load(f)
        else:
            knowledge = {'entries': []}

        # 追加新条目
        knowledge['entries'].append(entry)

        # 保存回文件
        with open(knowledge_file, 'w', encoding='utf-8') as f:
            json.dump(knowledge, f, ensure_ascii=False, indent=2)

        return True

    except Exception as e:
        st.error(f"保存失败：{str(e)}")
        return False


# 自定义 CSS - Apple 简约风格
st.markdown("""
<style>
    /* 隐藏默认的 radio 样式 */
    .stRadio [role=radiogroup] {
        gap: 0.5rem;
    }
    .stRadio [role=radio] {
        border: 1px solid transparent;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        transition: all 0.2s ease;
        background: transparent;
    }
    /* 选中状态：边框，颜色与背景一致 */
    .stRadio [role=radio][aria-checked=true] {
        border: 1.5px solid #007AFF;
        background: rgba(0, 122, 255, 0.08);
    }
    /* 悬停状态：边框，颜色与背景明显区分 */
    .stRadio [role=radio]:hover {
        border: 1.5px solid #007AFF;
        background: rgba(0, 122, 255, 0.12);
    }
    /* 未选中状态：融入背景 */
    .stRadio [role=radio][aria-checked=false] {
        border: 1px solid transparent;
        background: transparent;
    }

    .main-title {
        font-size: 2.5rem;
        font-weight: 600;
        color: #1d1d1f;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3rem;
        font-size: 1.1rem;
        font-weight: 500;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .metric-card {
        background: #f5f5f7;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
    }
    .coming-soon {
        text-align: center;
        padding: 4rem 2rem;
        color: #86868b;
    }
    .coming-soon h2 {
        font-size: 2rem;
        margin-bottom: 1rem;
    }
    /* 输入框样式 - 添加边框 */
    .stTextInput > div > div > input {
        border: 1.5px solid #d1d1d6;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        background-color: #ffffff;
        color: #1d1d1f;
        font-size: 1rem;
        transition: all 0.2s;
    }
    .stTextInput > div > div > input:focus {
        border-color: #007AFF;
        box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.1);
        outline: none;
    }
    .stTextInput > div > div > input::placeholder {
        color: #86868b;
        opacity: 0.7;
    }
    /* 文件夹选择按钮样式 */
    .folder-btn {
        padding: 0.3rem 0.8rem;
        font-size: 0.9rem;
        border: 1px solid #d1d1d6;
        border-radius: 6px;
        background: #f5f5f7;
        transition: all 0.2s;
    }
    .folder-btn:hover {
        background: #e8e8ed;
        border-color: #c7c7cc;
    }
</style>
""", unsafe_allow_html=True)


# 侧边导航栏
with st.sidebar:
    st.markdown("### 🧠 Pissa-OS")
    st.markdown("---")

    # 自定义导航按钮
    pages = ["知识库引擎", "爆款流水线", "💬 自由对话", "情报刺客"]

    for page_name in pages:
        if st.button(
            page_name,
            key=f"nav_{page_name}",
            use_container_width=True
        ):
            st.session_state.current_page = page_name
            st.rerun()

    st.markdown("---")

    # AI 引擎设置
    st.markdown("### ⚙️ AI 引擎设置")

    # 检测 Ollama 状态
    ollama_status = check_ollama_status()
    if ollama_status:
        st.success('🟢 本地引擎就绪')
    else:
        st.warning('🔴 本地引擎离线')

    # 引擎选择
    st.session_state.model_provider = st.radio(
        "选择 AI 大脑",
        options=['ollama', 'zhipuai', 'gemini'],
        format_func=lambda x: {
            'ollama': '🖥️ 本地 Qwen (免费)',
            'zhipuai': '☁️ 云端 GLM-4 (智谱)',
            'gemini': '☁️ 云端 Gemini Pro (Google)'
        }.get(x, x),
        index=['ollama', 'zhipuai', 'gemini'].index(st.session_state.model_provider) if st.session_state.model_provider in ['ollama', 'zhipuai', 'gemini'] else 0
    )

    # API Key 输入（仅云端模式）
    if st.session_state.model_provider == 'zhipuai':
        api_key = st.text_input(
            "智谱 API Key",
            type="password",
            help="获取地址：https://open.bigmodel.cn/usercenter/apikeys",
            value=st.session_state.zhipu_api_key,
            placeholder="sk-...",
            key="zhipu_api_key_input"
        )
        # 使用 on_change 回调来保存
        st.session_state.zhipu_api_key = api_key
    elif st.session_state.model_provider == 'gemini':
        api_key = st.text_input(
            "Google Gemini API Key",
            type="password",
            help="获取地址：https://aistudio.google.com/app/apikey",
            value=st.session_state.gemini_api_key,
            placeholder="AIza...",
            key="gemini_api_key_input"
        )
        st.session_state.gemini_api_key = api_key
    else:
        api_key = None

    st.markdown("---")
    st.markdown("""
    <div style='color: #86868b; font-size: 0.85rem;'>
        Pissa-OS v1.0
    </div>
    """, unsafe_allow_html=True)


# 获取当前页面
current_page = st.session_state.current_page


# 知识库引擎页面
if current_page == "知识库引擎":
    st.markdown('<h1 class="main-title">Pissa-OS 企业第二大脑数据清洗</h1>', unsafe_allow_html=True)

    st.markdown("---")

    # 输入区
    col1, col2 = st.columns(2)

    with col1:
        # 快捷选择按钮 - 放在输入框上方
        subdirs = get_subdirectories(".")
        if subdirs:
            # 使用 expander，由 session_state 控制展开/收起
            with st.expander("📂 快捷选择现有目录", expanded=st.session_state.source_expander):
                for subdir in subdirs:
                    if st.button(f"📁 {subdir}", key=f"source_{subdir}", use_container_width=True):
                        st.session_state.source_dir = subdir
                        st.session_state.source_expander = False  # 收起下拉框
                        st.rerun()

        source_dir = st.text_input(
            "源目录",
            value=st.session_state.source_dir,
            key="source_input",
            placeholder="raw_data",
            help="包含待处理知识文件的目录路径",
            label_visibility="visible"
        )
        # 同步输入框的值到 session_state
        if st.session_state.source_input != st.session_state.source_dir:
            st.session_state.source_dir = st.session_state.source_input

    with col2:
        # 快捷选择按钮 - 放在输入框上方
        if subdirs:
            # 使用 expander，由 session_state 控制展开/收起
            with st.expander("📂 快捷选择现有目录", expanded=st.session_state.target_expander):
                for subdir in subdirs:
                    if st.button(f"📁 {subdir}", key=f"target_{subdir}", use_container_width=True):
                        st.session_state.target_dir = subdir
                        st.session_state.target_expander = False  # 收起下拉框
                        st.rerun()

        target_dir = st.text_input(
            "目标目录",
            value=st.session_state.target_dir,
            key="target_input",
            placeholder="clean_db",
            help="清洗后文件存储的目录路径",
            label_visibility="visible"
        )
        # 同步输入框的值到 session_state
        if st.session_state.target_input != st.session_state.target_dir:
            st.session_state.target_dir = st.session_state.target_input

    st.markdown("---")

    # 触发按钮
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        start_button = st.button(
            "🚀 启动清洗程序",
            type="primary",
            use_container_width=True
        )

    # 处理逻辑
    if start_button:
        st.markdown("### 处理进度")

        # 创建进度条容器
        progress_container = st.container()

        with progress_container:
            # 模拟进度条
            progress_bar = st.progress(0)
            status_text = st.empty()

            steps = [
                "正在扫描源目录...",
                "正在筛选有效格式...",
                "正在处理文件...",
                "正在生成统计报告...",
                "清洗完成！"
            ]

            for i, step in enumerate(steps):
                progress_bar.progress((i + 1) / len(steps))
                status_text.markdown(f"**{step}**")
                time.sleep(0.15)

        st.markdown("---")
        st.markdown("### 📊 处理结果")

        # 调用数据处理函数
        try:
            # 使用输入值或默认值
            source = source_dir if source_dir else "raw_data"
            target = target_dir if target_dir else "clean_db"

            result = ingest_knowledge(source, target)

            # 使用 st.metric 大字展示
            metric_col1, metric_col2 = st.columns(2)

            with metric_col1:
                total_files = result['success_count'] + result['skipped_count']
                st.metric(
                    label="扫描文件总数",
                    value=total_files,
                    help="扫描到的所有文件数量（包括有效和无效格式）"
                )

            with metric_col2:
                st.metric(
                    label="成功入库数量",
                    value=result['success_count'],
                    delta=f"跳过 {result['skipped_count']} 个无效文件" if result['skipped_count'] > 0 else None,
                    help="成功处理并移动到目标目录的文件数量"
                )

            # 详细统计
            st.markdown("---")
            st.markdown("### 📋 详细统计")

            with st.expander("查看完整统计数据", expanded=True):
                st.json(result)

            # 成功提示
            if result['success_count'] > 0:
                st.success(f"✅ 成功处理 {result['success_count']} 个文件！")
                st.balloons()

        except FileNotFoundError as e:
            st.error(f"❌ 错误：{str(e)}")
            st.info("💡 请检查源目录路径是否正确")

        except Exception as e:
            st.error(f"❌ 发生未知错误：{str(e)}")


# 爆款流水线页面
elif current_page == "爆款流水线":
    st.markdown('<h1 class="main-title">🔥 爆款内容工厂</h1>', unsafe_allow_html=True)

    st.markdown("---")

    # 输入区
    col1, col2 = st.columns(2)

    with col1:
        topic = st.text_input(
            "🎯 你的选题",
            placeholder="例如：如何提高团队协作效率",
            help="你想创作的主题方向"
        )

    with col2:
        style = st.selectbox(
            "🎭 选择功能模版",
            options=['SOP 标准化专家', '小红书爆款', '金牌销售'],
            help="选择 AI 的专业角色和输出风格"
        )

    context = st.text_area(
        "📂 参考素材",
        placeholder="丢入会议记录、杂乱笔记、SOP草稿、行业报告等...",
        height=150,
        help="提供原始素材，AI 将基于此内容进行创作"
    )

    st.markdown("---")

    # 操作区
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn = st.button(
            "🔥 立即生成",
            type="primary",
            use_container_width=True
        )

    # 生成结果展示区
    if generate_btn:
        if not topic or not context:
            st.warning("⚠️ 请先填写选题和参考素材")
        else:
            st.markdown("### ✨ 生成结果")

            # 创建结果容器
            result_container = st.container()

            with result_container:
                # 显示使用的引擎
                engine_name = {
                    'ollama': '🖥️ 本地 Qwen',
                    'zhipuai': '☁️ 云端 GLM-4',
                    'gemini': '☁️ 云端 Gemini Pro'
                }.get(st.session_state.model_provider, '未知引擎')
                st.caption(f"使用引擎：{engine_name} | 模版：{style}")

                # 流式输出
                result_placeholder = st.empty()

                # 收集完整结果
                full_result = ""

                try:
                    # 获取对应的 API Key
                    copy_api_key = None
                    if st.session_state.model_provider == 'zhipuai':
                        copy_api_key = st.session_state.zhipu_api_key
                    elif st.session_state.model_provider == 'gemini':
                        copy_api_key = st.session_state.gemini_api_key

                    # 调用生成函数
                    for chunk in generate_copy(
                        topic=topic,
                        context=context,
                        style_key=style,
                        model_provider=st.session_state.model_provider,
                        api_key=copy_api_key
                    ):
                        # 确保是字符串类型
                        if isinstance(chunk, bytes):
                            chunk = chunk.decode('utf-8', errors='ignore')
                        full_result += chunk
                        # 实时显示
                        result_placeholder.markdown(full_result)

                except Exception as e:
                    st.error("[Error] Generation failed: " + type(e).__name__)
                    full_result = None

            st.markdown("---")

            # 资产沉淀区
            if full_result and not full_result.startswith('['):
                st.markdown("### 资产沉淀")

                col1, col2, col3 = st.columns([2, 2, 2])
                with col2:
                    save_btn = st.button(
                        "存入知识库",
                        key="save_to_kb",
                        use_container_width=True
                    )

                if save_btn:
                    # 构建元数据
                    metadata = {
                        'topic': topic,
                        'style': style,
                        'engine': st.session_state.model_provider
                    }

                    # 保存到知识库
                    if save_to_knowledge_base(full_result, metadata):
                        st.success("✅ 已将此内容沉淀至企业知识库！")
                        st.balloons()


# 自由对话页面
elif current_page == "💬 自由对话":
    st.markdown('<h1 class="main-title">💬 自由对话</h1>', unsafe_allow_html=True)

    # 顶部清空按钮
    col1, col2, col3 = st.columns([6, 2, 2])
    with col3:
        if st.button("🗑️ 清空对话", key="clear_chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown("---")

    # 显示对话历史
    chat_container = st.container()

    with chat_container:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # 聊天输入框
    if prompt := st.chat_input("说点什么..."):
        # 显示用户消息
        with st.chat_message("user"):
            st.markdown(prompt)

        # 添加到历史
        st.session_state.chat_history.append({"role": "user", "content": prompt})

        # 获取对应的 API Key
        api_key = None
        if st.session_state.model_provider == 'zhipuai':
            api_key = st.session_state.zhipu_api_key
        elif st.session_state.model_provider == 'gemini':
            api_key = st.session_state.gemini_api_key

        # 显示 AI 回复
        with st.chat_message("assistant"):
            response_placeholder = st.empty()

            # 流式生成回复
            full_response = ""
            try:
                for chunk in stream_chat(
                    messages=st.session_state.chat_history,
                    model_provider=st.session_state.model_provider,
                    api_key=api_key
                ):
                    # 确保是字符串类型
                    if isinstance(chunk, bytes):
                        chunk = chunk.decode('utf-8', errors='ignore')
                    full_response += chunk
                    response_placeholder.markdown(full_response)

            except Exception as e:
                full_response = "[Error] Generation failed: " + type(e).__name__
                response_placeholder.markdown(full_response)

        # 将 AI 回复添加到历史
        st.session_state.chat_history.append({"role": "assistant", "content": full_response})


# 情报刺客页面 - 开发中
elif current_page == "情报刺客":
    st.markdown("""
    <div class="coming-soon">
        <h2>🥷 情报刺客</h2>
        <p>功能开发中...</p>
        <p style="font-size: 0.9rem; margin-top: 1rem;">
            即将上线，敬请期待
        </p>
    </div>
    """, unsafe_allow_html=True)
