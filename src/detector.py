"""
지능형 판단 엔진

입력된 영타가 한글 오타인지, 아니면 의도적인 영어 입력인지 판단합니다.
구조적 한글 분석(Syllable completion, validity)을 중심으로 수행합니다.
"""

import os
import re

# 자소 분류 (판단용)
CHOSEONG_LIST = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNGSEONG_LIST = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONGSEONG_LIST = 'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'

class IntelligentDetector:
    def __init__(self, english_dict_path: str = None):
        self.english_common = set()
        if english_dict_path and os.path.exists(english_dict_path):
            try:
                with open(english_dict_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        word = line.strip().lower()
                        if word:
                            self.english_common.add(word)
            except Exception as e:
                print(f"Failed to load English dictionary: {e}")

    def is_english_common(self, text: str) -> bool:
        """흔한 영어 단어나 키보드 패턴인지 확인"""
        return text.lower() in self.english_common

    def calculate_korean_score(self, converted_kor: str) -> float:
        """
        한글 구조적 적합도 점수 계산 (0.0 ~ 1.0)
        1.0에 가까울수록 한국어다운 구조임.
        """
        if not converted_kor:
            return 0.0

        total_chars = len(converted_kor)
        completed_syllables = 0 # 완성된 음절 (가, 한 등)
        broken_jasos = 0        # 낱자 (ㄱ, ㅏ 등)
        
        for char in converted_kor:
            code = ord(char)
            if 0xAC00 <= code <= 0xD7A3:
                completed_syllables += 1
            else:
                # 한글 자모 범위 (ㄱ~ㅎ, ㅏ~ㅣ)
                if 0x3131 <= code <= 0x3163:
                    broken_jasos += 1

        # 점수 계산 logic
        # 1. 완성된 음절 비중 (가장 중요)
        completion_ratio = completed_syllables / total_chars if total_chars > 0 else 0
        
        # 2. 낱자 패널티 (자음만 나열되거나 모음만 나열되는 경우)
        penalty = (broken_jasos / total_chars) * 0.5
        
        score = completion_ratio - penalty
        return max(0.0, score)

    def should_convert(self, original_eng: str, converted_kor: str) -> bool:
        """
        최종 판단: 변환할 것인가?
        """
        # 1. 너무 짧으면 일단 보류 (오작동 방지)
        if len(original_eng) < 2:
            return False

        # 2. 흔한 영어 단어는 제외 (the, and, did 등)
        if self.is_english_common(original_eng):
            # 단, 'dkssud' 같은 경우는 영어 사전에 없을 것이므로 통과됨
            return False

        # 3. 한글 구조 점수 분석
        kor_score = self.calculate_korean_score(converted_kor)
        
        # 임계값 설정: 
        # 완성된 음절이 대다수면 (예: 'dkssud' -> '안녕' = 1.0) 변환
        # 자음만 있으면 (예: 'asdf' -> 'ㅁㄴㅇㄹ' = -0.5) 변환 안함
        if kor_score >= 0.6:
            return True
            
        return False

if __name__ == '__main__':
    # 테스트
    detector = IntelligentDetector(english_dict_path='data/english_common.txt')
    
    test_cases = [
        ('dkssud', '안녕'),
        ('hello', 'ㅗㄷㅣㅣㅐ'),
        ('asdf', 'ㅁㄴㅇㄹ'),
        ('gksrmf', '한글'),
        ('the', '솥'),
        ('and', '뭉'),
        ('did', '양'),
        ('qwerty', 'ㅂㅈㄷㄱㅅㅛ'),
        ('python', 'ㅔㅛ소ㅐㅜ'),
    ]
    
    print(f"{'Input':<10} | {'Converted':<10} | {'Score':<6} | {'Should Convert?'}")
    print("-" * 55)
    for eng, kor in test_cases:
        score = detector.calculate_korean_score(kor)
        should = detector.should_convert(eng, kor)
        print(f"{eng:<10} | {kor:<10} | {score:<6.2f} | {should}")
