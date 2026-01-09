import ctypes
import ctypes.wintypes
import time

def get_ime_mode():
    try:
        # Get foreground window
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return "No Window"
            
        # Get thread of foreground window
        thread_id = ctypes.windll.user32.GetWindowThreadProcessId(hwnd, None)
        
        # Get focused window using GUIThreadInfo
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
        success = ctypes.windll.user32.GetGUIThreadInfo(thread_id, ctypes.byref(gui_info))
        
        # If valid constrained window, use it; otherwise fallback to foreground
        target_hwnd = gui_info.hwndFocus if success and gui_info.hwndFocus else hwnd
        
        # Get Default IME Window
        imm = ctypes.windll.imm32.ImmGetContext(target_hwnd)
        if not imm:
            # Sometimes we need to use the default context?
            return "No IMM Context"

        conversion = ctypes.wintypes.DWORD()
        sentence = ctypes.wintypes.DWORD()
        
        # Get Conversion Status
        if ctypes.windll.imm32.ImmGetConversionStatus(imm, ctypes.byref(conversion), ctypes.byref(sentence)):
            is_native = conversion.value & 0x0001
            ctypes.windll.imm32.ImmReleaseContext(target_hwnd, imm)
            return "한글" if is_native else "English"
        else:
            ctypes.windll.imm32.ImmReleaseContext(target_hwnd, imm)
            return "Failed to Get Status"
            
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    print("=== IME Mode Tester ===")
    print("Move focus to Notepad/Browser/etc and toggle Han/Eng key.")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            mode = get_ime_mode()
            print(f"Current Mode: {mode}", end='\r')
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nStopped.")
