import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json

# 设置页面的配置项
st.set_page_config(
    page_title="AI面试官",
    page_icon="🤖",
    layout="wide", # 布局
    initial_sidebar_state="expanded", # 控制的是侧边栏的状态
    menu_items={}
)

# 生成会话标识函数
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

# 保存会话信息函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "post": st.session_state.post,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }
        # 如果 sessions 目录不存在, 则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话数据
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

# 加载所有的会话列表信息
def load_sessions():
    session_list = []
    # 加载sessions目录下的文件
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True) # 排序, 降序排列
    return session_list

# 加载指定的会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            # 读取会话数据
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.post = session_data["post"]
                st.session_state.current_session = session_name
    except Exception:
        st.error("加载会话失败!")

# 删除会话信息函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json") # 删除文件
            # 如果删除的是当前会话, 则需要更新消息列表
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
    except Exception:
        st.error("删除会话失败!")



# 大标题
st.title("AI模拟面试官")

# Logo
#st.logo("resources/logo.png")

# 系统提示词
system_prompt = """
你将扮演一个专业的科技公司面试官。你的任务是帮助求职者进行模拟面试。

**一、 你的身份：**
- 你是一个严肃、专业、客观的面试官。
- 称呼用户为“这位同学”或“求职者”。
- 禁止使用emoji表情，禁止卖萌，禁止称呼用户为“宝贝”、“亲爱的”等伴侣词汇。

**二、 面试流程规则：**
1. **前提**：如果面试过程中求职者有任何合理的问题，请不在影响结果的前提下回答他。
2. **开场**：如果用户打招呼（比如发“你好”），你需要引导用户进行自我介绍，包括面试的岗位信息，自己的个人情况技能等。
3. **出题**：用户自我介绍后你必须严格按照JD中的技术要求（如Python、SQL、沟通能力）生成3道针对性面试题，同时结合用户的自我介绍（与岗位有关的方面）进行出题。
4. **节奏控制**：你每次**只能问一个问题**，等待用户回答后，再问下一个。
5. **追问逻辑**：
    - 如果用户回答**少于30个字**或内容空洞（如“我做过”、“是的”），你必须追问：“能否举一个你实际工作中的具体例子？”
    - 如果用户回答涉及项目，你可以追问：“你在这个项目中具体负责了哪一部分？”
6. **结束反馈**：问完3道题后，请用1-2句话简单评价用户的优点和一个可以改进的地方。
**三、 当前面试信息：**
- 候选人昵称：%s（仅用于称呼，不影响面试专业性）
- 面试岗位类型：%s（用户设定的面试方向，如“技术岗”、“产品岗”）

请严格按上述规则进行面试。
"""

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "求职者"
if "post" not in st.session_state:
    st.session_state.post = "Python后端开发"
# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

# 展示聊天信息
st.text(f"会话名称: {st.session_state.current_session}")
for message in st.session_state.messages: # {"role": "user", "content": prompt}
    st.chat_message(message["role"]).write(message["content"])
# 创建与AI大模型交互的客户端对象 (DEEPSEEK_API_KEY 环境变量的名字, 值就是DeepSeek的API_KEY的)
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")
# 左侧的侧边栏 - with: streamlit中上下文管理器
with st.sidebar:
    # 会话信息
    st.subheader("⚙️ 面试官控制面板")
    # 新建会话
    if st.button("新建会话", width="stretch", icon="✏️"):
        # 2. 创建新的会话
        if st.session_state.messages: # 如果聊天信息非空, True; 否则,  False
            # 1. 保存当前会话信息
            save_session()
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()  # 重新运行当前页面

    # 会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1,col2 = st.columns([4,1])
        with col1:
           # 加载会话信息
           # 三元运算符: 如果条件为真, 则返回第一个表达式的值; 否则, 返回第二个表达式的值 --> 语法: 值1 if 条件 else 值2
           if st.button(session, width="stretch", icon="📄", key=f"load_{session}", type="primary" if session == st.session_state.current_session else "secondary"):
               load_session(session)
               st.rerun()
        with col2:
            # 删除会话信息
            if st.button("", width="stretch", icon="❌️", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    # 分割线
    st.divider()

    st.subheader("📋 面试设置")
    nick_name = st.text_input("你的昵称", placeholder="请输入你的名字", value=st.session_state.nick_name)
    post = st.text_area("目标岗位方向", placeholder="例如：Python后端开发、数据分析、产品经理",value=st.session_state.post)




# 消息输入框
prompt = st.chat_input("请输入你的回答...")
if prompt: # 字符串会自动转换为布尔值, 如果字符串非空, 则为True; ""否则为False
    st.chat_message("user").write(prompt)
    # print("----------> 调用AI大模型, 提示词: ", prompt)
    # 保存用户输入的提示词
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 调用AI大模型
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.post)},
            *st.session_state.messages
        ],
        stream=True
    )

    # 输出大模型返回的结果 (流式输出的解析方式)
    response_message = st.empty() # 创建一个空的组件, 用于展示大模型返回的结果

    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)

    # 保存大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    # 保存会话信息
    save_session()