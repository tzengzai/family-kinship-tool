import streamlit as st
from functools import reduce 

# --- 核心邏輯 (包含平權稱謂) ---
class InclusiveKinshipCalculator:
    def __init__(self):
        # 定義關係數據庫
        self.r_map = {
            "我": {
                "爸爸": "爸爸", "媽媽": "媽媽", 
                "哥哥": "哥哥", "弟弟": "弟弟",
                "姊姊": "姊姊", "妹妹": "妹妹",
                "老公": "老公", "老婆": "老婆"
            },
            # 父系
            "爸爸": {
                "爸爸": "爺爺", "媽媽": "奶奶", 
                "哥哥": "伯父", "弟弟": "叔叔",
                "姊姊": "姑媽", "妹妹": "姑姑",
                "老公": "繼父"
            },
            # 母系
            "媽媽": {
                "爸爸": "外公", "媽媽": "外婆",
                "兄弟": "舅舅", "姊妹": "阿姨",
                "老婆": "繼母"
            },
            # 平輩 - 兄/弟
            "哥哥": { "老婆": "嫂嫂", "老公": "哥夫", "兒子": "姪子", "女兒": "姪女" },
            "弟弟": { "老婆": "弟媳", "老公": "弟夫", "兒子": "姪子", "女兒": "姪女" },
            # 平輩 - 姊/妹
            "姊姊": { "老公": "姊夫", "老婆": "姊嫂", "兒子": "外甥", "女兒": "外甥女" },
            "妹妹": { "老公": "妹夫", "老婆": "妹媳", "兒子": "外甥", "女兒": "外甥女" },
            # 姻親
            "老公": { "爸爸": "公公", "媽媽": "婆婆", "哥哥": "大伯", "弟弟": "小叔", "姊姊": "大姑", "妹妹": "小姑" },
            "老婆": { "爸爸": "岳父", "媽媽": "岳母", "哥哥": "大舅子", "弟弟": "小舅子", "姊姊": "大姨子", "妹妹": "小姨子" }
        }

    def get_next_options(self, current_role):
        """取得當前角色可以接續的關係選項"""
        if current_role in self.r_map:
            return list(self.r_map[current_role].keys())
        return []

    def solve(self, relations_chain):
        """計算最終稱謂"""
        try:
            return reduce(
                lambda curr, next_rel: self.r_map[curr][next_rel],
                relations_chain, 
                "我"
            )
        except KeyError:
            return "關係太遠或未定義"

# --- 網頁介面 (UI) ---
def main():
    st.set_page_config(page_title="親戚稱謂計算機", page_icon="👪")
    
    st.title("👪 親戚稱謂計算機 (平權版)")
    st.markdown("不用背公式，點選關係即可算出稱呼。")

    # 初始化 Session State (記憶使用者的輸入路徑)
    if 'chain' not in st.session_state:
        st.session_state.chain = []
    
    # 實例化計算器
    tool = InclusiveKinshipCalculator()

    # 1. 顯示當前路徑
    st.subheader("目前的查詢路徑：")
    current_path_str = "我"
    if st.session_state.chain:
        current_path_str += " 的 " + " 的 ".join(st.session_state.chain)
    st.info(f"👉 {current_path_str}")

    # 2. 計算當前角色
    current_role = tool.solve(st.session_state.chain)
    
    # 3. 顯示結果
    if "未定義" in current_role:
        st.error(f"❌ 無法計算：{current_role}")
    else:
        st.success(f"🎉 最終稱呼：**{current_role}**")

    st.divider()

    # 4. 動態生成下一步選項
    # 根據「當前算出來的角色」去抓取「下一層可用的關係」
    next_options = tool.get_next_options(current_role)

    col1, col2 = st.columns([2, 1])

    with col1:
        if next_options:
            selected_relation = st.selectbox("選擇下一層關係：", next_options)
            if st.button("➕ 加入路徑"):
                st.session_state.chain.append(selected_relation)
                st.rerun()
        else:
            st.warning("已達資料庫末端，無法再往下查詢。")

    with col2:
        st.write("操作：")
        if st.button("🔄 全部重設"):
            st.session_state.chain = []
            st.rerun()
        if st.session_state.chain and st.button("⬅️ 回上一步"):
            st.session_state.chain.pop()
            st.rerun()

if __name__ == "__main__":
    main()