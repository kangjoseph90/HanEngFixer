"""
키보드 후킹 및 버퍼 관리 모듈

사용자의 키 입력을 감시하고 버퍼에 저장합니다.
마우스 클릭, 방향키 등 커서 이동 시 버퍼를 초기화합니다.
"""

from pynput import keyboard, mouse
from typing import Callable, Optional
import threading


class KeyboardBuffer:
    """키보드 입력 버퍼 관리자"""
    
    # 버퍼를 초기화해야 하는 키들 (커서 이동/특수 동작)
    RESET_KEYS = {
        keyboard.Key.up, keyboard.Key.down, keyboard.Key.left, keyboard.Key.right,
        keyboard.Key.home, keyboard.Key.end, keyboard.Key.page_up, keyboard.Key.page_down,
        keyboard.Key.enter, keyboard.Key.tab, keyboard.Key.esc,
        keyboard.Key.delete,
    }
    
    # 무시할 modifier 키들
    MODIFIER_KEYS = {
        keyboard.Key.shift, keyboard.Key.shift_r, keyboard.Key.shift_l,
        keyboard.Key.ctrl, keyboard.Key.ctrl_r, keyboard.Key.ctrl_l,
        keyboard.Key.alt, keyboard.Key.alt_r, keyboard.Key.alt_l,
        keyboard.Key.cmd, keyboard.Key.cmd_r, keyboard.Key.cmd_l,
    }
    
    def __init__(self, on_trigger: Optional[Callable] = None):
        """
        Args:
            on_trigger: 한/영 키가 눌렸을 때 호출될 콜백 함수
                        인자로 현재 버퍼 내용(list)을 전달받음
        """
        self.buffer = []
        self.on_trigger = on_trigger
        self._ctrl_pressed = False
        self._shift_pressed = False
        self._pending_reset = False  # 한영키 눌림 후 다음 키에서 초기화할지 여부
        self._lock = threading.Lock()
        
        # 리스너
        self._keyboard_listener = None
        self._mouse_listener = None
        self._running = False
    
    def reset(self, reason: str = "Unknown"):
        """버퍼 초기화"""
        with self._lock:
            # 실사용 시에는 로그를 끔
            # if self.buffer:
            #     print(f"[Buffer Reset] Reason: {reason} | Content: '{''.join(self.buffer)}'")
            self.buffer = []
    
    def get_buffer(self) -> list:
        """현재 버퍼 복사본 반환"""
        with self._lock:
            return self.buffer.copy()
    
    def get_buffer_string(self) -> str:
        """버퍼 내용을 문자열로 반환"""
        with self._lock:
            return ''.join(self.buffer)
    
    def _on_key_press(self, key):
        """키 눌림 이벤트 핸들러"""
        try:
            # Shift 상태 추적
            if key in (keyboard.Key.shift, keyboard.Key.shift_r, keyboard.Key.shift_l):
                self._shift_pressed = True
                return

            # Ctrl 상태 추적
            if key in (keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                self._ctrl_pressed = True
                return
            
            # Ctrl 조합 시 버퍼 초기화 (복사/붙여넣기 등)
            if self._ctrl_pressed:
                self._pending_reset = False
                self.reset("Ctrl Combination")
                return
            
            # 버퍼 초기화가 필요한 키
            if key in self.RESET_KEYS:
                self._pending_reset = False
                self.reset("Special Key")
                return
            
            # Modifier 키는 무시
            if key in self.MODIFIER_KEYS:
                return
            
            # 한/영 키 감지 (Shift가 눌린 상태에서만 트리거)
            if hasattr(key, 'vk') and key.vk in (21, 25):
                if self._shift_pressed:
                    # Shift+한영키 = 변환: pending 취소하고 변환 진행
                    self._pending_reset = False
                    self._trigger_conversion()
                else:
                    # Shift 없이 한영키만 누르면 pending reset 설정
                    # (다음 키 입력 시 버퍼 초기화)
                    self._pending_reset = True
                return
            
            # Alt Gr 감지
            if key == keyboard.Key.alt_gr:
                if self._shift_pressed:
                    self._pending_reset = False
                    self._trigger_conversion()
                else:
                    self._pending_reset = True
                return
            
            # --- 아래부터는 실제 입력을 처리하는 키들 ---
            # pending_reset이 설정되어 있으면 먼저 버퍼 초기화
            if self._pending_reset:
                self._pending_reset = False
                self.reset("HanEng Toggle (Delayed)")
            
            # Backspace 처리
            if key == keyboard.Key.backspace:
                with self._lock:
                    if self.buffer:
                        self.buffer.pop()
                return
            
            # Space 처리
            if key == keyboard.Key.space:
                with self._lock:
                    self.buffer.append(' ')
                return
            
            # 일반 문자 키
            if hasattr(key, 'char') and key.char:
                with self._lock:
                    self.buffer.append(key.char)
                    
        except Exception as e:
            pass
    
    def _on_key_release(self, key):
        """키 뗌 이벤트 핸들러"""
        if key in (keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
            self._ctrl_pressed = False
        if key in (keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r):
            self._shift_pressed = False
    
    def _on_click(self, x, y, button, pressed):
        """마우스 클릭 이벤트 핸들러"""
        if pressed:
            self._pending_reset = False
            self.reset("Mouse Click")
    
    def _trigger_conversion(self):
        """변환 트리거 (Shift + 한/영 키)"""
        if self.on_trigger and self.buffer:
            buffer_copy = self.get_buffer()
            # 변환 후 버퍼 초기화
            self.reset("Conversion Trigger")
            self.on_trigger(buffer_copy)
    
    def start(self):
        """리스너 시작"""
        if self._running:
            return
        
        self._running = True
        self._keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self._keyboard_listener.start()
        
        self._mouse_listener = mouse.Listener(
            on_click=self._on_click
        )
        self._mouse_listener.start()
    
    def stop(self):
        """리스너 중지"""
        self._running = False
        if self._keyboard_listener:
            self._keyboard_listener.stop()
            self._keyboard_listener = None
        if self._mouse_listener:
            self._mouse_listener.stop()
            self._mouse_listener = None
    
    def join(self):
        """리스너 종료까지 대기"""
        if self._keyboard_listener:
            self._keyboard_listener.join()
