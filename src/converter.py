"""
한영 변환 모듈

QWERTY 키보드 영타를 한글로, 한글을 영타로 변환하는 기능을 제공합니다.
"""

# QWERTY 키보드 → 한글 자소 매핑
ENG_TO_KOR = {
    # 자음
    'r': 'ㄱ', 'R': 'ㄲ', 's': 'ㄴ', 'e': 'ㄷ', 'E': 'ㄸ',
    'f': 'ㄹ', 'a': 'ㅁ', 'q': 'ㅂ', 'Q': 'ㅃ', 't': 'ㅅ',
    'T': 'ㅆ', 'd': 'ㅇ', 'w': 'ㅈ', 'W': 'ㅉ', 'c': 'ㅊ',
    'z': 'ㅋ', 'x': 'ㅌ', 'v': 'ㅍ', 'g': 'ㅎ',
    # 모음
    'k': 'ㅏ', 'o': 'ㅐ', 'i': 'ㅑ', 'O': 'ㅒ', 'j': 'ㅓ',
    'p': 'ㅔ', 'u': 'ㅕ', 'P': 'ㅖ', 'h': 'ㅗ', 'y': 'ㅛ',
    'n': 'ㅜ', 'b': 'ㅠ', 'm': 'ㅡ', 'l': 'ㅣ',
}

# 한글 자소 → QWERTY 키보드 매핑 (역변환용)
KOR_TO_ENG = {v: k for k, v in ENG_TO_KOR.items()}

# 초성 리스트 (19개)
CHOSEONG = ['ㄱ', 'ㄲ', 'ㄴ', 'ㄷ', 'ㄸ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅃ', 'ㅅ',
            'ㅆ', 'ㅇ', 'ㅈ', 'ㅉ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']

# 중성 리스트 (21개)
JUNGSEONG = ['ㅏ', 'ㅐ', 'ㅑ', 'ㅒ', 'ㅓ', 'ㅔ', 'ㅕ', 'ㅖ', 'ㅗ', 'ㅘ',
             'ㅙ', 'ㅚ', 'ㅛ', 'ㅜ', 'ㅝ', 'ㅞ', 'ㅟ', 'ㅠ', 'ㅡ', 'ㅢ', 'ㅣ']

# 종성 리스트 (28개, 첫번째는 종성 없음)
JONGSEONG = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ',
             'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ',
             'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']

# 복합 모음 조합 규칙
COMPOUND_VOWEL = {
    ('ㅗ', 'ㅏ'): 'ㅘ',  # ㅗ + ㅏ = ㅘ
    ('ㅗ', 'ㅐ'): 'ㅙ',  # ㅗ + ㅐ = ㅙ
    ('ㅗ', 'ㅣ'): 'ㅚ',  # ㅗ + ㅣ = ㅚ
    ('ㅜ', 'ㅓ'): 'ㅝ',  # ㅜ + ㅓ = ㅝ
    ('ㅜ', 'ㅔ'): 'ㅞ',  # ㅜ + ㅔ = ㅞ
    ('ㅜ', 'ㅣ'): 'ㅟ',  # ㅜ + ㅣ = ㅟ
    ('ㅡ', 'ㅣ'): 'ㅢ',  # ㅡ + ㅣ = ㅢ
}

# 복합 종성 조합 규칙
COMPOUND_JONGSEONG = {
    ('ㄱ', 'ㅅ'): 'ㄳ',
    ('ㄴ', 'ㅈ'): 'ㄵ',
    ('ㄴ', 'ㅎ'): 'ㄶ',
    ('ㄹ', 'ㄱ'): 'ㄺ',
    ('ㄹ', 'ㅁ'): 'ㄻ',
    ('ㄹ', 'ㅂ'): 'ㄼ',
    ('ㄹ', 'ㅅ'): 'ㄽ',
    ('ㄹ', 'ㅌ'): 'ㄾ',
    ('ㄹ', 'ㅍ'): 'ㄿ',
    ('ㄹ', 'ㅎ'): 'ㅀ',
    ('ㅂ', 'ㅅ'): 'ㅄ',
}

# 복합 종성 분해 (종성 → 단자음 두 개)
COMPOUND_JONGSEONG_SPLIT = {v: k for k, v in COMPOUND_JONGSEONG.items()}

# 복합 모음 분해
COMPOUND_VOWEL_SPLIT = {v: k for k, v in COMPOUND_VOWEL.items()}


