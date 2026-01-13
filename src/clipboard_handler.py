"""
클립보드 핸들러 모듈

클립보드를 활용한 검증 및 수정 로직을 제공합니다.
"""

import pyperclip
import time
from pynput.keyboard import Controller, Key


class ClipboardHandler:
    """클립보드 기반 텍스트 검증 및 수정"""
    
    def __init__(self):
        self.keyboard = Controller()
        self._delay = 0.001  # 극한의 속도
        
    def _wait_for_clipboard(self, expected_text: str, timeout: float = 0.5) -> bool:
        """
        클립보드 내용이 expected_text로 업데이트될 때까지 대기
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                if pyperclip.paste() == expected_text:
                    return True
            except:
                pass
            time.sleep(0.001)
        return False
    
    def _press_key(self, key, delay=None):
        """키 누르기 (딜레이 조절 가능)"""
        d = delay if delay is not None else self._delay
        self.keyboard.press(key)
        self.keyboard.release(key)
        if d > 0:
            time.sleep(d)
    
    def _type_with_shift(self, key, times: int = 1):
        """Shift를 누른 상태에서 키를 여러 번 입력 (최적화)"""
        if times <= 0:
            return
            
        with self.keyboard.pressed(Key.shift):
            for _ in range(times):
                self.keyboard.press(key)
                self.keyboard.release(key)
        
        time.sleep(self._delay)
    
    
    def select_text(self, length: int) -> str:
        """
        커서 왼쪽의 텍스트를 선택하고 클립보드로 복사
        """
        try:
            original_clipboard = pyperclip.paste()
        except:
            original_clipboard = ''
        
        # 클립보드 비우기 (복사 성공 여부 확인용)
        try:
            pyperclip.copy('')
        except:
            pass
        
        # Shift + Left로 텍스트 선택
        # 윈도우 10 등에서 키 입력 씹힘 방지를 위해 약간 딜레이 추가
        self._type_with_shift(Key.left, length)
        time.sleep(0.05) 
        
        # 선택된 텍스트 복사 (Ctrl + C)
        with self.keyboard.pressed(Key.ctrl):
            self._press_key('c', delay=0.01)
        
        # 클립보드에 데이터가 들어올 때까지 대기 (최대 0.5초)
        selected_text = ''
        for _ in range(10):  # 0.05 * 10 = 0.5초
            time.sleep(0.05)
            try:
                txt = pyperclip.paste()
                if txt:  # 빈 문자열이 아니면 성공으로 간주
                    selected_text = txt
                    break
            except:
                pass
        
        return selected_text, original_clipboard
    
    def replace_selected_text(self, new_text: str):
        """선택된 텍스트를 새 텍스트로 교체"""
        self._press_key(Key.backspace, delay=0.02)
        
        try:
            pyperclip.copy(new_text)
            # 복사 후 붙여넣기 준비 시간
            time.sleep(0.05)
            with self.keyboard.pressed(Key.ctrl):
                self._press_key('v', delay=0.02)
        except:
            self.keyboard.type(new_text)
        
        time.sleep(0.1)
    
    def direct_delete_and_paste(self, length: int, new_text: str):
        """선택 과정 없이 즉시 지우고 붙여넣기"""
        for _ in range(length):
            self.keyboard.press(Key.backspace)
            self.keyboard.release(Key.backspace)
            time.sleep(0.005) # 백스페이스 간 안전 딜레이
            
        try:
            pyperclip.copy(new_text)
            if self._wait_for_clipboard(new_text, timeout=0.5):
                with self.keyboard.pressed(Key.ctrl):
                    self._press_key('v', delay=0.02)
            else:
                # 실패 시 재시도
                time.sleep(0.2)
                pyperclip.copy(new_text)
                with self.keyboard.pressed(Key.ctrl):
                    self._press_key('v', delay=0.05)
        except:
            self.keyboard.type(new_text)

        # Race Condition 방지 (안정성 확보) - 윈도우 10 등 느린 환경 고려하여 증가
        time.sleep(0.3)

    def cancel_selection(self):
        """선택 취소 (커서를 오른쪽으로 이동)"""
        self._press_key(Key.right, delay=0.01)
    
    def restore_clipboard(self, original_content: str):
        """클립보드 원래 내용 복구"""
        if original_content is None:
            return
            
        try:
            pyperclip.copy(original_content)
        except:
            pass


def _get_diff_suffix_length(text1: str, text2: str) -> int:
    """두 문자열의 뒤에서부터 비교하여 달라지는 지점까지의 길이 반환"""
    len1, len2 = len(text1), len(text2)
    min_len = min(len1, len2)
    
    for i in range(1, min_len + 1):
        if text1[-i] != text2[-i]:
            return i
            
    return min_len

def verify_and_correct(buffer: list, converter_func) -> bool:
    """Smart Pivot Peek 기반 보정 로직"""
    if not buffer:
        return False
    
    handler = ClipboardHandler()
    buffer_text = ''.join(buffer)
    converted_text = converter_func(buffer_text)
    
    if not converted_text or converted_text == buffer_text:
        return False

    # Smart Peek 길이 계산
    peek_length = _get_diff_suffix_length(buffer_text, converted_text)
    
    # 최소 길이 선택
    selected_text, original_clipboard = handler.select_text(peek_length)
    
    # 판단 로직
    if selected_text == converted_text[-peek_length:]:
        # 이미 한글임 (변환됨)
        handler.cancel_selection()
        handler.restore_clipboard(original_clipboard)
        return False
        
    is_english_typo = (selected_text == buffer_text[-peek_length:])
    
    if not is_english_typo:
        handler.cancel_selection()
        handler.restore_clipboard(original_clipboard)
        return False

    # 수정 실행
    handler.cancel_selection()
    handler.direct_delete_and_paste(len(buffer_text), converted_text)
    handler.restore_clipboard(original_clipboard)
    return True
