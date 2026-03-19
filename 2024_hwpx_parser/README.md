# Manual
<div style="page-break-after: always;"></div>

## 목차
- 1.목적
- 2.사용환경
- 3.사용방법
- 4.실행결과

## 1. 목적
hwpx의 내용을 json 파일로 얻을 수 있다. text, table, image 로 내용을 나눈다.

## 2. 사용환경
```
python 3.9.10
numpy 2.0.2
beautifulsoup4 4.12.3

```

## 3. 사용방법
```
>>> hwpx_parser.py <파일 이름.hwpx>
```
```
>>> 
>>> px = print_xml()
>>> px.parser("hwpx 경로", "저장할 경로")
```

## 4. 실행결과


```
    {
        "type": "table",
        "content": [
            [
                [
                    {
                        "type": "image",
                        "content": "/Users/iyena/Documents/leeyena/hwpx/zip_file/BinData/image1"
                    }
                ],
                [
                    "보도자료"
                ],
                [
                    {
                        "type": "image",
                        "content": "/Users/iyena/Documents/leeyena/hwpx/zip_file/BinData/image2"
                    }
                ]
            ]
        ]
    },
    {
        "type": "table",
        "content": [
            [
                [
                    "보도시점"
                ],
                [
                    "2024. 1. 12.(금)"
                ],
                [
                    "배포"
                ],
                [
                    "2024. 1. 12.(금)"
                ]
            ]
        ]
    },
    {
        "type": "text",
        "content": [
            [
                "[2024년 법무부 정책 돋보기]"
            ]
        ]
    },
```

## 5. 라이브러리 설치
해당 라이브러리를 설치하기 위해서 아래와 동일하게 명령어 라인에서 입력하여 다운로드 받을 때, 사용자의 2가지 정보가 필요합니다. 'modi.changwon.ac.kr' 내 사용하는 사용자의 ID와 PW를 입력해주어야만 다운로드가 가능합니다.
```
$ pip install git+https://modi.changwon.ac.kr/air_cwnu/2024_hwpx_parser
