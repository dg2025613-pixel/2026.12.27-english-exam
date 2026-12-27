import streamlit as st
import json
import os
import random
import uuid
from datetime import datetime

# =====================================
# 기본 설정
# =====================================

st.set_page_config(
    page_title="MY VOCABULARY",
    page_icon="📚",
    layout="wide"
)

WORDS_FILE = "words.json"
WRONG_FILE = "wrong_words.json"
HISTORY_FILE = "test_history.json"


# =====================================
# 데이터 저장 및 불러오기
# =====================================

def load_data(filename, default):
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return default
    return default


def save_data(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


if "words" not in st.session_state:
    st.session_state.words = load_data(WORDS_FILE, [])

    # 기존 단어에 시험 이름이 없다면 기본 단어장으로 분류
    for word in st.session_state.words:
        if "exam_name" not in word:
            word["exam_name"] = "기본 단어장"

    save_data(WORDS_FILE, st.session_state.words)


if "wrongs" not in st.session_state:
    st.session_state.wrongs = load_data(WRONG_FILE, [])


if "history" not in st.session_state:
    st.session_state.history = load_data(HISTORY_FILE, [])


if "quiz" not in st.session_state:
    st.session_state.quiz = []


if "result" not in st.session_state:
    st.session_state.result = None


if "quiz_active" not in st.session_state:
    st.session_state.quiz_active = False


if "page" not in st.session_state:
    st.session_state.page = "홈"


# =====================================
# 공통 함수
# =====================================

def get_exam_names():
    return sorted(set(
        word["exam_name"]
        for word in st.session_state.words
    ))


def get_wrong_count(exam_name):
    return sum(
        1 for word in st.session_state.wrongs
        if word["exam_name"] == exam_name
    )


def start_quiz(words, exam_name):
    st.session_state.quiz = random.sample(
        words, len(words)
    )

    st.session_state.quiz_exam = exam_name
    st.session_state.result = None
    st.session_state.quiz_active = True
    st.session_state.page = "단어 시험"


def remove_wrong(exam_name, english):
    st.session_state.wrongs = [
        w for w in st.session_state.wrongs
        if not (
            w["exam_name"] == exam_name
            and w["english"].lower() == english.lower()
        )
    ]


# =====================================
# 디자인
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #F7F9FC;
}

h1, h2, h3 {
    color: #263B5E;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: bold;
    min-height: 42px;
}

.word-card {
    background-color: #EEF3FA;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 8px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# 사이드바
# =====================================

st.sidebar.title("📚 MY VOCABULARY")

st.sidebar.radio(
    "메뉴",
    ["홈", "단어 관리", "단어 시험", "오답 노트", "시험 기록"],
    key="page"
)

st.sidebar.divider()

st.sidebar.metric(
    "전체 등록 단어",
    f"{len(st.session_state.words)}개"
)

st.sidebar.metric(
    "전체 오답 단어",
    f"{len(st.session_state.wrongs)}개"
)


# =====================================
# 홈
# =====================================

if st.session_state.page == "홈":

    st.title("📚 MY VOCABULARY")

    st.caption("나만의 영어 단어장")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "전체 단어",
        f"{len(st.session_state.words)}개"
    )

    col2.metric(
        "시험 종류",
        f"{len(get_exam_names())}개"
    )

    col3.metric(
        "오답 단어",
        f"{len(st.session_state.wrongs)}개"
    )

    st.divider()

    st.subheader("📖 나의 단어장")

    exams = get_exam_names()

    if exams:

        for exam in exams:

            exam_words = [
                w for w in st.session_state.words
                if w["exam_name"] == exam
            ]

            st.markdown(f"### 📁 {exam}")

            st.write(
                f"단어 {len(exam_words)}개 | "
                f"오답 {get_wrong_count(exam)}개"
            )

            with st.expander("단어 목록 보기"):

                for word in exam_words:
                    st.write(
                        f"**{word['english']}** : {word['korean']}"
                    )

    else:
        st.info("아직 등록된 단어가 없어. 단어를 추가해 봐!")


