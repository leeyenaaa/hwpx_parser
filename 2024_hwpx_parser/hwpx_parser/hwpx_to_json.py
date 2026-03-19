import xml.etree.ElementTree as ET
import os
import zipfile
from lxml import etree
import numpy as np
import shutil
import json
import xmltodict
from bs4 import BeautifulSoup
from xml.dom.minidom import parseString
from copy import deepcopy
import argparse
import sys


class Parsing :
    def __init__(self):
        self.obj_list = []
        #중복된 문자열을 딕셔너리변수로 초기화
        self.tag_dic = {
            "tr": "hp:tr",
            "cellAddr": "hp:cellAddr",
            "sublist": "hp:subList",
            "tc": "hp:tc",
            "run": "hp:run",
            "t": "hp:t",
            "img": "hc:img",
            "tbl": "hp:tbl",
            "p": "hp:p",
            "pic": "hp:pic",
            "cellSpan": "hp:cellSpan",
            "colAddr": "colAddr",
            "rowAddr": "rowAddr",
            "colSpan": "colSpan",
            "rowSpan": "rowSpan",
            "caption": "hp:caption",
            "equation": "hp:equation",
            "script": "hp:script",
        }
        
        
        
    def hwpx_parser(self):
        # 명령행 인자가 올바르게 전달되었는지 확인
        if len(sys.argv) != 2:
            sys.exit(1)
        input_file = sys.argv[1]
        input_file_path = os.path.abspath(input_file)

        # 입력 파일이 존재하는지 확인
        if not os.path.exists(input_file):
            print(f"파일 {input_file}이(가) 존재하지 않습니다.")
            sys.exit(1)
            
        file_name = os.path.splitext(input_file)[0]
        return input_file_path, file_name

    
        
    def get_xml (self,hwpx_file):
        # .hwpx 파일을 .zip으로 복사하고 압축 해제
        zip_file = hwpx_file.replace(".hwp",".zip")
        print(zip_file)
        print(type(zip_file))
        input()
        shutil.copy(hwpx_file, zip_file) 
        extract_path = os.path.join(os.path.dirname(zip_file),"zip_file")
        with zipfile.ZipFile(zip_file,'r') as zf:
            zf.extractall(extract_path)
        
        # section XML 파일 번호 찾기
        i = 0
        section_num = []
        while True:
            file_name = os.path.join(extract_path,"Contents",f"section{i}.xml")
            if os.path.exists(file_name):
                section_num.append(i)
            else:
                break  
            i += 1 
        # 각 section XML 파일을 처리
        for i in range(section_num[-1]+1):
            xml_file_path = os.path.join(extract_path,"Contents",f"section{i}.xml")
            data_file = open(xml_file_path,'r',encoding='utf-8')
            soup = BeautifulSoup(data_file,"xml")
            self.parsing(soup,extract_path)
        '''
            #xml 원본 파일 텍스트 파일로 출력
            #root = etree.fromstring(xml_content.encode('utf-8'))
            #pretty_xml = etree.tostring(root, pretty_print=True, encoding="utf-8").decode("utf-8")
            pretty_xml = parseString(str(soup)).toprettyxml(indent="    ")
            with open(f"fine01{i}.txt", "w",encoding='utf-8') as file:
                file.write(pretty_xml)
                #file.write(str(soup))
        exit()
        '''
        return True
               
    def table(self,run_p,zip_file_path) :
        # 최대 열 개수를 저장할 변수
        max = 0
        for i in run_p.find_all(self.tag_dic["tr"]):
            for j in i.find_all(self.tag_dic["cellAddr"]) :
                col_ = j.get(self.tag_dic["colAddr"])
                col_ = int(col_)
                if max > col_ :
                    max = max
                else:
                    max = col_                
        # 최대 열 개수를 colnum으로 설정
        colnum = max
        # 행 개수를 rownum으로 설정
        rownum = len(run_p.find_all(self.tag_dic["tr"]))
        make_table = np.empty((int(rownum),colnum+1),dtype=object)
        for i in range(int(rownum)):
            for j in range(colnum+1):
                make_table[i, j] = []  
        make_table = make_table.tolist()
        col = 0
        row = 0

        for tbl in run_p.find_all(self.tag_dic["tbl"],recursive=False):
            # 캡션이 있으면 caption_() 함수 호출
            if tbl.find(self.tag_dic["caption"]):
                self.caption_(tbl)
            for tr in tbl.find_all(self.tag_dic["tr"]) :
                colnum = len(tr.find_all(self.tag_dic["sublist"]))   
                for tc in tr.find_all(self.tag_dic["tc"]):
                    text = ""
                    # 셀의 위치 정보 가져오기
                    for run in tc.find_all(self.tag_dic["run"]):
                        addr = tc.find_all(self.tag_dic["cellAddr"])[-1]
                        col = addr.get(self.tag_dic["colAddr"])
                        row = addr.get(self.tag_dic["rowAddr"])
                        t = run.find(self.tag_dic["t"])
                        
                        # 이미지 처리
                        if run.find_all(self.tag_dic["pic"]) :
                            data = self.image(run,zip_file_path,False)
                            make_table[int(row)][int(col)].append(data)
                                
                        if t == None : 
                            continue
                        else :
                            # 텍스트가 있는 경우 추가
                            if t.text is not None:
                                a = t.text.replace('\n', "")
                                a = a.replace(" ","" )
                                if a  == '' :
                                    continue
                            elif t.text is None:
                                continue 
                            # 하위 표가 있는 경우 재귀적으로 table() 호출
                            if run.find(self.tag_dic["tbl"]) :
                                data = self.table(run,zip_file_path)   
                                make_table[int(row)][int(col)].append(data)

                            # 셀 병합 처리
                            span = tc.find(self.tag_dic["cellSpan"])
                            colSpan = span.get(self.tag_dic["colSpan"])
                            rowSpan = span.get(self.tag_dic["rowSpan"])
                            # 행 병합 시 여러 행에 걸쳐 데이터를 추가
                            if rowSpan != "1" :
                                for i in range(0,int(rowSpan)):
                                    make_table[int(row)+i][int(col)].append(t.text)
                            else :
                                make_table[int(row)][int(col)].append(t.text) 
            # 처리된 tbl 태그 제거
            tbl.decompose() 
        data = {
            "type": "table",
            "content": make_table,
        }
        # 테이블에 포함된 이미지 처리
        if run_p.find_all(self.tag_dic["pic"]):
            for pic in run_p.find_all(self.tag_dic["pic"]):
                data_img = self.image(pic,zip_file_path)
                if data_img != None :
                    self.obj_list.append(data_img)
             

             
        return data
    

    def text(self,run) :
        text_list = []
        text = ''

        for t in run.find_all(self.tag_dic["t"]):   
            if t.text is not None:
                a = t.text.replace('\n', "")
                a = a.replace(" ", "")
                if a == '':  # 빈 문자열인 경우 continue로 다음으로 넘어감
                    continue
            else:
                continue
            text += ''.join(t.stripped_strings)
            t.decompose()
        if text.strip() :
            text_list.append(text)
          
        data = {
            "type": "text",
            "content": text_list
        } 
        
        self.obj_list.append(data)
        
        
    def image(self,pic,zip_file_path,tbl_img=True) :
        
        text = ""
        image_path = ""
        # "img" 태그를 찾고, 이미지 경로를 생성
        # binaryItemIDRef 속성을 복사하여 이미지 파일 이름을 얻음
        for hc in pic.find_all(self.tag_dic["img"]):
            text = deepcopy(hc.get('binaryItemIDRef'))
            Bindata_path = os.path.join(zip_file_path, 'BinData')  
            image_path = os.path.join(Bindata_path,text)
        
        if image_path != "":  
            data = {
                "type": "image",
                "content": image_path
            }
            
            # 상위 run 태그를 parent함수로 찾음
            # run 태그가 존재하고, run 태그 안에 text 태그가 있고, tbl_img가 True이 경우 text 함수호출
            run_tag = pic.find_parent(self.tag_dic["run"])
            if run_tag != None and run_tag.find(self.tag_dic["t"]) and tbl_img :
                self.text(run_tag)
            # XML에서 pic 태그를 제거
            pic.decompose()
            return data
    
    
    #'p' 태그를 기준으로 트리 순환
    #'run' 태그는 'recursive=False' 를 사용하여 현재 'p'의 자식 노드만 탐색
    #'t' 태그를 들고 있지만 부모 노드로부터 'tbl' 태그를 가지지 않는 경우만 텍스트 처리
    def parsing (self,root,zip_file_path) :
        
        for tag_p in root.find_all(self.tag_dic["p"]): 
            for run in tag_p.find_all(self.tag_dic["run"],recursive=False):
                if run.find_all(self.tag_dic["tbl"]): 
                    data = self.table(run,zip_file_path)
                    self.obj_list.append(data)
                elif run.find_all(self.tag_dic["pic"]) :
                    for pic in run.find_all(self.tag_dic["pic"]):
                        data = self.image(pic,zip_file_path)
                        if data != None :
                            self.obj_list.append(data) 
                elif run.find_all(self.tag_dic["t"]):
                    if not run.find_parent(self.tag_dic["tbl"]):
                        self.text(run)   
                        
    
    # 주어진 list를 순회하며 빈 텍스트를 제거, 연속된 text항목 결합 
    def add(self,list):
        result = []
        current_text = []
        for item in list:
            if item["type"] == "text":
                if not item["content"] or item["content"] == [[]]:
                    continue  #빈 content일 경우 추가하지 않고 건너뜀
                current_text.append(item["content"])
            elif item["type"] != "text":
                if current_text:
                    result.append({"type": "text", "content": current_text})
                    current_text = []
                result.append(item)
                
        if current_text:
            result.append({"type": "text", "content": current_text})
        
        return result
   
   
    def caption_ (self,tbl):
            text = ""
            text_list = []
            for cation in tbl.find_all(self.tag_dic["caption"]) :  
                for run in cation.find_all(self.tag_dic["run"]):
                        t = run.find(self.tag_dic["t"])
                        if t == None : 
                            continue
                        else :
                            if t.text is not None:
                                a = t.text.replace('\n', "")
                                a = a.replace(" ","" )
                                if a  == '' :
                                    continue
                            elif t.text is None:
                                continue 
                            text = t.text 
                            text_list.append(text)
            if text_list:
                data = {
                    "type": "caption",
                    "content": text_list
                }
                self.obj_list.append(data)
           
            

          
         
if __name__ == "__main__" :
    
    px = Parsing() 
    hwpx_file,file_name = px.hwpx_parser()
    i = False 
    i = px.get_xml(hwpx_file)
    # 성공적으로 파일을 읽어왔다면 i가 True가 됨
    result = px.add(px.obj_list)
    if i :
        with open (f"{file_name}.json","w", encoding="utf-8") as f:
            json.dump(result,f,ensure_ascii=False, indent=4)

    

    
    

