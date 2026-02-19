import xml.etree.ElementTree as ET

def convert_xml_to_txt(xml_file, txt_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()

    with open(txt_file, 'w') as file:
        for obj in root.findall('object'):
            name = obj.find('name').text
            bndbox = obj.find('bndbox')
            xmin = bndbox.find('xmin').text
            ymin = bndbox.find('ymin').text
            xmax = bndbox.find('xmax').text
            ymax = bndbox.find('ymax').text

            line = f"{name} {xmin} {ymin} {xmax} {ymax}\n"
            file.write(line)

# XML 파일을 label.txt로 변환
convert_xml_to_txt('received_image_10.xml', '10.txt')
