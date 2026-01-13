"""
시스템 트레이 아이콘 모듈

시스템 트레이에 아이콘을 표시하고 메뉴를 제공합니다.
"""

import sys
import pystray
from PIL import Image, ImageDraw
from typing import Callable, Optional
import threading

# 시작 프로그램 관리
try:
    from startup_manager import is_registered, toggle_startup
    STARTUP_AVAILABLE = True
except ImportError:
    STARTUP_AVAILABLE = False


def create_icon_image(color: str = 'green', size: int = 64) -> Image.Image:
    """
    트레이 아이콘 이미지 생성
    
    Args:
        color: 아이콘 색상 ('green' = 활성, 'gray' = 비활성)
        size: 이미지 크기
    
    Returns:
        PIL Image 객체
    """
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # 배경 원
    if color == 'green':
        fill_color = (76, 175, 80, 255)  # Material Green
    else:
        fill_color = (158, 158, 158, 255)  # Gray
    
    draw.ellipse([4, 4, size-4, size-4], fill=fill_color)
    
    # 한/영 텍스트
    text = "한"
    try:
        from PIL import ImageFont
        # 시스템 폰트 사용 시도
        font = ImageFont.truetype("malgun.ttf", size // 2)
    except:
        font = None
    
    # 텍스트 중앙 정렬
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) // 2
        y = (size - text_height) // 2 - bbox[1]
        draw.text((x, y), text, fill='white', font=font)
    else:
        draw.text((size // 4, size // 4), text, fill='white')
    
    return image


class TrayIcon:
    """시스템 트레이 아이콘"""
    
    def __init__(
        self,
        on_toggle: Optional[Callable[[bool], None]] = None,
        on_quit: Optional[Callable[[], None]] = None
    ):
        """
        Args:
            on_toggle: 활성화/비활성화 토글 시 호출될 콜백 (새 상태를 인자로 받음)
            on_quit: 종료 시 호출될 콜백
        """
        self.on_toggle = on_toggle
        self.on_quit = on_quit
        self.enabled = True
        self._icon = None
        self._thread = None
    
    def _create_menu(self) -> pystray.Menu:
        """트레이 메뉴 생성"""
        menu_items = [
            pystray.MenuItem(
                lambda text: "✓ 활성화됨" if self.enabled else "비활성화됨",
                self._on_toggle_click,
                default=True
            ),
            pystray.Menu.SEPARATOR,
        ]
        
        # 시작 프로그램 옵션 (빌드된 exe에서만 표시)
        if STARTUP_AVAILABLE and getattr(sys, 'frozen', False):
            menu_items.append(
                pystray.MenuItem(
                    lambda text: "✓ 시작 프로그램" if is_registered() else "시작 프로그램",
                    self._on_startup_click
                )
            )
            menu_items.append(pystray.Menu.SEPARATOR)
        
        menu_items.append(pystray.MenuItem("종료", self._on_quit_click))
        
        return pystray.Menu(*menu_items)
    
    def _on_startup_click(self, icon, item):
        """시작 프로그램 등록/해제 토글"""
        if STARTUP_AVAILABLE:
            new_state, msg = toggle_startup()
            print(msg)
    
    def _on_toggle_click(self, icon, item):
        """활성화/비활성화 토글"""
        self.enabled = not self.enabled
        
        # 아이콘 색상 변경
        color = 'green' if self.enabled else 'gray'
        icon.icon = create_icon_image(color)
        
        # 콜백 호출
        if self.on_toggle:
            self.on_toggle(self.enabled)
    
    def _on_quit_click(self, icon, item):
        """종료"""
        icon.stop()
        if self.on_quit:
            self.on_quit()
    
    def run(self, blocking: bool = True):
        """
        트레이 아이콘 실행
        
        Args:
            blocking: True면 블로킹 모드로 실행
        """
        self._icon = pystray.Icon(
            name="HanEngFixer",
            icon=create_icon_image('green'),
            title="한영 오타 수정기 (활성화됨)",
            menu=self._create_menu()
        )
        
        if blocking:
            self._icon.run()
        else:
            self._thread = threading.Thread(target=self._icon.run, daemon=True)
            self._thread.start()
    
    def stop(self):
        """트레이 아이콘 중지"""
        if self._icon:
            self._icon.stop()
    
    def update_status(self, enabled: bool):
        """상태 업데이트"""
        self.enabled = enabled
        if self._icon:
            color = 'green' if enabled else 'gray'
            status = "활성화됨" if enabled else "비활성화됨"
            self._icon.icon = create_icon_image(color)
            self._icon.title = f"한영 오타 수정기 ({status})"