def is_choseong(char: str) -> bool:
    """초성인지 확인"""
    return char in CHOSEONG


def is_jungseong(char: str) -> bool:
    """중성인지 확인"""
    return char in JUNGSEONG


def is_jongseong(char: str) -> bool:
    """종성으로 사용 가능한지 확인 (쌍자음 ㄲ, ㅆ 제외하고는 대부분 가능)"""
    return char in JONGSEONG and char != ''


def compose_syllable(cho: str, jung: str, jong: str = '') -> str:
    """초성, 중성, 종성을 조합하여 한글 음절 생성"""
    if cho not in CHOSEONG or jung not in JUNGSEONG:
        return None
    
    cho_idx = CHOSEONG.index(cho)
    jung_idx = JUNGSEONG.index(jung)
    jong_idx = JONGSEONG.index(jong) if jong in JONGSEONG else 0
    
    # 유니코드 한글 음절 계산
    # 한글 음절 = 0xAC00 + (초성 * 21 * 28) + (중성 * 28) + 종성
    code = 0xAC00 + (cho_idx * 21 * 28) + (jung_idx * 28) + jong_idx
    return chr(code)


def decompose_syllable(char: str) -> tuple:
    """한글 음절을 초성, 중성, 종성으로 분해"""
    code = ord(char)
    
    # 한글 음절 범위 확인 (가 ~ 힣)
    if code < 0xAC00 or code > 0xD7A3:
        return None
    
    code -= 0xAC00
    cho_idx = code // (21 * 28)
    jung_idx = (code % (21 * 28)) // 28
    jong_idx = code % 28
    
    return (CHOSEONG[cho_idx], JUNGSEONG[jung_idx], JONGSEONG[jong_idx])


