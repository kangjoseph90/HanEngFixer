import ctypes
import ctypes.wintypes

def get_ime_state():
    """
    Windows IME 상태를 확인합니다.
    0: 영어 (Alphanumeric)
    1: 한글 (Native)
    """
    try:
        # Get foreground window
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return -1
            
        # Get thread of foreground window
        thread_id = ctypes.windll.user32.GetWindowThreadProcessId(hwnd, None)
        
        # Get GUI thread info to find focused window within thread
        class GUITHREADINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", ctypes.wintypes.DWORD),
                ("flags", ctypes.wintypes.DWORD),
                ("hwndActive", ctypes.wintypes.HWND),
                ("hwndFocus", ctypes.wintypes.HWND),
                ("hwndCapture", ctypes.wintypes.HWND),
                ("hwndMenuOwner", ctypes.wintypes.HWND),
                ("hwndMoveSize", ctypes.wintypes.HWND),
                ("hwndCaret", ctypes.wintypes.HWND),
                ("rcCaret", ctypes.wintypes.RECT)
            ]
            
        gui_info = GUITHREADINFO()
        gui_info.cbSize = ctypes.sizeof(GUITHREADINFO)
        ctypes.windll.user32.GetGUIThreadInfo(thread_id, ctypes.byref(gui_info))
        
        target_hwnd = gui_info.hwndFocus if gui_info.hwndFocus else hwnd
        
        # Check IME status
        imm = ctypes.windll.imm32.ImmGetContext(target_hwnd)
        if not imm:
            return -1
            
        conversion = ctypes.wintypes.DWORD()
        sentence = ctypes.wintypes.DWORD()
        ctypes.windll.imm32.ImmGetConversionStatus(imm, ctypes.byref(conversion), ctypes.byref(sentence))
        ctypes.windll.imm32.ImmReleaseContext(target_hwnd, imm)
        
        # IME_CMODE_NATIVE = 0x0001
        return 1 if (conversion.value & 0x0001) else 0
    except Exception as e:
        print(f"IME check error: {e}")
        return -1

if __name__ == "__main__":
    import time
    print("3초 후 현재 IME 상태를 확인합니다. (메모장 등을 클릭해두세요)")
    time.sleep(3)
    state = get_ime_state()
    if state == 1:
        print("현재 상태: 한글")
    elif state == 0:
        print("현재 상태: 영어")
    else:
        print("상태 확인 불가")
