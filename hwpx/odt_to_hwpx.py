import json
import os
import time
import pyautogui
import subprocess
from odf.opendocument import OpenDocumentText
from odf.text import P
import uno

def modify_odt(input_file, output_file):
    # LibreOffice와 연결 설정
    local_context = uno.getComponentContext()
    resolver = local_context.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local_context
    )
    context = resolver.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext")
    desktop = context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", context)

    # ODT 파일 열기
    file_url = uno.systemPathToFileUrl(input_file)
    document = desktop.loadComponentFromURL(file_url, "_blank", 0, ())

    # 수정 작업 수행 (필요 시 추가)

    # 저장
    output_url = uno.systemPathToFileUrl(output_file)
    document.storeToURL(output_url, ())
    document.close(True)

# ODT 파일 경로 설정
modify_odt("/path/to/input.odt", "/path/to/output.odt")


# JSON 데이터를 ODT로 변환
def json_to_odt(json_data, odt_path):
    odt = OpenDocumentText()
    for key, value in json_data.items():
        paragraph = P(text=f"{key}: {value}")
        odt.text.addElement(paragraph)
    odt.save(odt_path)
    print(f"ODT 파일이 생성되었습니다: {odt_path}")

# pyautogui로 한컴오피스를 제어하여 ODT → HWPX 변환
def odt_to_hwpx_with_gui(odt_path, hwpx_path):
    hwpx_path = "/Applications/Hancom Office HWP.app"
        # ODT 파일 열기 (Mac/Linux 환경에서 subprocess 사용)
    try:
        subprocess.call(["open", "-a", hwpx_path])
        time.sleep(5)  # HWPX가 열릴 시간을 충분히 기다림

        # Pyautogui로 HWPX에 ODT 파일 열기 자동화
        pyautogui.click(x=100, y=100)
        pyautogui.hotkey("command", "o")  # "파일 열기" 단축키 (Mac 기준)
        time.sleep(1)

        # 파일 열기 창에서 경로 입력
        pyautogui.write(odt_path)  # ODT 파일 경로 입력
        time.sleep(1)
        pyautogui.press("enter")  # 열기

        time.sleep(5)  # 파일이 열리는 시간을 기다림

        # 저장 (HWPX로 변환 후 저장)
        pyautogui.hotkey("command", "s")
        time.sleep(1)
        print(f"HWPX 파일이 저장되었습니다.")
        '''
        # HWPX 프로그램으로 파일 열기
        subprocess.call(["open", "-a", hwpx_path,odt_path])
   

        time.sleep(3)  # 한컴오피스가 열릴 시간을 기다림
        # 파일 메뉴 클릭
        pyautogui.hotkey('command', 'shift','s')  
        time.sleep(1)

        # HWPX 형식 선택
        pyautogui.press('tab', presses=3)  # 파일 형식 드롭다운으로 이동
        pyautogui.press('down', presses=5)  # HWPX 형식 선택 (필요 시 조정)
        pyautogui.press('enter')
        time.sleep(1)
        
        # 저장 경로 지정 및 저장
        pyautogui.typewrite(hwpx_path)  # 파일 이름 입력
        pyautogui.press('enter')  # 저장 버튼 클릭
        time.sleep(3)
        
        # 한컴오피스 닫기
        pyautogui.hotkey('alt', 'f4')
        if os.path.exists(hwpx_path):
            print(f"HWPX 파일이 성공적으로 생성되었습니다: {hwpx_path}")
        else:
            print(f"HWPX 파일 생성 실패: {hwpx_path} 경로에 파일이 없습니다.")
        '''
    except Exception as e:
        print(f"GUI 자동화 중 오류 발생: {e}")
        

# JSON 데이터
sample_json = {
    "title": "HWPX 자동화 변환",
    "author": "Yena Lee",
    "content": "JSON 데이터를 ODT로, ODT를 HWPX로 GUI를 통해 자동 변환하는 테스트입니다.",
    "date": "2025-02-12"
}

# 파일 경로
odt_file = os.path.abspath("output.odt")
hwpx_file = os.path.abspath("output.hwpx")

# JSON → ODT → HWPX 실행
json_to_odt(sample_json, odt_file)
odt_to_hwpx_with_gui(odt_file, hwpx_file)

