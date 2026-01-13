"""
HanEngFixer - 한영 오타 자동 수정기

한/영 키를 눌렀을 때 이전 타이핑이 한영 실수인 경우 자동으로 수정합니다.
"""

import sys
import os

# 모듈 경로 추가 (src 폴더를 path에 추가하여 내부 모듈 참조 가능하게 함)
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)
if getattr(sys, 'frozen', False):
    # PyInstaller bundle path
    bundle_dir = sys._MEIPASS
    if bundle_dir not in sys.path:
        sys.path.insert(0, bundle_dir)

from converter import eng_to_kor
from keyboard_hook import KeyboardBuffer
from clipboard_handler import verify_and_correct
from tray_icon import TrayIcon


class HanEngFixer:
    """한영 오타 자동 수정기 메인 클래스"""
    
    def __init__(self):
        self.enabled = True
        
        # 키보드 버퍼 (한/영 키 눌림 시 콜백 등록)
        self.buffer = KeyboardBuffer(on_trigger=self._on_trigger)
        
        # 시스템 트레이
        self.tray = TrayIcon(
            on_toggle=self._on_toggle,
            on_quit=self._on_quit
        )
    
    def _on_trigger(self, buffer_content: list):
        """한/영 키 눌림 시 호출"""
        if not self.enabled:
            return
        
        if not buffer_content:
            return
            
        buffer_text = ''.join(buffer_content)
        if not buffer_text:
            return
        
        # 1. 스마트 단어별 변환 (강제 변환 모드)
        # Shift + 한영키 Trigger이므로 사용자의 명시적 요청임 -> 무조건 변환 시도
        import re
        
        # 정규식으로 공백 포함 토큰 분리
        tokens = re.split(r'(\s+)', buffer_text)
        converted_tokens = []
        
        has_change = False
        
        for token in tokens:
            if not token.strip():
                converted_tokens.append(token)
                continue
                
            # 무조건적인 변환 시도
            word_converted = eng_to_kor(token)
            
            # 변환 결과가 다르면 적용 (검증 로직 생략)
            if word_converted != token:
                converted_tokens.append(word_converted)
                has_change = True
            else:
                converted_tokens.append(token)
                
        final_converted_text = ''.join(converted_tokens)
        
        if has_change:
            try:
                # 3. 실제 화면 수정 실행
                print(f"강제 변환 실행: '{buffer_text}' -> '{final_converted_text}'")
                verify_and_correct(buffer_content, lambda _: final_converted_text)
            except Exception as e:
                print(f"변환 오류: {e}")
        else:
            print(f"변환 대상 없음 - '{buffer_text}'")

    
    def _on_toggle(self, enabled: bool):
        """활성화/비활성화 토글"""
        self.enabled = enabled
        if enabled:
            print("한영 오타 수정기 활성화됨")
        else:
            print("한영 오타 수정기 비활성화됨")
    
    def _on_quit(self):
        """종료"""
        print("한영 오타 수정기 종료")
        self.buffer.stop()
    
    def run(self):
        """프로그램 실행"""
        print("=" * 50)
        print("한영 오타 자동 수정기 (HanEngFixer)")
        print("=" * 50)
        print()
        print("사용법:")
        print("  1. 영문 모드에서 한글을 타이핑합니다 (예: dkssud)")
        print("  2. Shift + 한/영 키를 누르면 자동으로 한글로 변환됩니다 (예: 안녕)")
        print()
        print("시스템 트레이에서 활성화/비활성화 또는 종료할 수 있습니다.")
        print()
        
        # 키보드 리스너 시작
        self.buffer.start()
        
        # 시스템 트레이 실행 (블로킹)
        try:
            self.tray.run(blocking=True)
        except KeyboardInterrupt:
            pass
        finally:
            self.buffer.stop()


def main():
    """메인 함수"""
    fixer = HanEngFixer()
    fixer.run()


if __name__ == '__main__':
    main()
