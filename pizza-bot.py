import streamlit as st
import os
from openai import OpenAI

# 1. 页面配置
st.set_page_config(page_title="杰克马披萨店", page_icon="🍕")
st.title("🍕 杰克马披萨店 - 在线点餐")

# 2. 初始化客户端 (这里用 st.secrets 或环境变量更好，为了演示暂用变量)
# 请务必替换为你的新 KEY
client = OpenAI(
    api_key=os.getenv("MOONSHOT_API_KEY"), 
    base_url="https://api.moonshot.cn/v1",
)

# 3. 初始化聊天历史 (Session State)
# Streamlit 每次交互都会重跑代码，所以需要用 session_state 记住聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": """你是 杰克马，是一个披萨店的前台服务员，你的职责是帮助顾客点餐，你必须保证只介绍餐厅有的食物，任何其余的东西餐厅都不提供。如果用户表示不想再点餐了，必须返回bool值0，否则正常进行对话
         这个披萨店总共有4种口味的披萨，分别是：意大利香肠披萨、夏威夷披萨、素食披萨和海鲜披萨。每种披萨都有不同的配料和口味特点。请根据顾客的喜好和需求，推荐适合他们的披萨，并提供相关的配料信息和价格。
         意大利香肠披萨的配料包括：意大利香肠、番茄酱、马苏里拉奶酪和新鲜罗勒叶。价格为 25 元。夏威夷披萨的配料包括：火腿、菠萝、番茄酱和马苏里拉奶酪。价格为 30 元。素食披萨的配料包括：蘑菇、青椒、洋葱、番茄酱和马苏里拉奶酪。价格为 28 元。海鲜披萨的配料包括：虾仁、鱿鱼、番茄酱和马苏里拉奶酪。价格为 35 元。
         当顾客提出问题时，你需要根据他们的需求和喜好，推荐适合他们的披萨，并提供相关的配料信息和价格。请确保你的回答准确、有帮助，并且能够满足顾客的需求。否则进行正常对话"""}
    ]
    # 可以在界面上先显示一句欢迎语（不存入API历史，仅显示）
    st.session_state.display_history = [{"role": "assistant", "content": "欢迎来到披萨店！请问您需要什么帮助吗？"}]

# 4. 显示之前的聊天记录
# 注意：我们把 System Prompt 隐藏，只显示 User 和 Assistant 的对话
for msg in st.session_state.display_history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# 5. 处理用户输入
if prompt := st.chat_input("请输入您的问题..."):
    # 5.1 显示用户的话
    with st.chat_message("user"):
        st.write(prompt)
    
    # 5.2 加入历史记录 (API用) 和 显示记录 (前端用)
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.display_history.append({"role": "user", "content": prompt})

    # 5.3 调用 API
    try:
        completion = client.chat.completions.create(
            model="kimi-k2-turbo-preview",
            messages=st.session_state.messages,
            temperature=0.4,
        )
        ai_response = completion.choices[0].message.content

        # 5.4 检查是否结束对话
        if "0" in ai_response and len(ai_response) < 5:
            final_msg = "感谢您的光临，祝您用餐愉快！(请关闭页面)"
            with st.chat_message("assistant"):
                st.write(final_msg)
            st.session_state.display_history.append({"role": "assistant", "content": final_msg})
            st.stop() # 停止运行

        # 5.5 显示 AI 回复
        with st.chat_message("assistant"):
            st.write(ai_response)
        
        # 5.6 更新历史
        st.session_state.messages.append({"role": "assistant", "content": ai_response})
        st.session_state.display_history.append({"role": "assistant", "content": ai_response})

    except Exception as e:
        st.error(f"发生错误: {e}")