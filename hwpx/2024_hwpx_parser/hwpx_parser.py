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


class print_xml :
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
        self.extract_path = ""
        self.json_path = ""
        self.section_num = 0
        
    def hwpx_parser(self):
        # 명령행 인자가 올바르게 전달되었는지 확인
        if len(sys.argv) == 1:
            sys.exit(1)
        elif len(sys.argv) == 2 :
            input_file = sys.argv[1]
            input_file_path = os.path.abspath(input_file)
            if not os.path.exists(input_file):
                print(f"파일 {input_file}이(가) 존재하지 않습니다.")
                sys.exit(1)
                            
            hwpx_file_name = os.path.splitext(input_file)[0]
            return (input_file_path, hwpx_file_name)
        elif len (sys.argv) == 3 :
            input_file = sys.argv[1]
            input_file_path = os.path.abspath(input_file)
            json_file = sys.argv[2]
            json_file_path = os.path.abspath(json_file)      
            # 입력 파일이 존재하는지 확인
            if not os.path.exists(input_file):
                print(f"파일 {input_file}이(가) 존재하지 않습니다.")
                sys.exit(1)
                if not os.path.exists(json_file):
                    print(f"파일 {json_file}이(가) 존재하지 않습니다.")
                    sys.exit(1)
                
            hwpx_file_name = os.path.splitext(input_file)[0]
            json_file_name = os.path.splitext(json_file)[0]
            return (input_file_path,hwpx_file_name,json_file_path,json_file_name)

    
        
    def get_xml (self,hwpx_file,file_name,json_file_path=None,json_file_name=None):

        # .hwpx 파일을 .zip으로 복사하고 압축 해제
        zip_file = hwpx_file.replace(".hwpx",".zip")
        shutil.copy(hwpx_file, zip_file) 
        self.extract_path = os.path.join(os.path.dirname(zip_file),f"{file_name}_zip")
        self.json_path =  os.path.join(os.path.dirname(zip_file),f"{file_name}_json")
        with zipfile.ZipFile(zip_file,'r') as zf:
            zf.extractall(self.extract_path)
       
        # section XML 파일 번호 찾기

        while True:
            file_name = os.path.join(self.extract_path,"Contents",f"section{self.section_num}.xml")
            if os.path.exists(file_name):
                self.section_num += 1 
            else:
                break  
        os.makedirs(self.json_path, exist_ok=True)
        # 각 section XML 파일을 처리
        for i in range(self.section_num):
            xml_file_path = os.path.join(self.extract_path,"Contents",f"section{i}.xml")
            self.add_id(xml_file_path)
            #input()
            data_file = open(xml_file_path,'r',encoding='utf-8')
            soup = BeautifulSoup(data_file,"xml")
            self.parsing(soup,self.extract_path)
            #result = self.add(self.obj_list)
            if json_file_path is None :
                print("#")
                with open (os.path.join(self.json_path,f"section{i}.json"),"w", encoding="utf-8") as f:
                    json.dump(self.obj_list,f,ensure_ascii=False, indent=4)
            
            '''
            #xml 원본 파일 텍스트 파일로 출력
            #root = etree.fromstring(xml_content.encode('utf-8'))
            #pretty_xml = etree.tostring(root, pretty_print=True, encoding="utf-8").decode("utf-8")
            pretty_xml = parseString(str(soup)).toprettyxml(indent="    ")
            with open(f"output{i}.txt", "w",encoding='utf-8') as file:
                file.write(pretty_xml)
                #file.write(str(soup))
            exit()
            '''
       
    def to_hwpx (self,file_name= "/Users/iyena/hwpx_parser/hwpx/test"):
        output_hwpx = file_name+".hwpx"
        zip_filename = output_hwpx.replace('.hwpx', '.zip')  # 임시 ZIP 파일명
        file_list = []
        for root, _, files in os.walk(self.extract_path):
            for file in files:
                file_path = os.path.abspath(os.path.join(root, file))
                file_list.append((file_path, os.path.relpath(file_path, self.extract_path)))  # 상대 경로 저장

        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for abs_path, rel_path in file_list:
                if os.path.exists(abs_path):
                    zipf.write(abs_path, arcname=rel_path)  
        '''
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in file_list:
                if os.path.exists(file_path):
                    zipf.write(file_path, os.path.basename(file_path))  # 원본 파일명을 유지
    
        '''
        # 확장자 변경 (ZIP → HWPX)
        os.rename(zip_filename, output_hwpx)
        print(f"✅ {zip_filename} → {output_hwpx} 이름 변경 완료!")

    
    def update_xml_with_json(self,json_path):
        
        json_file_list = []
        for root, _, files in os.walk(json_path):
            for file in files:
                file_path = os.path.abspath(os.path.join(root, file))
                json_file_list.append(file_path)
        # XML 파일 읽기
        for i in range(self.section_num) :
            xml_file_path = os.path.join(self.extract_path,"Contents",f"section{i}.xml")
            with open(xml_file_path, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f, 'xml')
            with open(json_file_list[i], 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            last_run_tag = None  # 마지막 run 태그 저장
        
            for run_tag in soup.find_all(self.tag_dic['run']):
                xml_run_id = run_tag.get("id")
                
                for data in json_data:
                    json_run_id = data.get("id")
                    json_content = data.get("content")
                    #print(json_content)
                    #print(json_run_id)
                    #print(run_tag)
                    #input()
                    if xml_run_id == json_run_id  : 
                        
                        if 'text' in data['type'] and len(json_content) >0:
                            text_tag = run_tag.find(self.tag_dic["t"])
                            if text_tag :
                                text_tag.string= json_content[0]  # 기존 텍스트 업데이트
                            else:
                                if len(json_content) >0:
                                    new_text = soup.new_tag(self.tag_dic["t"])
                                    new_text.string= json_content[0]
                                    run_tag.append(new_text)
          
                        elif 'table' in data['type'] and len(json_content) >0 :
                    
                            for tbl in run_tag.find_all(self.tag_dic["tbl"],recursive=False):
                                # 캡션이 있으면 caption_() 함수 호출
                                if tbl.find(self.tag_dic["caption"]):
                                    self.caption_(tbl)
                                for tr in tbl.find_all(self.tag_dic["tr"]) :
                                    colnum = len(tr.find_all(self.tag_dic["sublist"]))   
                                    for tc in tr.find_all(self.tag_dic["tc"]):
                                        # 셀의 위치 정보 가져오기
                                        for i, run in enumerate(tc.find_all(self.tag_dic["run"])):
                                            addr = tc.find_all(self.tag_dic["cellAddr"])[-1]
                                            col = addr.get(self.tag_dic["colAddr"])
                                            row = addr.get(self.tag_dic["rowAddr"])
                               
                                            t = run.find(self.tag_dic["t"])
                                            if t == None :
                                                new_tag = soup.new_tag('hp:t') 
                                                new_tag.string = ""# 특정 부모 태그 찾기 
                                                run.append(new_tag)
                                                t = new_tag
                                            
                                            if len(json_content[int(row)][int(col)]) > 0 and i < len(json_content[int(row)][int(col)]) and type(json_content[int(row)][int(col)][i]) != dict :
                                                print(json_content[int(row)][int(col)][i])
                                                print(json_content[int(row)][int(col)])
                                                
                                                t.string = json_content[int(row)][int(col)][i]
                                            
                        
                        '''
                        elif 'image' in data['type']:
                            image_tag = run_tag.find(self.tag_dic["img"])
                            if image_tag:
                                image_tag['imagePath'] = json_content  # 이미지 경로 업데이트
                        '''
                    else : 
                        continue
                        last_run_tag = run_tag  # 마지막 run 태그 찾기
                        
                        if run_tag:
                            pass
                        else:
                            # 기존 id가 있으면 수정
                            if 'text' in data['type']:
                                text_tag = run_tag.find(self.tag_dic["t"])
                                if text_tag:
                                    text_tag.string = content[0]  # 기존 텍스트 업데이트
                                else:
                                    new_text = soup.new_tag(self.tag_dic["t"])
                                    new_text.string = content[0]
                                    run_tag.append(new_text)
                            elif 'image' in data['type']:
                                image_tag = run_tag.find('hp:pic')
                                if image_tag:
                                    image_tag['imagePath'] = content  # 이미지 경로 업데이트
                            elif 'caption' in data['type']:
                                caption_tag = run_tag.find('hp:pic')
                                
                            # 해당 id가 없으면 새로운 <hp:run> 추가
                            new_run = soup.new_tag('hp:run', id=run_id)
                            
                            if 'text' in data['type']:
                                new_text = soup.new_tag('hp:t')
                                new_text.string = content
                                new_run.append(new_text)
                            
                            elif 'image' in data['type']:
                                new_img = soup.new_tag('hp:pic', imagePath=content)
                                new_run.append(new_img)
                            
                            # 마지막 run 태그 아래에 추가
                            if last_run_tag:
                                last_run_tag.insert_after(new_run)
                                last_run_tag = new_run  # 마지막 태그 업데이트
                            else:
                                soup.append(new_run)

                        # JSON 데이터에서 'id'와 'content' 추출
                        for data in json_data:
                            run_id = data.get("id")
                            content = data.get("content")

                            # 해당 id를 가진 run 태그 찾기
                            run_tag = soup.find('hp:run', {'id': run_id})

                            if run_tag:
                                # 여기서 run_tag에 맞게 내용을 업데이트
                                # 예시로 텍스트를 업데이트하는 경우
                                if 'text' in data['type']:
                                    # 텍스트 수정 (필요에 따라 다른 처리 가능)
                                    run_tag.string = content[0]  # content[0]이 텍스트 리스트라면 첫 번째 항목으로
                                elif 'image' in data['type']:
                                    # 이미지를 수정할 경우 이미지 경로 등 업데이트
                                    image_tag = run_tag.find('hp:pic')
                                    if image_tag:
                                        image_tag['imagePath'] = content  # 이미지를 참조할 경로로 수정

            with open(f"{xml_file_path}", "w", encoding="utf-8") as file:
                file.write(str(soup))
        self.to_hwpx()
    
    def add_id (self,xml_file):
        with open(xml_file, "r", encoding="utf-8") as file:
            xml_content = file.read()

        # BeautifulSoup으로 XML 파싱
        soup = BeautifulSoup(xml_content, "xml")

        # <hp:run> 태그 찾기
        run_tags = soup.find_all(self.tag_dic["run"])

        # 순차적으로 id 추가
        for idx, run in enumerate(run_tags, start=1):
            run["id"] = str(idx)  # 부모 hp:run에 ID 부여
        
            # 내부 hp:run이 있다면 1-1 형식으로 부여
            inner_runs = run.find_all(self.tag_dic["run"])
            for inner_idx, inner_run in enumerate(inner_runs, start=1):
                inner_run["id"] = f"{idx}-{inner_idx}"


        # 수정된 XML을 파일로 저장
        with open(f"{xml_file}", "w", encoding="utf-8") as file:
            file.write(str(soup))
        
        return True
               
    def table(self,run_p,zip_file_path) :
        run_id = run_p.get("id") 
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
                            data = self.image(run,zip_file_path,run,False)
                            make_table[int(row)][int(col)].append(data)
                            # make_table[int(row)][int(col)].append({
                            #         "type": "image",
                            #         "content": "<image>"
                            #     } )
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
            "id" : run_id,
            "content": make_table,
        }
        # 테이블에 포함된 이미지 처리
        if run_p.find_all(self.tag_dic["pic"]):
            for pic in run_p.find_all(self.tag_dic["pic"]):
                '''
                data_img = self.image(pic,zip_file_path,run)
                if data_img != None :
                    self.obj_list.append(data_img)
                '''
                self.obj_list.append(
                                {
                                    "type": "image",
                                    "content": "<image>"
                                } )
             

             
        return data
    

    def text(self,run) :
        text_list = []
        text = ''
        run_id = run.get("id") 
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
            "id" : run_id,
            "content": text_list
        } 
        
        self.obj_list.append(data)
        
        
    def image(self,pic,zip_file_path,run,tbl_img=True) :
        
        run_id = run.get("id") 
        text = ""
        image_path = ""
        # "img" 태그를 찾고, 이미지 경로를 생성
        # binaryItemIDRef 속성을 복사하여 이미지 파일 이름을 얻음
        for hc in pic.find_all(self.tag_dic["img"]):
            text = deepcopy(hc.get('binaryItemIDRef'))
            Bindata_path = os.path.join(zip_file_path, 'BinData')  
            image_path = os.path.join(Bindata_path,text)
        


        if image_path != "":  
            if tbl_img != True :
                data = {
                    "type": "image",
                    "content": image_path
                }
            else :
                data = {
                    "type": "image",
                    "id" : run_id,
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
                        data = self.image(pic,zip_file_path,run)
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
            run_id = -1
            text_list = []
            for cation in tbl.find_all(self.tag_dic["caption"]) :  
                for run in cation.find_all(self.tag_dic["run"]):
                        run_id = run.get("id") 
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
                    "id" : run_id,
                    "content": text_list
                }
                self.obj_list.append(data)
           
            

          
         
if __name__ == "__main__" :
    
    px = print_xml() 
    argv = px.hwpx_parser()
    i = False 
    # 성공적으로 파일을 읽어왔다면 i가 True가 됨
    
    i = px.get_xml(*argv)
    print(*argv)
    if len(argv) == 4 :
        px.update_xml_with_json(argv[2])
    
    

    

    
    

