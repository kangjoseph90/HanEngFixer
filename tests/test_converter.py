"""
한영 변환 모듈 테스트
"""

import sys
import os

# 소스 경로 추가
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from converter import eng_to_kor, kor_to_eng


class TestEngToKor:
    """영타 → 한글 변환 테스트"""
    
    def test_simple_word(self):
        """기본 단어 변환"""
        assert eng_to_kor('dkssud') == '안녕'
        assert eng_to_kor('gksrmf') == '한글'
    
    def test_double_consonant(self):
        """쌍자음 변환"""
        assert eng_to_kor('Qkqh') == '빠보'  # ㅃ
    
    def test_with_special_chars(self):
        """특수문자 포함"""
        assert eng_to_kor('dkssud!') == '안녕!'
        assert eng_to_kor('dkssud?') == '안녕?'
        assert eng_to_kor('dkssud123') == '안녕123'
    
    def test_with_space(self):
        """공백 포함"""
        assert eng_to_kor('dkssud gksrmf') == '안녕 한글'
    
    def test_empty_string(self):
        """빈 문자열"""
        assert eng_to_kor('') == ''
    
    def test_animal_words(self):
        """동물 단어"""
        assert eng_to_kor('rhdiddl') == '고양이'
        assert eng_to_kor('rhddls') == '공인'


class TestKorToEng:
    """한글 → 영타 변환 테스트"""
    
    def test_simple_word(self):
        """기본 단어 변환"""
        result = kor_to_eng('안녕')
        assert result.lower() == 'dkssud'
    
    def test_compound_vowel(self):
        """복합 모음 분해"""
        result = kor_to_eng('화')
        # ㅎ + ㅗㅏ = g + h + k (ghk가 아닌 ghl... 아 ghk가 맞음)
        assert 'h' in result.lower() and 'k' in result.lower()
    
    def test_with_jongseong(self):
        """종성 포함"""
        result = kor_to_eng('한')
        assert result.lower() == 'gks'  # ㅎ + ㅏ + ㄴ


class TestRoundTrip:
    """양방향 변환 테스트"""
    
    def test_eng_kor_eng(self):
        """영타 -> 한글 -> 영타 왕복"""
        original = 'dkssud'
        korean = eng_to_kor(original)
        back = kor_to_eng(korean)
        assert back.lower() == original.lower()
    
    def test_common_words(self):
        """자주 쓰는 단어들"""
        words = [
            ('dkssud', '안녕'),
            ('gksrmf', '한글'),
            ('rhdiddl', '고양이'),
        ]
        for eng, kor in words:
            assert eng_to_kor(eng) == kor


def run_tests():
    """간단한 테스트 러너"""
    import traceback
    
    test_classes = [TestEngToKor, TestKorToEng, TestRoundTrip]
    passed = 0
    failed = 0
    
    for test_class in test_classes:
        print(f"\n{'=' * 50}")
        print(f"테스트 클래스: {test_class.__name__}")
        print('=' * 50)
        
        instance = test_class()
        for method_name in dir(instance):
            if method_name.startswith('test_'):
                try:
                    getattr(instance, method_name)()
                    print(f"  ✓ {method_name}")
                    passed += 1
                except AssertionError as e:
                    print(f"  ✗ {method_name}: {e}")
                    failed += 1
                except Exception as e:
                    print(f"  ✗ {method_name}: {e}")
                    traceback.print_exc()
                    failed += 1
    
    print(f"\n{'=' * 50}")
    print(f"결과: {passed}개 통과, {failed}개 실패")
    print('=' * 50)
    
    return failed == 0


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