# =====================================
# 단어 관리
# =====================================

elif st.session_state.page == "단어 관리":

    st.title("📚 단어 관리")

    # -----------------------------
    # 개별 단어 등록
    # -----------------------------

    st.subheader("① 단어 하나씩 등록")

    with st.form("single_form"):

        exam_name = st.text_input(
            "시험 이름",
            placeholder="예: 영어 1과"
        )

        english = st.text_input(
            "영어 단어",
            placeholder="abandon"
        )

        korean = st.text_input(
            "한국어 뜻",
            placeholder="버리다, 포기하다"
        )

        submit = st.form_submit_button(
            "단어 등록",
            use_container_width=True
        )

        if submit:

            if exam_name.strip() and english.strip() and korean.strip():

                duplicate = any(
                    w["exam_name"] == exam_name.strip()
                    and w["english"].lower() == english.strip().lower()
                    for w in st.session_state.words
                )

                if duplicate:
                    st.warning("해당 시험에 이미 등록된 단어야.")

                else:

                    st.session_state.words.append({
                        "id": str(uuid.uuid4()),
                        "exam_name": exam_name.strip(),
                        "english": english.strip(),
                        "korean": korean.strip()
                    })

                    save_data(WORDS_FILE, st.session_state.words)

                    st.success("단어가 등록되었어!")
                    st.rerun()

            else:
                st.warning("모든 항목을 입력해 줘.")

    st.divider()

    # -----------------------------
    # 여러 단어 한꺼번에 등록
    # -----------------------------

    st.subheader("② 여러 단어 한꺼번에 등록")

    with st.form("bulk_form"):

        bulk_exam = st.text_input(
            "시험 이름",
            placeholder="예: 영어 1과"
        )

        col1, col2 = st.columns(2)

        with col1:
            bulk_english = st.text_area(
                "영어 단어",
                height=300,
                placeholder="""abandon
achieve
emphasize
significant
maintain"""
            )

        with col2:
            bulk_korean = st.text_area(
                "한국어 뜻",
                height=300,
                placeholder="""버리다, 포기하다
성취하다
강조하다
중요한, 상당한
유지하다"""
            )

        st.caption(
            "두 입력창의 같은 줄에 있는 단어와 뜻이 서로 연결돼."
        )

        bulk_submit = st.form_submit_button(
            "여러 단어 등록하기",
            use_container_width=True
        )

        if bulk_submit:

            if not bulk_exam.strip():
                st.error("시험 이름을 입력해 줘.")

            elif not bulk_english.strip() or not bulk_korean.strip():
                st.error("영어 단어와 한국어 뜻을 모두 입력해 줘.")

            else:

                english_list = bulk_english.splitlines()
                korean_list = bulk_korean.splitlines()

                if len(english_list) != len(korean_list):

                    st.error(
                        "영어 단어와 한국어 뜻의 줄 수가 서로 달라."
                    )

                else:

                    new_words = []
                    errors = []

                    existing = {
                        (
                            w["exam_name"],
                            w["english"].lower()
                        )
                        for w in st.session_state.words
                    }

                    for i, (eng, kor) in enumerate(
                        zip(english_list, korean_list), start=1
                    ):

                        eng = eng.strip()
                        kor = kor.strip()

                        if not eng and not kor:
                            continue

                        if not eng or not kor:
                            errors.append(
                                f"{i}번째 줄: 영어 또는 한국어 뜻이 비어 있어."
                            )
                            continue

                        key = (
                            bulk_exam.strip(),
                            eng.lower()
                        )

                        if key in existing:
                            errors.append(
                                f"{i}번째 줄: 중복 단어 ({eng})"
                            )
                            continue

                        new_words.append({
                            "id": str(uuid.uuid4()),
                            "exam_name": bulk_exam.strip(),
                            "english": eng,
                            "korean": kor
                        })

                        existing.add(key)

                    if new_words:

                        st.session_state.words.extend(new_words)

                        save_data(
                            WORDS_FILE,
                            st.session_state.words
                        )

                        st.success(
                            f"총 {len(new_words)}개의 단어를 등록했어!"
                        )

                    if errors:

                        for error in errors:
                            st.warning(error)

                    if new_words:
                        st.rerun()

    # -----------------------------
    # 등록된 단어 관리
    # -----------------------------

    st.subheader("③ 등록된 단어 관리")

    exams = get_exam_names()

    if exams:

        selected_exam = st.selectbox(
            "시험 선택",
            exams,
            key="manage_exam"
        )

        exam_words = [
            w for w in st.session_state.words
            if w["exam_name"] == selected_exam
        ]

        st.write(f"총 {len(exam_words)}개")

        for word in exam_words:

            with st.expander(word["english"]):

                st.write(f"뜻: {word['korean']}")

                with st.form(f"edit_{word['id']}"):

                    new_eng = st.text_input(
                        "영어",
                        value=word["english"]
                    )

                    new_kor = st.text_input(
                        "뜻",
                        value=word["korean"]
                    )

                    edit_submit = st.form_submit_button(
                        "수정하기"
                    )

                    if edit_submit:

                        word["english"] = new_eng.strip()
                        word["korean"] = new_kor.strip()

                        save_data(
                            WORDS_FILE,
                            st.session_state.words
                        )

                        st.success("수정 완료!")
                        st.rerun()

                if st.button(
                    "삭제하기",
                    key=f"del_{word['id']}"
                ):

                    st.session_state.words = [
                        w for w in st.session_state.words
                        if w["id"] != word["id"]
                    ]

                    save_data(
                        WORDS_FILE,
                        st.session_state.words
                    )

                    st.rerun()

    else:
        st.info("등록된 단어가 없어.")


