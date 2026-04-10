import streamlit as st
import time
import json
import os
from game import MemoryGame

st.set_page_config(page_title="카드 뒤집기 게임", page_icon="🧩", layout="centered")

# --- 데이터 관리 (최고 기록) ---
SCORE_FILE = "best_score.json"

def get_best_score():
    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_best_score(scores):
    with open(SCORE_FILE, 'w') as f:
        json.dump(scores, f)

best_scores = get_best_score()

# --- 사이드바: 옵션 설정 ---
with st.sidebar:
    st.header("⚙️ 게임 설정")
    difficulty = st.selectbox(
        "난이도 선택", 
        ["easy", "normal", "hard"], 
        format_func=lambda x: {"easy": "쉬움 (16장)", "normal": "보통 (24장)", "hard": "어려움 (36장)"}[x]
    )
    
    # 난이도가 변경되었으면 상태 초기화 로직을 다시 태우기 위한 플래그
    if 'current_difficulty' not in st.session_state:
        st.session_state.current_difficulty = difficulty
    diff_changed = st.session_state.current_difficulty != difficulty

# --- 세션 초기화 함수 ---
def init_game():
    st.session_state.game = MemoryGame(difficulty=st.session_state.current_difficulty)
    st.session_state.flipped = [] 
    st.session_state.matched = [] 
    st.session_state.moves = 0    
    st.session_state.wait = False 
    st.session_state.show_all = True
    st.session_state.cleared = False
    st.session_state.start_time = time.time()
    st.session_state.end_time = None

if 'game' not in st.session_state or diff_changed:
    if diff_changed:
        st.session_state.current_difficulty = difficulty
    init_game()

# --- 메인 화면 UI ---
st.title("🧩 메모리 매치 (카드 뒤집기)")
st.caption("초반 2초간 카드의 위치를 암기하고, 최단 시간/최소 시도로 모든 짝을 맞추세요!")

# 상단 대시보드 (버튼 및 지표 표시)
col1, col2, col3, col4 = st.columns([1.2, 1, 1, 1.3])

with col1:
    if st.button("🔄 게임 초기화", use_container_width=True):
        init_game()
        st.rerun()

with col2:
    st.metric("시도 횟수", f"{st.session_state.moves} 회")

with col3:
    # 타이머 로직 (클리어 시 타이머 멈춤)
    if st.session_state.end_time:
        elapsed = st.session_state.end_time - st.session_state.start_time
    else:
        elapsed = time.time() - st.session_state.start_time
    st.metric("진행 시간", f"{elapsed:.1f} 초")

with col4:
    diff_key = st.session_state.current_difficulty
    if diff_key in best_scores:
        st.metric("🏆 최고 기록", f"{best_scores[diff_key]['moves']}회 ({best_scores[diff_key]['time']:.1f}초)")
    else:
        st.metric("🏆 최고 기록", "없음")

st.markdown("---")

# 난이도에 따른 그리드 컬럼 수 설정
cols_count = 6 if st.session_state.current_difficulty == 'hard' else 4
cards = st.session_state.game.cards
num_cards = len(cards)
cols = st.columns(cols_count)

# 카드 렌더링
for i in range(num_cards):
    col = cols[i % cols_count]
    
    if st.session_state.show_all or i in st.session_state.matched or i in st.session_state.flipped:
        col.button(cards[i], key=f"visible_{i}", disabled=True, use_container_width=True)
    else:
        clicked = col.button("❓", key=f"hidden_{i}", disabled=(st.session_state.wait or st.session_state.show_all), use_container_width=True)
        
        if clicked and not st.session_state.wait and not st.session_state.show_all:
            st.session_state.flipped.append(i)
            
            if len(st.session_state.flipped) == 2:
                st.session_state.moves += 1
                idx1, idx2 = st.session_state.flipped
                
                if cards[idx1] == cards[idx2]:
                    st.session_state.matched.extend([idx1, idx2])
                    st.session_state.flipped = []
                else:
                    st.session_state.wait = True
            st.rerun()

# --- 하단부 로직 (특수 액션 이벤트 처리) ---
if st.session_state.show_all:
    time.sleep(2)
    st.session_state.show_all = False
    st.rerun()

if st.session_state.wait:
    time.sleep(1)
    st.session_state.flipped = []
    st.session_state.wait = False
    st.rerun()

if len(st.session_state.matched) == num_cards and not st.session_state.cleared:
    st.session_state.cleared = True
    st.session_state.end_time = time.time()
    final_time = st.session_state.end_time - st.session_state.start_time
    
    diff_key = st.session_state.current_difficulty
    is_new_record = False
    
    if diff_key not in best_scores:
        is_new_record = True
    else:
        # 시도 횟수가 더 적거나, 시도 횟수는 같은데 시간이 단축된 경우 신기록
        best_moves = best_scores[diff_key]['moves']
        best_time = best_scores[diff_key]['time']
        if st.session_state.moves < best_moves:
            is_new_record = True
        elif st.session_state.moves == best_moves and final_time < best_time:
            is_new_record = True
            
    if is_new_record:
        best_scores[diff_key] = {'moves': st.session_state.moves, 'time': round(final_time, 1)}
        save_best_score(best_scores)
        st.success(f"🎉 신기록 달성! [{diff_key.upper()} 난이도] {st.session_state.moves}회 시도, {final_time:.1f}초 통과!")
    else:
        st.success(f"🎉 게임 클리어! 총 {st.session_state.moves}번 시도, 시간은 {final_time:.1f}초 걸렸습니다.")
    
    st.balloons()
