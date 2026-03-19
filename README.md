# HWPX Parser

hwpx 파일을 파싱해서 JSON으로 변환하는 도구입니다.
문서 내용을 text, table, image, equation, caption 타입으로 구분해서 구조화된 JSON으로 뽑아줍니다.

## 사용환경

- Python 3.9 이상
- 의존 라이브러리: beautifulsoup4, lxml, numpy, xmltodict

## 설치

```bash
pip install -r 2024_hwpx_parser/requirement.txt
```

## 사용방법

### CLI로 실행

```bash
python 2024_hwpx_parser/hwpx_parser/hwpx_to_json.py 문서파일.hwpx
```

### 코드에서 사용

```python
from hwpx_parser.parser import print_xml

px = print_xml()
px.parser("입력파일.hwpx", "결과저장경로/")
```

## 출력 예시

```json
[
    {
        "type": "text",
        "content": [["문서 제목입니다"]]
    },
    {
        "type": "table",
        "content": [
            [["보도시점"], ["2024. 1. 12.(금)"]],
            [["배포"], ["2024. 1. 12.(금)"]]
        ]
    },
    {
        "type": "image",
        "content": "zip_file/BinData/image1.jpg"
    }
]
```

## 프로젝트 구조

```
├── 2024_hwpx_parser/          # 메인 파서 패키지
│   ├── hwpx_parser/
│   │   ├── parser.py          # 핵심 파싱 로직
│   │   ├── hwpx_to_json.py    # CLI 진입점
│   │   └── hwp_to_hwpx_converter.py  # hwp → hwpx 변환 (win32 필요)
│   ├── setup.py
│   └── requirement.txt
├── hwpx/                      # 이전 버전 파서 및 유틸리티
│   ├── odt_to_hwpx.py
│   └── chang.py
└── test_ui.py                 # 테스트용 GUI
```

## 참고

- hwpx는 한컴오피스 한글의 XML 기반 문서 포맷으로, 내부적으로 ZIP 압축 구조입니다.
- `hwp_to_hwpx_converter.py`는 Windows 환경에서 한컴오피스가 설치되어 있어야 동작합니다.