# =====================================
# 단어 시험
# =====================================

elif st.session_state.page == "단어 시험":

    st.title("✏️ 영어 단어 시험")

    # 시험 설정

    if not st.session_state.quiz_active and st.session_state.result is None:

        exams = get_exam_names()

        if not exams:
            st.warning("먼저 단어를 등록해 줘.")

        else:

            selected_exam = st.selectbox(
                "시험 이름 선택",
                exams
            )

            available_words = [
                w for w in st.session_state.words
                if w["exam_name"] == selected_exam
            ]

            st.write(
                f"선택한 시험의 단어 수: {len(available_words)}개"
            )

            count = st.number_input(
                "문제 개수",
                min_value=1,
                max_value=len(available_words),
                value=min(10, len(available_words))
            )

            if st.button(
                "시험 시작하기",
                use_container_width=True
            ):

                quiz = random.sample(
                    available_words,
                    int(count)
                )

                start_quiz(quiz, selected_exam)

                st.rerun()

    # 시험 진행

    if st.session_state.quiz_active:

        quiz = st.session_state.quiz

        st.subheader(
            f"📖 {st.session_state.quiz_exam}"
        )

        st.write(f"총 {len(quiz)}문제")

        with st.form("quiz_form"):

            answers = []

            for i, word in enumerate(quiz):

                st.markdown(f"### 문제 {i+1}")

                st.markdown(
                    f"""
                    <div class="word-card">
                        <h3>{word['english']}</h3>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                answer = st.text_input(
                    "한국어 뜻",
                    key=f"quiz_answer_{i}"
                )

                answers.append(answer)

            submitted = st.form_submit_button(
                "제출하고 채점하기",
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
                st.session_state.quiz_active = False

                exam = st.session_state.quiz_exam

                correct_count = sum(
                    1 for r in results if r["correct"]
                )

                score = round(
                    correct_count / len(results) * 100,
                    1
                )

                # 시험 기록 저장

                st.session_state.history.append({
                    "exam_name": exam,
                    "date": datetime.now().strftime(
                        "%Y-%m-%d %H:%M"
                    ),
                    "total": len(results),
                    "correct": correct_count,
                    "score": score
                })

                save_data(
                    HISTORY_FILE,
                    st.session_state.history
                )

                # 오답 저장 및 정답 처리 시 제거

                for r in results:

                    if r["correct"]:

                        remove_wrong(
                            exam,
                            r["english"]
                        )

                    else:

                        remove_wrong(
                            exam,
                            r["english"]
                        )

                        st.session_state.wrongs.append({
                            "exam_name": exam,
                            "english": r["english"],
                            "korean": r["korean"]
                        })

                save_data(
                    WRONG_FILE,
                    st.session_state.wrongs
                )

                st.rerun()

    # 시험 결과

    if st.session_state.result is not None:

        results = st.session_state.result

        exam = st.session_state.quiz_exam

        correct_count = sum(
            1 for r in results if r["correct"]
        )

        total = len(results)

        score = round(
            correct_count / total * 100,
            1
        )

        st.divider()

        st.subheader(f"📊 {exam} 시험 결과")

        c1, c2, c3 = st.columns(3)

        c1.metric("전체 문제", f"{total}개")
        c2.metric("정답", f"{correct_count}개")
        c3.metric("정답률", f"{score}%")

        st.progress(score / 100)

        st.divider()

        st.subheader("문제별 결과")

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

        if st.button(
            "틀린 단어 다시 시험",
            use_container_width=True
        ):

            wrong = [
                {
                    "id": str(uuid.uuid4()),
                    "exam_name": exam,
                    "english": r["english"],
                    "korean": r["korean"]
                }
                for r in results
                if not r["correct"]
            ]

            if wrong:
                start_quiz(wrong, exam)
                st.rerun()

            else:
                st.success("모든 문제를 맞혔어!")

        if st.button(
            "새로운 시험 보기",
            use_container_width=True
        ):

            st.session_state.result = None
            st.session_state.quiz_active = False
            st.rerun()


# =====================================
# 오답 노트
# =====================================

elif st.session_state.page == "오답 노트":

    st.title("📊 오답 노트")

    if st.session_state.wrongs:

        exams = sorted(set(
            w["exam_name"]
            for w in st.session_state.wrongs
        ))

        selected_exam = st.selectbox(
            "시험 이름 선택",
            exams
        )

        wrong_words = [
            w for w in st.session_state.wrongs
            if w["exam_name"] == selected_exam
        ]

        st.subheader(
            f"📁 {selected_exam} 오답 단어"
        )

        st.write(f"오답 {len(wrong_words)}개")

        for word in wrong_words:

            st.markdown(
                f"""
                <div class="word-card">
                    <h4>{word['english']}</h4>
                    <p>{word['korean']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        if st.button(
            "이 시험의 오답 다시 풀기",
            use_container_width=True
        ):

            quiz = [
                {
                    "id": str(uuid.uuid4()),
                    "exam_name": selected_exam,
                    "english": w["english"],
                    "korean": w["korean"]
                }
                for w in wrong_words
            ]

            start_quiz(quiz, selected_exam)
            st.rerun()

    else:

        st.success("현재 오답 단어가 없어!")


# =====================================
# 시험 기록
# =====================================

elif st.session_state.page == "시험 기록":

    st.title("📈 시험 기록")

    history = st.session_state.history

    if history:

        exams = sorted(set(
            h["exam_name"] for h in history
        ))

        selected_exam = st.selectbox(
            "시험 이름 선택",
            exams
        )

        records = [
            h for h in history
            if h["exam_name"] == selected_exam
        ]

        st.subheader(f"📁 {selected_exam}")

        for record in reversed(records):

            with st.expander(
                f"{record['date']} | {record['score']}점"
            ):

                st.write(
                    f"전체 문제: {record['total']}개"
                )

                st.write(
                    f"정답: {record['correct']}개"
                )

                st.write(
                    f"정답률: {record['score']}%"
                )

    else:

        st.info("아직 시험 기록이 없어.")
