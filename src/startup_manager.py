"""
윈도우 시작 프로그램 관리 모듈

레지스트리를 통해 Windows 시작 시 자동 실행을 관리합니다.
"""

import sys
import os
import winreg
from typing import Tuple

# 레지스트리 경로
REGISTRY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "HanEngFixer"


def get_exe_path() -> str:
    """
    현재 실행 파일 또는 스크립트 경로 반환
    
    PyInstaller로 빌드된 경우 exe 경로,
    Python으로 실행된 경우 main.py 경로 반환
    """
    if getattr(sys, 'frozen', False):
        # PyInstaller로 빌드된 실행 파일
        return sys.executable
    else:
        # Python 스크립트로 실행
        return os.path.abspath(__file__)


def is_registered() -> bool:
    """
    시작 프로그램에 등록되어 있는지 확인
    
    Returns:
        등록되어 있으면 True
    """
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            REGISTRY_PATH,
            0,
            winreg.KEY_READ
        )
        try:
            value, _ = winreg.QueryValueEx(key, APP_NAME)
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            winreg.CloseKey(key)
            return False
    except Exception:
        return False


def register_startup() -> Tuple[bool, str]:
    """
    시작 프로그램에 등록
    
    Returns:
        (성공 여부, 메시지) 튜플
    """
    try:
        exe_path = get_exe_path()
        
        # Python 스크립트로 실행 중인 경우 경고
        if not getattr(sys, 'frozen', False):
            return False, "빌드된 실행 파일로 실행할 때만 시작 프로그램 등록이 가능합니다."
        
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            REGISTRY_PATH,
            0,
            winreg.KEY_WRITE
        )
        
        # 실행 경로를 값으로 등록
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
        winreg.CloseKey(key)
        
        return True, f"시작 프로그램에 등록되었습니다: {exe_path}"
    
    except PermissionError:
        return False, "레지스트리 접근 권한이 없습니다."
    except Exception as e:
        return False, f"등록 실패: {e}"


def unregister_startup() -> Tuple[bool, str]:
    """
    시작 프로그램에서 제거
    
    Returns:
        (성공 여부, 메시지) 튜플
    """
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            REGISTRY_PATH,
            0,
            winreg.KEY_WRITE
        )
        
        try:
            winreg.DeleteValue(key, APP_NAME)
            winreg.CloseKey(key)
            return True, "시작 프로그램에서 제거되었습니다."
        except FileNotFoundError:
            winreg.CloseKey(key)
            return False, "시작 프로그램에 등록되어 있지 않습니다."
    
    except PermissionError:
        return False, "레지스트리 접근 권한이 없습니다."
    except Exception as e:
        return False, f"제거 실패: {e}"


def toggle_startup() -> Tuple[bool, str]:
    """
    시작 프로그램 등록 상태 토글
    
    Returns:
        (새 등록 상태, 메시지) 튜플
    """
    if is_registered():
        success, msg = unregister_startup()
        return (False if success else True), msg
    else:
        success, msg = register_startup()
        return (True if success else False), msg
