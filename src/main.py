"""
HanEngFixer - 한영 오타 자동 수정기

한/영 키를 눌렀을 때 이전 타이핑이 한영 실수인 경우 자동으로 수정합니다.
"""

import sys
import os

# 모듈 경로 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from converter import eng_to_kor
from keyboard_hook import KeyboardBuffer
from clipboard_handler import verify_and_correct
from tray_icon import TrayIcon
from detector import IntelligentDetector


class HanEngFixer:
    """한영 오타 자동 수정기 메인 클래스"""
    
    def __init__(self):
        self.enabled = True
        
        # 데이터 파일 경로 설정
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        eng_dict_path = os.path.join(base_dir, 'data', 'english_common.txt')
        
        # 지능형 판단 엔진
        self.detector = IntelligentDetector(english_dict_path=eng_dict_path)
        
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
        
        # 1. 영타 -> 한글 변환 (메모리 내에서 먼저 수행)
        converted_kor = eng_to_kor(buffer_text)
        
        # 2. 지능형 판단: 변환할 가치가 있는가?
        if self.detector.should_convert(buffer_text, converted_kor):
            try:
                # 3. 실제 화면 수정 실행
                verify_and_correct(buffer_content, eng_to_kor)
            except Exception as e:
                print(f"변환 오류: {e}")
        else:
            print(f"변환 생략 (판단 결과: 영어 혹은 무효한 구조) - '{buffer_text}'")

    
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
        print("  2. 한/영 키를 누르면 자동으로 한글로 변환됩니다 (예: 안녕)")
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