class HangulAutomata:
    """한글 오토마타 - 자소를 조합하여 음절을 만드는 상태 기계"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """상태 초기화"""
        self.cho = ''    # 초성
        self.jung = ''   # 중성
        self.jong = ''   # 종성
        self.result = [] # 완성된 문자들
    
    def get_current_char(self) -> str:
        """현재 조합 중인 문자 반환"""
        if self.cho and self.jung:
            return compose_syllable(self.cho, self.jung, self.jong)
        elif self.cho:
            return self.cho
        elif self.jung:
            return self.jung
        return ''
    
    def flush(self):
        """현재 조합 중인 문자를 결과에 추가하고 상태 초기화"""
        current = self.get_current_char()
        if current:
            self.result.append(current)
        self.cho = ''
        self.jung = ''
        self.jong = ''
    
    def add_jaso(self, jaso: str):
        """자소 추가"""
        if is_jungseong(jaso):
            # 모음 입력
            self._add_vowel(jaso)
        elif is_choseong(jaso):
            # 자음 입력
            self._add_consonant(jaso)
        else:
            # 그 외 문자는 그대로 추가
            self.flush()
            self.result.append(jaso)
    
    def _add_vowel(self, v: str):
        """모음 추가"""
        if not self.cho:
            # 초성 없이 모음만 (예: ㅏ)
            if self.jung:
                # 복합 모음 시도
                compound = COMPOUND_VOWEL.get((self.jung, v))
                if compound:
                    self.jung = compound
                else:
                    self.flush()
                    self.jung = v
            else:
                self.jung = v
        elif not self.jung:
            # 초성 + 중성
            self.jung = v
        elif not self.jong:
            # 이미 초성+중성이 있는데 모음이 또 오면
            # 복합 모음 시도
            compound = COMPOUND_VOWEL.get((self.jung, v))
            if compound:
                self.jung = compound
            else:
                # 새 음절 시작
                self.flush()
                self.jung = v
        else:
            # 초성+중성+종성이 있는데 모음이 오면
            # 종성이 다음 음절의 초성으로 이동
            if self.jong in COMPOUND_JONGSEONG_SPLIT:
                # 복합 종성 분해
                jong1, jong2 = COMPOUND_JONGSEONG_SPLIT[self.jong]
                self.jong = jong1
                self.flush()
                self.cho = jong2
                self.jung = v
            else:
                # 단일 종성
                next_cho = self.jong
                self.jong = ''
                self.flush()
                self.cho = next_cho
                self.jung = v
    
    def _add_consonant(self, c: str):
        """자음 추가"""
        if not self.cho:
            # 초성 설정
            self.cho = c
        elif not self.jung:
            # 초성만 있는 상태에서 또 자음이 오면
            # 이전 초성을 결과에 추가하고 새 초성 설정
            self.flush()
            self.cho = c
        elif not self.jong:
            # 초성+중성 있는 상태에서 자음이 오면 종성 후보
            if c in JONGSEONG:
                self.jong = c
            else:
                # 종성으로 사용 불가 (ㄸ, ㅃ, ㅉ 등)
                self.flush()
                self.cho = c
        else:
            # 이미 종성이 있는 상태
            # 복합 종성 시도
            compound = COMPOUND_JONGSEONG.get((self.jong, c))
            if compound:
                self.jong = compound
            else:
                # 새 음절 시작
                self.flush()
                self.cho = c
    
    def get_result(self) -> str:
        """최종 결과 반환"""
        self.flush()
        return ''.join(self.result)


def eng_to_kor(text: str) -> str:
    """
    영타를 한글로 변환
    
    Args:
        text: QWERTY 영타 문자열 (예: 'dkssud')
    
    Returns:
        한글 문자열 (예: '안녕')
    """
    automata = HangulAutomata()
    
    for char in text:
        if char in ENG_TO_KOR:
            jaso = ENG_TO_KOR[char]
            automata.add_jaso(jaso)
        elif char.lower() in ENG_TO_KOR:
            # 대문자지만 매핑에 없는 경우 (예: 'D' -> 'd' 매핑 사용)
            jaso = ENG_TO_KOR[char.lower()]
            automata.add_jaso(jaso)
        else:
            # 변환 불가능한 문자는 그대로 추가
            automata.flush()
            automata.result.append(char)
    
    return automata.get_result()


def kor_to_eng(text: str) -> str:
    """
    한글을 영타로 변환
    
    Args:
        text: 한글 문자열 (예: '안녕')
    
    Returns:
        QWERTY 영타 문자열 (예: 'dkssud')
    """
    result = []
    
    for char in text:
        decomposed = decompose_syllable(char)
        if decomposed:
            cho, jung, jong = decomposed
            
            # 초성 변환
            if cho in KOR_TO_ENG:
                result.append(KOR_TO_ENG[cho])
            
            # 중성 변환 (복합 모음 분해)
            if jung in COMPOUND_VOWEL_SPLIT:
                v1, v2 = COMPOUND_VOWEL_SPLIT[jung]
                if v1 in KOR_TO_ENG:
                    result.append(KOR_TO_ENG[v1])
                if v2 in KOR_TO_ENG:
                    result.append(KOR_TO_ENG[v2])
            elif jung in KOR_TO_ENG:
                result.append(KOR_TO_ENG[jung])
            
            # 종성 변환 (복합 종성 분해)
            if jong:
                if jong in COMPOUND_JONGSEONG_SPLIT:
                    j1, j2 = COMPOUND_JONGSEONG_SPLIT[jong]
                    if j1 in KOR_TO_ENG:
                        result.append(KOR_TO_ENG[j1])
                    if j2 in KOR_TO_ENG:
                        result.append(KOR_TO_ENG[j2])
                elif jong in KOR_TO_ENG:
                    result.append(KOR_TO_ENG[jong])
        elif char in KOR_TO_ENG:
            # 단독 자소 (ㄱ, ㅏ 등)
            result.append(KOR_TO_ENG[char])
        else:
            # 그 외 문자는 그대로
            result.append(char)
    
    return ''.join(result)


if __name__ == '__main__':
    # 테스트
    test_cases = [
        ('dkssud', '안녕'),
        ('gksrmf', '한글'),
        ('Qkqh', '빠보'),
        ('dkssudgktepdy', '안녕하세요'),
        ('ㅁㅎ', 'ak'),  # 역변환 테스트용
    ]
    
    print("=== 영타 → 한글 테스트 ===")
    for eng, expected in test_cases[:-1]:
        result = eng_to_kor(eng)
        status = "✓" if result == expected else "✗"
        print(f"{status} '{eng}' → '{result}' (기대값: '{expected}')")
    
    print("\n=== 한글 → 영타 테스트 ===")
    for eng, kor in test_cases[:-1]:
        result = kor_to_eng(kor)
        # 대소문자 무시하고 비교
        status = "✓" if result.lower() == eng.lower() else "✗"
        print(f"{status} '{kor}' → '{result}' (기대값: '{eng}')")
