```python
import streamlit as st
import json
import os
import random
import uuid

# -----------------------------
# 기본 설정
# -----------------------------
st.set_page_config(
    page_title="나만의 영어 단어장",
    page_icon="📚",
    layout="centered"
)

DATA_FILE = "words.json"

# -----------------------------
# 데이터 불러오기 및 저장
# -----------------------------
def load_words():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_words():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.words, f, ensure_ascii=False, indent=4)


if "words" not in st.session_state:
    st.session_state.words = load_words()

if "quiz" not in st.session_state:
    st.session_state.quiz = []

if "result" not in st.session_state:
    st.session_state.result = None


# -----------------------------
# 디자인
# -----------------------------
st.markdown("""
<style>
    .main {
        background-color: #F8FAFC;
    }

    .title {
        font-size: 32px;
        font-weight: bold;
        color: #263B5E;
        text-align: center;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748B;
        text-align: center;
        margin-bottom: 30px;
    }

    .word-box {
        background-color: #EEF4FF;
        padding: 18px;
        border-radius: 12px;
        margin-bottom: 10px;
    }

    div.stButton > button {
        border-radius: 10px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# 사이드바 메뉴
# -----------------------------
st.sidebar.title("📚 MY VOCABULARY")

page = st.sidebar.radio(
    "메뉴",
    ["홈", "단어 관리", "단어 시험", "오답 노트"]
)

st.sidebar.divider()
st.sidebar.metric("등록된 단어", f"{len(st.session_state.words)}개")


# -----------------------------
# 홈 화면
# -----------------------------
if page == "홈":

    st.markdown('<div class="title">MY VOCABULARY</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="subtitle">나만의 영어 단어 시험장</div>',
        unsafe_allow_html=True
    )

    st.markdown("### 🏠 나의 단어장")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("전체 단어", f"{len(st.session_state.words)}개")

    with col2:
        wrong_count = len(st.session_state.get("wrong_words", []))
        st.metric("최근 오답 단어", f"{wrong_count}개")

    st.divider()

    st.markdown("### 시작하기")

    st.write("📚 **단어 관리**")
    st.write("새로운 영어 단어와 뜻을 등록하고 관리할 수 있어.")

    st.write("✏️ **단어 시험**")
    st.write("등록한 단어를 활용해서 영어 → 한국어 시험을 볼 수 있어.")

    st.write("📊 **오답 노트**")
    st.write("시험에서 틀린 단어를 모아서 다시 공부할 수 있어.")


# -----------------------------
# 단어 관리
# -----------------------------
elif page == "단어 관리":

    st.title("📚 단어 관리")

    st.markdown("### 새로운 단어 등록")

    with st.form("add_word_form", clear_on_submit=True):

        english = st.text_input(
            "영어 단어",
            placeholder="예: abandon"
        )

        korean = st.text_input(
            "한국어 뜻",
            placeholder="예: 버리다, 포기하다"
        )

        submitted = st.form_submit_button(
            "단어 등록",
            use_container_width=True
        )

        if submitted:

            if english.strip() and korean.strip():

                new_word = {
                    "id": str(uuid.uuid4()),
                    "english": english.strip(),
                    "korean": korean.strip()
                }

                st.session_state.words.append(new_word)
                save_words()

                st.success("단어가 등록되었어!")
                st.rerun()

            else:
                st.warning("영어 단어와 뜻을 모두 입력해 줘.")

    st.divider()

    st.markdown("### 등록된 단어 목록")

    if st.session_state.words:

        for index, word in enumerate(st.session_state.words):

            col1, col2, col3 = st.columns([2, 2, 1])

            with col1:
                st.write(f"**{word['english']}**")

            with col2:
                st.write(word["korean"])

            with col3:
                if st.button("삭제", key=f"delete_{word['id']}"):

                    st.session_state.words = [
                        w for w in st.session_state.words
                        if w["id"] != word["id"]
                    ]

                    save_words()
                    st.rerun()

    else:
        st.info("아직 등록된 단어가 없어. 새로운 단어를 추가해 봐!")


# -----------------------------
# 단어 시험
# -----------------------------
elif page == "단어 시험":

    st.title("✏️ 영어 단어 시험")

    if len(st.session_state.words) == 0:

        st.warning("시험을 보려면 먼저 단어를 등록해야 해.")

    else:

        if st.session_state.result is None:

            st.markdown("### 시험 설정")

            max_count = len(st.session_state.words)

            count = st.number_input(
                "시험 문제 개수",
                min_value=1,
                max_value=max_count,
                value=min(10, max_count),
                step=1
            )

            if st.button("시험 시작하기", use_container_width=True):

                st.session_state.quiz = random.sample(
                    st.session_state.words,
                    int(count)
                )

                st.session_state.result = None
                st.session_state.quiz_active = True

                st.rerun()

        # 시험 진행
        if st.session_state.get("quiz_active", False):

            quiz = st.session_state.quiz

            st.divider()

            st.subheader(f"총 {len(quiz)}문제")

            with st.form("quiz_form"):

                answers = []

                for i, word in enumerate(quiz):

                    st.markdown(f"#### 문제 {i + 1}")

                    st.markdown(
                        f'<div class="word-box">'
                        f'<h3>{word["english"]}</h3>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                    answer = st.text_input(
                        "한국어 뜻을 입력하세요.",
                        key=f"answer_{i}"
                    )

                    answers.append(answer)

                submitted = st.form_submit_button(
                    "시험 제출 및 채점",
                    use_container_width=True
                )

                if submitted:

                    results = []

                    for word, answer in zip(quiz, answers):

                        correct = answer == word["korean"]

                        results.append({
                            "english": word["english"],
                            "korean": word["korean"],
                            "answer": answer,
                            "correct": correct
                        })

                    st.session_state.result = results

                    # 오답 저장
                    wrong = [
                        {
                            "english": r["english"],
                            "korean": r["korean"]
                        }
                        for r in results
                        if not r["correct"]
                    ]

                    st.session_state.wrong_words = wrong

                    st.session_state.quiz_active = False

                    st.rerun()

        # 시험 결과
        if st.session_state.result is not None:

            results = st.session_state.result

            correct_count = sum(
                1 for r in results if r["correct"]
            )

            total = len(results)

            score = round(correct_count / total * 100, 1)

            st.divider()

            st.subheader("📊 시험 결과")

            col1, col2, col3 = st.columns(3)

            col1.metric("총 문제", f"{total}개")
            col2.metric("정답", f"{correct_count}개")
            col3.metric("정답률", f"{score}%")

            st.progress(score / 100)

            st.divider()

            st.markdown("### 문제별 결과")

            for i, r in enumerate(results):

                if r["correct"]:
                    st.success(
                        f"⭕ {i+1}. {r['english']} : {r['korean']}"
                    )

                else:
                    st.error(
                        f"❌ {i+1}. {r['english']}\n\n"
                        f"내 답: {r['answer'] or '(미입력)'}\n\n"
                        f"정답: {r['korean']}"
                    )

            st.divider()

            if st.button("다시 시험 보기", use_container_width=True):

                st.session_state.result = None
                st.session_state.quiz_active = False
                st.rerun()

            if st.button("틀린 단어 다시 시험", use_container_width=True):

                wrong_words = [
                    {
                        "id": str(uuid.uuid4()),
                        "english": r["english"],
                        "korean": r["korean"]
                    }
                    for r in results
                    if not r["correct"]
                ]

                if wrong_words:

                    st.session_state.quiz = wrong_words
                    st.session_state.result = None
                    st.session_state.quiz_active = True

                    st.rerun()

                else:
                    st.success("틀린 문제가 없어!")


# -----------------------------
# 오답 노트
# -----------------------------
elif page == "오답 노트":

    st.title("📊 오답 노트")

    wrong_words = st.session_state.get("wrong_words", [])

    if wrong_words:

        st.write(f"현재 오답 단어: {len(wrong_words)}개")

        for word in wrong_words:

            st.markdown(
                f"""
                <div class="word-box">
                    <h4>{word['english']}</h4>
                    <p>{word['korean']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        if st.button("오답 단어 시험 보기"):

            st.session_state.quiz = [
                {
                    "id": str(uuid.uuid4()),
                    "english": w["english"],
                    "korean": w["korean"]
                }
                for w in wrong_words
            ]

            st.session_state.result = None
            st.session_state.quiz_active = True

            st.rerun()

    else:

        st.info("아직 오답 단어가 없어!")
```
