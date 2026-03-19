import win32com.client as win32

FILE_PATH = "/Users/iyena/2024_hwpx_parser/hwpx_parser/K2_E2H9999_K2전차 보호대 체결류 개선 외_기술변경제안서_양식변경.hwp"

hwp = win32.gencache.EnsureDispatch("hwpframe.hwpobject")  # 한/글 실행
# hwp.XHwpWindows.Item(0).Visible = True  # 백그라운드 작업
hwp.RegisterModule("FilePathCheckDLL", "FilePathCheckerModule")  # 보안팝업 자동클릭
hwp.Open(FILE_PATH)  # 문서 불러오기
hwp.SaveAs(hwp.Path+"x", "HWPX")  # hwpx로 저장(두 번째 파라미터가 포맷)
hwp.Quit()  # 한/글 종료
