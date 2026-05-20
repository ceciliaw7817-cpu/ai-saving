import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
from datetime import date

# ══════════════════════════════
# 数据读取和保存（存在本地文件）
# ══════════════════════════════
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "records": [],
        "wallets": {
            "🇨🇳 微信支付":     {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 支付宝-余额":   {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 支付宝-小荷包": {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 支付宝-余额宝": {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 支付宝-基金":   {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 工商银行卡":    {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 建设银行卡":    {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇨🇳 现金(CNY)":    {"余额": 0.0, "货币": "¥", "区域": "中国"},
            "🇦🇺 BOC卡":        {"余额": 0.0, "货币": "$", "区域": "澳洲"},
            "🇦🇺 Visa信用卡":    {"余额": 0.0, "货币": "$", "区域": "澳洲"},
            "🇦🇺 现金(AUD)":    {"余额": 0.0, "货币": "$", "区域": "澳洲"},
        }
    }

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "records": st.session_state.records,
            "wallets": st.session_state.wallets
        }, f, ensure_ascii=False, indent=2)
    st.toast("💾 已自动保存", icon="✅")

# ── 启动时读取数据 ──
if "records" not in st.session_state:
    data = load_data()
    st.session_state.records = data["records"]
    st.session_state.wallets = data["wallets"]

# ══════════════════════════════
# 主界面
# ══════════════════════════════
st.title("💰 AI 智能存钱系统")

page = st.tabs(["👛 钱包管理", "📝 记录消费", "📊 统计分析"])

# ══════════════════════════════
# TAB 1：钱包管理（可自定义）
# ══════════════════════════════
with page[0]:
    st.subheader("👛 我的钱包")

    tab_cn, tab_au, tab_edit = st.tabs(["🇨🇳 中国账户", "🇦🇺 澳洲账户", "⚙️ 管理钱包"])

    def wallet_panel(region):
        symbol = "¥" if region == "中国" else "$"
        ws = {k: v for k, v in st.session_state.wallets.items() if v["区域"] == region}
        total = sum(v["余额"] for v in ws.values())
        st.info(f"总计：{symbol}{total:.2f}")
        for name, w in ws.items():
            col1, col2 = st.columns([3, 2])
            with col1:
                new_val = st.number_input(
                    name, min_value=0.0, step=10.0,
                    value=float(w["余额"]), key=f"w_{name}"
                )
                if new_val != w["余额"]:
                    st.session_state.wallets[name]["余额"] = new_val
                    save_data()
            with col2:
                st.metric("余额", f"{w['货币']}{w['余额']:.2f}")

    with tab_cn:
        wallet_panel("中国")
    with tab_au:
        wallet_panel("澳洲")

    # ── 管理钱包 ──
    with tab_edit:
        st.markdown("#### ➕ 添加新钱包")
        col1, col2, col3 = st.columns(3)
        with col1:
            new_name = st.text_input("钱包名称", placeholder="比如：招商银行卡")
        with col2:
            new_region = st.selectbox("区域", ["中国", "澳洲"])
        with col3:
            new_currency = "¥" if new_region == "中国" else "$"
            st.markdown(f"<br>货币：**{new_currency}**", unsafe_allow_html=True)

        if st.button("➕ 添加钱包"):
            if new_name and new_name not in st.session_state.wallets:
                st.session_state.wallets[new_name] = {
                    "余额": 0.0, "货币": new_currency, "区域": new_region
                }
                save_data()
                st.success(f"✅ 已添加：{new_name}")
                st.rerun()
            elif new_name in st.session_state.wallets:
                st.warning("这个名字已经存在了！")

        st.divider()
        st.markdown("#### ✏️ 重命名钱包")
        wallet_to_rename = st.selectbox("选择要重命名的钱包", list(st.session_state.wallets.keys()), key="rename_select")
        new_wallet_name = st.text_input("新名称", key="new_wallet_name")
        if st.button("✏️ 确认重命名"):
            if new_wallet_name and new_wallet_name not in st.session_state.wallets:
                old_data = st.session_state.wallets.pop(wallet_to_rename)
                st.session_state.wallets[new_wallet_name] = old_data
                for r in st.session_state.records:
                    if r["账户"] == wallet_to_rename:
                        r["账户"] = new_wallet_name
                save_data()
                st.success(f"✅ 已重命名为：{new_wallet_name}")
                st.rerun()

        st.divider()
        st.markdown("#### 🗑️ 删除钱包")
        wallet_to_delete = st.selectbox("选择要删除的钱包", list(st.session_state.wallets.keys()), key="delete_select")
        if st.button("🗑️ 删除", type="secondary"):
            del st.session_state.wallets[wallet_to_delete]
            save_data()
            st.success(f"已删除：{wallet_to_delete}")
            st.rerun()

# ══════════════════════════════
# TAB 2：记录消费
# ══════════════════════════════
with page[1]:
    st.subheader("📝 记录消费")
    st.caption("添加后自动扣费并保存，刷新不会丢失")

    wallet_choice = st.selectbox("💳 从哪个账户付款", list(st.session_state.wallets.keys()))
    symbol = st.session_state.wallets[wallet_choice]["货币"]
    current_bal = st.session_state.wallets[wallet_choice]["余额"]
    st.info(f"{wallet_choice} 当前余额：{symbol}{current_bal:.2f}")

    col1, col2 = st.columns(2)
    with col1:
        amount = st.number_input(f"金额（{symbol}）", min_value=0.0, step=0.5)
    with col2:
        expense_date = st.date_input("日期", value=date.today())

    description = st.text_input("消费描述")
    category = st.selectbox("分类", [
        "🍜 饮食", "🚗 交通", "🛍️ 购物", "🎮 娱乐",
        "🏠 居家", "💊 医疗", "📚 教育", "✈️ 旅行", "其他"
    ])
    location = st.text_input("📍 地址（可选）")
    note = st.text_input("📎 备注（可选）")

    if st.button("➕ 添加并自动扣费", type="primary"):
        if not description:
            st.warning("请填写消费描述！")
        elif amount <= 0:
            st.warning("请填写金额！")
        elif amount > current_bal:
            st.error(f"⚠️ 余额不足！只剩 {symbol}{current_bal:.2f}")
        else:
            st.session_state.wallets[wallet_choice]["余额"] -= amount
            st.session_state.records.append({
                "日期": str(expense_date),
                "月份": str(expense_date)[:7],
                "描述": description,
                "分类": category,
                "账户": wallet_choice,
                "金额": amount,
                "货币": symbol,
                "地址": location,
                "备注": note
            })
            save_data()
            new_bal = st.session_state.wallets[wallet_choice]["余额"]
            st.success(f"✅ 已扣费 {symbol}{amount}，{wallet_choice} 剩余：{symbol}{new_bal:.2f}")

# ══════════════════════════════
# TAB 3：统计分析
# ══════════════════════════════
with page[2]:
    st.subheader("📊 消费统计")
    if not st.session_state.records:
        st.info("还没有消费记录，去第二页添加吧！")
    else:
        df = pd.DataFrame(st.session_state.records)

        st.markdown("#### 📅 每日消费")
        daily = df.groupby("日期")["金额"].sum().reset_index()
        daily.columns = ["日期", "消费金额"]
        st.dataframe(daily, use_container_width=True)

        st.markdown("#### 🗓️ 每月消费")
        monthly = df.groupby("月份")["金额"].sum().reset_index()
        monthly.columns = ["月份", "消费金额"]
        st.dataframe(monthly, use_container_width=True)

        st.markdown("#### 🥧 消费分类占比")
        cat_data = df.groupby("分类")["金额"].sum().reset_index()
        fig1 = px.pie(cat_data, values="金额", names="分类", hole=0.3)
        st.plotly_chart(fig1, use_container_width=True)

        st.markdown("#### 📈 每日消费趋势")
        fig2 = px.bar(daily, x="日期", y="消费金额", color_discrete_sequence=["#636EFA"])
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown("#### 📋 全部记录")
        st.dataframe(df, use_container_width=True)