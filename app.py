import streamlit as st
import random
import os
import base64
import re

# =================================================================
# 2026安全生产月：核心自定义配置区（你可自由修改奖品和隐患坐标）
# =================================================================

# 1. 抽奖奖品与概率（概率总和必须为 1.0）
PRIZES = ["一等奖：家用燃气灶", "二等奖：安全定制抱枕", "三等奖：超细纤维洗碗布", "谢谢参与，安全第一"]
PROBABILITIES = [0.01, 0.10, 0.50, 0.39]

# 2. 隐患位置配置（支持圆形和矩形，每张图片可配置多个隐患区域）
#    格式：图片名 → 隐患列表 [dict, dict, ...]
#    rect 矩形：{"type": "rect", "x1": 左上x%, "y1": 左上y%, "x2": 右下x%, "y2": 右下y%, "name": "描述"}
#    circle 圆形：{"x": 圆心x%, "y": 圆心y%, "r": 半径%, "name": "描述"}
IMG_CONFIG = {
    "开放式厨房.jpg": [
        {"type": "rect", "x1": 25.5, "y1": 21.1, "x2": 69.4, "y2": 79.6, "name": "开放式厨房无隔断（门框区域）"},
    ],
    "胶管.jpg": [
        {"x": 56.7, "y": 70.3, "r": 9, "name": "胶管老化"},
        {"x": 35.6, "y": 70.3, "r": 9, "name": "胶管老化2"},
    ],
    "热水器材质.png": [
        {"x": 41.2, "y": 24.4, "r": 9, "name": "热水器排烟管材质错"},
        {"x": 30.7, "y": 17.8, "r": 9, "name": "热水器排烟管材质错2"},
    ],
}

# =================================================================
# 全局页面样式（移动端适配）
# =================================================================
st.set_page_config(page_title="2026安全生产月", page_icon="🔥", layout="centered")

