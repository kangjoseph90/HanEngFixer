import ctypes

def get_keyboard_layout():
    """
    현재 포그라운드 창의 키보드 레이아웃(언어)을 확인합니다.
    0x0412: 한국어
    0x0409: 영어 (미국)
    """
    try:
        # Get foreground window
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return -1
            
        # Get thread ID of the foreground window
        thread_id = ctypes.windll.user32.GetWindowThreadProcessId(hwnd, None)
        
        # Get keyboard layout
        # Note: GetKeyboardLayout returns an HKL (Handle to a Keyboard Layout)
        # where the low word is the Language ID.
        hkl = ctypes.windll.user32.GetKeyboardLayout(thread_id)
        lang_id = hkl & 0xFFFF
        
        return lang_id
    except Exception as e:
        print(f"Keyboard layout check error: {e}")
        return -1

if __name__ == "__main__":
    import time
    print("3초 후 키보드 레이아웃을 확인합니다. (메모장 등을 클릭하고 한글/영어 모드를 바꿔보세요)")
    time.sleep(3)
    lang_id = get_keyboard_layout()
    print(f"Language ID: 0x{lang_id:04x}")
    if lang_id == 0x0412:
        print("결과: 한국어 레이아웃")
    elif lang_id == 0x0409:
        print("결과: 영어 레이아웃")
    else:
        print("기타 레이아웃")
