import random

class MemoryGame:
    def __init__(self, difficulty='easy'):
        # 난이도 설정 (문자열 값으로 받음)
        self.difficulty = difficulty
        
        # 총 18쌍(36장)을 지원할 수 있는 이모지 풀
        self.all_emojis = [
            '🐶', '🐱', '🐭', '🐹', '🐰', '🦊', '🐻', '🐼', 
            '🐨', '🐯', '🦁', '🐮', '🐷', '🐸', '🐵', '🚀',
            '🌟', '🍎'
        ]
        self.reset()
        
    def reset(self):
        # 난이도에 따른 쌍(pair) 개수 설정
        if self.difficulty == 'easy':
            pairs = 8    # 4x4 (16장)
        elif self.difficulty == 'normal':
            pairs = 12   # 4x6 (24장)
        elif self.difficulty == 'hard':
            pairs = 18   # 6x6 (36장)
        else:
            pairs = 8
            
        # 선택된 개수만큼 배열을 슬라이싱하여 2번씩 넣어 짝을 만듦
        selected_emojis = self.all_emojis[:pairs]
        self.cards = selected_emojis * 2
        
        # 카드 섞기
        random.shuffle(self.cards)