st.markdown("""
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    .stApp { padding: 0 8px; }
    .main-title { font-size: 1.8rem; font-weight: bold; text-align: center; color: #D32F2F; margin-bottom: 0.2rem; }
    .sub-title { font-size: 1.2rem; text-align: center; color: #FF5722; margin-bottom: 1rem; }
    .stTextInput>div>div>input { font-size: 1.2rem; text-align: center; padding: 10px; }
    .stButton>button { font-size: 1.2rem; padding: 12px 24px; width: 100%; border-radius: 12px; }
    footer { visibility: hidden; }
    .st-emotion-cache-1dp5vir { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# =================================================================
# 内存存储（替代 CSV，适配云端只读文件系统）
# =================================================================
if "used_phones" not in st.session_state:
    st.session_state.used_phones = set()

def is_phone_used(phone):
    return phone in st.session_state.used_phones

def mark_phone_used(phone):
    st.session_state.used_phones.add(phone)

# =================================================================
# 辅助函数
# =================================================================
IMG_EXTENSIONS = [".png", ".jpg", ".jpeg", ".webp"]

def find_image_file(name):
    if os.path.exists(name):
        return name
    base, ext = os.path.splitext(name)
    for e in IMG_EXTENSIONS:
        candidate = base + e
        if os.path.exists(candidate):
            return candidate
    return None

def img_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# =================================================================
# declare_component 游戏组件
# =================================================================
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_GAME_COMPONENT_DIR = os.path.join(_SCRIPT_DIR, "components", "game_component")

game_component = st.components.v1.declare_component(
    "game_component",
    path=_GAME_COMPONENT_DIR,
)

# =================================================================
# 初始化 session_state
# =================================================================
def init_session():
    for key, val in [
        ("game_state", "input_phone"),
        ("phone", ""),
        ("images", []),
        ("current_idx", 0),
        ("results", []),       # 改为 results（每张图片的结果）
        ("lottery_prize", None),
    ]:
        if key not in st.session_state:
            st.session_state[key] = val

init_session()

# =================================================================
# 页面主体
# =================================================================
st.markdown('<div class="main-title">2026年全国安全生产月</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">快来找找存在的燃气安全隐患吧</div>', unsafe_allow_html=True)

# ----------------- 阶段 1：登录 -----------------
if st.session_state.game_state == "input_phone":
    def do_start():
        phone = st.session_state.phone_input
        agree = st.session_state.agree_check

        if not re.match(r"^1[3-9]\d{9}$", phone):
            st.session_state.login_msg = "❌ 请输入正确的中国大陆手机号（如 13812576689）"
            return
        elif is_phone_used(phone):
            st.session_state.login_msg = "⚠️ 该手机号已参加过本次活动，每个手机号限玩一次！"
            return
        elif not agree:
            st.session_state.login_msg = "⚠️ 请勾选「我承诺手机号真实有效」才能开始游戏"
            return

        mark_phone_used(phone)
        st.session_state.phone = phone

        all_keys = list(IMG_CONFIG.keys())
        existing = []
        for key in all_keys:
            real_path = find_image_file(key)
            if real_path:
                existing.append(real_path)
        if len(existing) < 3:
            st.session_state.login_msg = f"图片资源不足，至少需要3张，当前找到 {len(existing)} 张"
            return

        pick_count = min(5, len(existing))
        st.session_state.images = random.sample(existing, pick_count)
        st.session_state.current_idx = 0
        st.session_state.results = []
        st.session_state.login_msg = None
        st.session_state.game_state = "playing"

    st.session_state.setdefault("login_msg", None)

    phone = st.text_input("请输入11位手机号", max_chars=11, placeholder="13812345678", key="phone_input")
    agree = st.checkbox("📱 我承诺以上手机号真实有效，如因虚假无法领奖，后果自负", key="agree_check")

    # 显示验证错误（on_click 回调里不能直接 st.error，所以存到 session_state 再展示）
    if st.session_state.login_msg:
        st.error(st.session_state.login_msg)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.button("开始挑战 🚀", use_container_width=True, on_click=do_start)

# ----------------- 阶段 2：游戏进行中（每张图片独立发送）-----------------
elif st.session_state.game_state == "playing":
    current_idx = st.session_state.current_idx
    images = st.session_state.images

    # 如果所有图片已完成，跳转结果页
    if current_idx >= len(images):
        st.session_state.game_state = "result"
        st.rerun()

    # 获取当前图片的配置
    img_path = images[current_idx]
    base_name = os.path.basename(img_path)
    configs = None
    for key, val in IMG_CONFIG.items():
        if os.path.splitext(key)[0] == os.path.splitext(base_name)[0]:
            configs = val if isinstance(val, list) else [val]
            break
    if configs is None:
        configs = [{"x": 50, "y": 50, "r": 5, "name": "未知隐患"}]

    # 重新开始（使用 on_click 回调）
    def restart_game():
        st.session_state.game_state = "input_phone"
        st.session_state.current_idx = 0
        st.session_state.results = []

    st.button("🔄 重新开始游戏", use_container_width=True, key="refresh_game", on_click=restart_game)

    # 只发送当前一张图片给组件
    # 关键：key 使用当前索引，避免旧组件的返回值残留
    component_value = game_component(
        image_data={
            "configs": configs,
            "base64": img_to_base64(img_path),
        },
        current_idx=current_idx,
        total_count=len(images),
        key=f"game_comp_{current_idx}",
    )

    # 处理组件返回结果
    if component_value is not None:
        action = component_value.get("action", "")
        if action == "correct":
            st.session_state.results.append({
                "correct": True,
                "name": component_value.get("name", ""),
            })
            st.session_state.current_idx += 1
            st.rerun()
        elif action == "wrong":
            st.session_state.results.append({
                "correct": False,
                "name": "",
            })
            st.session_state.current_idx += 1
            st.rerun()

# ----------------- 阶段 3：结果与抽奖 -----------------
elif st.session_state.game_state == "result":
    results = st.session_state.results
    success_count = sum(1 for r in results if r["correct"])
    total_count = len(results)
    st.markdown(f"### 游戏结束！你成功排查了 {success_count} / {total_count} 处隐患")

    if success_count >= max(2, total_count // 2 + 1):
        st.success("🎉 恭喜晋级，获得抽奖机会！")
        if st.button("🎁 猛戳这里抽奖 🎁", use_container_width=True):
            prize = random.choices(PRIZES, weights=PROBABILITIES, k=1)[0]
            st.session_state.lottery_prize = prize
            st.session_state.game_state = "reward"
            st.rerun()
    else:
        st.error("很遗憾，未能晋级抽奖环节。")
        if st.button("返回首页", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

# ----------------- 阶段 4：中奖展示 -----------------
elif st.session_state.game_state == "reward":
    prize = st.session_state.lottery_prize
    st.markdown("## 🏆 最终抽奖结果")
    st.markdown(f"### 🎁 斩获：{prize}")
    st.warning("📢 领奖说明：请凭此页面和手机号前往柜台领奖！")
    if st.button("退出游戏，返回首页", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
