# HanEngFixer - 한영 오타 자동 수정기

한/영 키를 눌렀을 때 이전 타이핑이 한영 실수인 경우 자동으로 수정해주는 프로그램

## Requirements

-   Python 3.8+
-   Windows OS

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python src/main.py
```

프로그램이 시스템 트레이에서 실행됩니다. 한/영 키를 누르면 직전에 입력한 영타가 한글로 자동 변환됩니다.

## Features

-   영타 → 한글 자동 변환 (예: `dkssud` → `안녕`)
-   버퍼+클립보드 하이브리드 검증으로 안전한 수정
-   마우스 클릭, 방향키 등 커서 이동 시 자동 버퍼 초기화
-   클립보드 자동 복구 (사용자가 복사해둔 내용 보존)

## License

MIT License
