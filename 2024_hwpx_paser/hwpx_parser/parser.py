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
import sys


class print_xml:
    def __init__(self):
        self.obj_list = []
        self.tag_dic = {
            "hs_sec": "hs:sec",
            "hp_tr": "hp:tr",
            "hp_cellAddr": "hp:cellAddr",
            "hp_sublist": "hp:subList",
            "hp_tc": "hp:tc",
            "hp_run": "hp:run",
            "hp_t": "hp:t",
            "hc_img": "hc:img",
            "hp_tbl": "hp:tbl",
            "hp_p": "hp:p",
            "hp_pic": "hp:pic",
            "hp_cellSpan": "hp:cellSpan",
            "colAddr": "colAddr",
            "rowAddr": "rowAddr",
            "colSpan": "colSpan",
            "rowSpan": "rowSpan",
            "hp_caption": "hp:caption",
            "hp_equation": "hp:equation",
            "hp_script": "hp:script",
            "tbl" : "tbl",
            "pic" : "pic",
            "t" : "t",
            "caption" : "caption",
            "equation" : "equation",
            "drawText" : "hp:drawText"
        }

    def get_xml(self, hwpx_file):
        zip_file = hwpx_file.replace(".hwpx", ".zip")
        shutil.copy(hwpx_file, zip_file)
        extract_path = os.path.join(os.path.dirname(zip_file), "zip_file")
        with zipfile.ZipFile(zip_file, "r") as zf:
            zf.extractall(extract_path)

        i = 0
        section_num = []
        while True:
            file_name = os.path.join(extract_path, "Contents", f"section{i}.xml")
            if os.path.exists(file_name):
                section_num.append(i)
            else:
                break
            i += 1

        for i in range(section_num[-1] + 1):
            xml_file_path = os.path.join(extract_path, "Contents", f"section{i}.xml")
            data_file = open(xml_file_path, "r", encoding="utf-8")
            soup = BeautifulSoup(data_file, "xml")
            for sec in soup.find_all(self.tag_dic["hs_sec"]):
                for tag_p in sec.findChildren(self.tag_dic["hp_p"], recursive=False):
                    for run in tag_p.findChildren(self.tag_dic["hp_run"], recursive=False):
                        self.parsing(run, extract_path)
                
            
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

    def table(self, tbl, zip_file_path):
        max = 0
        for i in tbl.find_all(self.tag_dic["hp_tr"]):
            for j in i.find_all(self.tag_dic["hp_cellAddr"]):
                col_ = j.get(self.tag_dic["colAddr"])
                col_ = int(col_)
                if max > col_:
                    max = max
                else:
                    max = col_
        colnum = max
        rownum = len(tbl.find_all(self.tag_dic["hp_tr"]))
        make_table = np.empty((int(rownum), colnum + 1), dtype=object)
        for i in range(int(rownum)):
            for j in range(colnum + 1):
                make_table[i, j] = []
        make_table = make_table.tolist()
        col = 0
        row = 0
       
        
        for tbl_tag in tbl.find_all(self.tag_dic["hp_tr"], recursive=False):
            colnum = len(tbl_tag.find_all(self.tag_dic["hp_sublist"]))
           
            for tc in tbl_tag.find_all(self.tag_dic["hp_tc"]):
                text = ""
                for run in tc.find_all(self.tag_dic["hp_run"]):
                    addr = tc.find_all(self.tag_dic["hp_cellAddr"])[-1]
                    col = addr.get(self.tag_dic["colAddr"])
                    row = addr.get(self.tag_dic["rowAddr"])
                    t = run.find(self.tag_dic["hp_t"])
    
                    if run.find_all(self.tag_dic["hp_equation"]):
                        data = self.equation(run.find(self.tag_dic["hp_equation"]))
                        make_table[int(row)][int(col)].append(data)
    
                    if run.find_all(self.tag_dic["hp_pic"]):
                        data = self.image(run, zip_file_path, False)
                        make_table[int(row)][int(col)].append(data)
                    if t is None:
                        continue
                    else:
                        if t.text is not None:
                            a = t.text.replace("\n", "")
                            a = a.replace(" ", "")
                            if a == "":
                                continue
                        elif t.text is None:
                            continue
                        if run.find(self.tag_dic["hp_tbl"]):
                            data = self.table(run, zip_file_path)
                            make_table[int(row)][int(col)].append(data)
                        span = tc.find(self.tag_dic["hp_cellSpan"])
                        colSpan = span.get(self.tag_dic["colSpan"])
                        rowSpan = span.get(self.tag_dic["rowSpan"])
                        if rowSpan != "1":
                            for i in range(0, int(rowSpan)):
                                make_table[int(row) + i][int(col)].append(t.text)
                        else:
                            make_table[int(row)][int(col)].append(t.text)
      
                

        data = {
            "type": "table",
            "content": make_table,
        }
        if tbl.find_all(self.tag_dic["hp_pic"]):
            for pic in tbl.find_all(self.tag_dic["hp_pic"]):
                data_img = self.image(pic, zip_file_path)
                if data_img is not None:
                    self.obj_list.append(data_img)
        return data

    def text(self, t):
        text_list = []
        text = ""

        if t.text is not None :
            a = t.text.replace("\n", "")
            a = a.replace(" ", "")
            if a == "" :
                return
        else :
            return
        text += "".join(t.stripped_strings)
        
        t.decompose()
        if text.strip():
            text_list.append(text)
            
        data = {
            "type": "text",
            "content": text_list,
        }
        self.obj_list.append(data)

    def image(self, pic, zip_file_path, tbl_img=True):
        text = ""
        image_path = ""
        
        for hc in pic.find_all(self.tag_dic["hc_img"]):
            text = deepcopy(hc.get("binaryItemIDRef"))
            Bindata_path = os.path.join(zip_file_path, "BinData")
            image_path = os.path.join(Bindata_path, text)
        if image_path != "":
            data = {
                "type": "image",
                "content": image_path,
            }

            return data

    def equation(self, equation):
        
        script = [equation.find(self.tag_dic["hp_script"]).text]
        data = {
                "type": "equation",
                "content": script,
            }
        
        return data

    def parsing(self, run, zip_file_path):
        for tag in run.findChildren(recursive=False) :
            if tag.name == self.tag_dic["tbl"]:
                data = self.table(tag, zip_file_path)
                self.obj_list.append(data)
            elif tag.name == self.tag_dic["pic"]:
                data = self.image(tag, zip_file_path)
                if data is not None:
                    self.obj_list.append(data)
            elif tag.name == self.tag_dic["t"] :
                self.text(tag)
            elif tag.name == self.tag_dic["caption"]:
                self.caption(tag)
            elif tag.name == self.tag_dic["equation"]:
                data = self.equation(tag)
                self.obj_list.append(data)
            else :
                self.parsing(tag,zip_file_path)
                    
                

    def add(self, list):
        result = []
        current_text = []
        for item in list:
            if item["type"] == "text" :
                if not item["content"] or item["content"] == [[]]:
                    continue
                current_text.append(item["content"])
            else:
                if current_text:
                    result.append({"type": "text", "content": current_text})
                    current_text = []
                result.append(item)
        if current_text:
            result.append({"type": "text", "content": current_text})
        return result


    def caption_(self, tbl):
        text = ""
        text_list = []
        for caption in tbl.find_all(self.tag_dic["hp_caption"]):
            for run in caption.find_all(self.tag_dic["hp_run"]):
                t = run.find(self.tag_dic["hp_t"])
                
                if t is None:
                    continue
                else:
                    if t.text is not None:
                        a = t.text.replace("\n", "")
                        a = a.replace(" ", "")
                        if a == "":
                            continue
                    elif t.text is None:
                        continue
                    text = t.text
                    text_list.append(text)
        if text_list:
            data = {
                "type": "caption",
                "content": text_list,
            }
            self.obj_list.append(data)


    def parser(self,file_path,save_path):
        input_file_path = os.path.abspath(file_path)

        # 입력 파일이 존재하는지 확인
        if not os.path.exists(file_path):
            print(f"파일 {file_path}이(가) 존재하지 않습니다.")
            sys.exit(1)
        file_name = os.path.splitext(os.path.basename(file_path))[0]
        # 저장 경로가 유효한지 확인
        if not os.path.exists(save_path):
            print(f"저장 경로 {save_path}이(가) 존재하지 않습니다.")
            sys.exit(1)

    
        i = False 
        i = self.get_xml(input_file_path)
        result = self.add(self.obj_list)
        
        if i :
            output_file_path = os.path.join(save_path, f"{file_name}.json")
        
            with open (output_file_path,"w", encoding="utf-8") as f:
                json.dump(result,f,ensure_ascii=False, indent=4)
                print(f"결과가 {output_file_path}에 저장되었습니다.")

                
            
   

          
         
if __name__ == "__main__" :
    px = print_xml()
    px.parser("", '')
    # if len(sys.argv) != 2:
    #     sys.exit(1)
    # input_file = sys.argv[1]
    # input_file_path = os.path.abspath(input_file)

    # # 입력 파일이 존재하는지 확인
    # if not os.path.exists(input_file):
    #     print(f"파일 {input_file}이(가) 존재하지 않습니다.")
    #     sys.exit(1)
        
    # file_name = os.path.splitext(input_file)[0]
    
    # i = False 
    # i = px.get_xml(input_file_path)
    # result = px.add(px.obj_list)
    # if i :
    #     with open (f"{file_name}.json","w", encoding="utf-8") as f:
    #         json.dump(result,f,ensure_ascii=False, indent=4)


    

    
    

