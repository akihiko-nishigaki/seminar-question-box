import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import streamlit.components.v1 as components

# --- データベース設定 ---
DB_FILE = "seminar_qa.db"

def init_db():
    """データベースとテーブルの初期化"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            likes INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_question(text):
    """質問をデータベースに追加"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # 日本時間で登録するための簡易的な処理
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO questions (text, created_at) VALUES (?, ?)", (text, now))
    conn.commit()
    conn.close()

def add_like(q_id):
    """指定した質問のいいね数を1増やす"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE questions SET likes = likes + 1 WHERE id = ?", (q_id,))
    conn.commit()
    conn.close()

def get_questions():
    """質問一覧を新しい順に取得"""
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM questions ORDER BY created_at DESC", conn)
    conn.close()
    return df

def auto_refresh(interval_seconds):
    """指定秒数ごとに画面を自動リロードする（スクリーンモード用）"""
    components.html(
        f"""
        <script>
            setTimeout(function() {{
                window.parent.location.reload();
            }}, {interval_seconds * 1000});
        </script>
        """,
        height=0
    )

# --- Streamlit UI 設定 ---
st.set_page_config(page_title="AIセミナー Q&A", page_icon="🧠", layout="wide")

# アプリ起動時にDBを初期化
init_db()

# サイドバーでモード切り替え
st.sidebar.title("設定")
mode = st.sidebar.radio("画面モードを選択", ["🙋‍♂️ 参加者（質問する）", "🖥️ スクリーン（プロジェクター用）"])

if mode == "🙋‍♂️ 参加者（質問する）":
    # ---------------------------------
    # 参加者モード（スマホからの入力画面）
    # ---------------------------------
    st.title("🧠 AIセミナー Q&A")
    st.info("AIに関する疑問や活用法など、気になることを匿名で聞いてみましょう！")

    # 質問入力フォーム
    with st.form("question_form", clear_on_submit=True):
        question_text = st.text_area("質問を入力してください", placeholder="例：生成AIを業務で活用する際の注意点は何ですか？")
        submitted = st.form_submit_button("送信する 🚀", use_container_width=True)
        
        if submitted:
            if question_text.strip():
                add_question(question_text.strip())
                st.success("質問を送信しました！")
            else:
                st.warning("質問テキストを入力してください。")

    st.divider()

    # 質問一覧表示
    st.subheader("みんなの質問")
    df = get_questions()
    
    if df.empty:
        st.write("まだ質問はありません。最初の質問をしてみましょう！")
    else:
        for index, row in df.iterrows():
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"**{row['text']}**")
                st.caption(f"🕒 {row['created_at']}")
            with col2:
                # いいねボタン
                if st.button(f"👍 {row['likes']}", key=f"like_{row['id']}", use_container_width=True):
                    add_like(row['id'])
                    st.rerun() # 画面を更新して最新のいいね数を反映
            st.markdown("---")

elif mode == "🖥️ スクリーン（プロジェクター用）":
    # ---------------------------------
    # スクリーンモード（プロジェクター投影用）
    # ---------------------------------
    # 5秒ごとに自動で最新データを取得して画面を更新
    auto_refresh(5)

    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🧠 AIセミナー Q&A")
        st.markdown("お手元のスマホから質問を投稿してください！")
    with col2:
        # 手動更新用のボタン（念のため）
        if st.button("🔄 手動更新", use_container_width=True):
            st.rerun()

    df = get_questions()
    
    if df.empty:
        st.info("質問をお待ちしています...")
    else:
        # カード風に3列で表示
        cols = st.columns(3)
        for index, row in df.iterrows():
            # インデックスに応じて配置するカラムを決定
            col = cols[index % 3]
            with col:
                # 枠線付きのコンテナで質問を表示
                with st.container(border=True):
                    st.markdown(f"<h4 style='line-height: 1.4;'>{row['text']}</h4>", unsafe_allow_html=True)
                    st.markdown(f"**👍 {row['likes']}**")
                    st.caption(f"🕒 {row['created_at']}")
