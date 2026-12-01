import re

# Khao sat vi du
#Sử dụng findall() để tìm các từ thỏa biểu thức chính quy:
wood = "How much wood would a woodchuck chuck if a woodchuck could chuck wood?"
print(re.findall(r'wo\w+', wood))
print(re.findall(r'o+', wood))
print(re.search('wood', wood))

foo = 'This and that and those'
print(re.findall(r'th\w+', foo))
print(re.findall(r'th\w+', foo, re.IGNORECASE))

# Thay thế tất cả các chuỗi thỏa biểu thức chính quy sử dụng phương thức re.sub()
print("---")
print(re.sub(r'[aeoui]+', '-', wood))

#Phương thức re.compile()
print("---")
myre = re.compile(r'\w+ou\w+')
print(myre.findall(wood))
print(myre.findall('Colorless green ideas sleep furiously'))
print(myre.findall('The thirty-three thievies thought that they thrilled the throne throughout Thursday.'))

#Kiểm tra một chuỗi có chứa btcq hay không?
print("---")
print(re.search(r'e+', 'Colorless green ideas sleep furiously'))
print(re.search(r'e+', wood))

# --------------
# Bai tap
#A. Đọc file txt, và xây dựng btcq để tìm và in:
with open("11_B2308362.txt", "r", encoding="utf-8") as f:
    ln = f.readlines()  

# 1. Các dòng bắt đầu bằng ‘t’ hoặc ‘h’, và có chứa ‘re’ (sử dụng phương thức re.match())
print("1.Các dòng bắt đầu bằng ‘t’ hoặc ‘h’, và có chứa ‘re’ (sử dụng phương thức re.match())")
for i in ln:
    if(re.match('t', i, re.IGNORECASE) or re.match('h', i, re.IGNORECASE) or re.search('re', i, re.IGNORECASE)):
        print(i)

# 2.Các dòng có chiều dài tối thiểu 20 kí tự
print("\n2.Các dòng có chiều dài tối thiểu 20 kí tự")
for i in ln:
    if(len(i) >= 20):
        print(i)

# 3.Các dòng kết thúc bởi cặp dấu ‘?!’
print("\n3.Các dòng kết thúc bởi cặp dấu ‘?!’")
for i in ln:
    if(re.search(r'\?!', i)):
        print(i)    

#4. Các dòng chứa những ký tự: a, r, s, m, l (không cần liên tục)
print("\n4.Các dòng chứa những ký tự: a, r, s, m, l (không cần liên tục)")
for i in ln:
    if(re.search(r'a', i) and re.search(r'r', i) and re.search(r's', i) and re.search(r'm', i) and re.search(r'l', i)):
        print(i)

#5. Nội dung file ko chứa các dấu ‘,’ và ‘.’
print("\n5.Nội dung file ko chứa các dấu ‘,’ và ‘.’")
for i in ln:
    if(not re.search(r'\.|,', i)):
        print(i)

#6. Các dòng có chứa chữ “mouse”
print("\n#6. Các dòng có chứa chữ “mouse”")
for i in ln:
    if(re.search("mouse", i)):
        print(i)

#7. Các từ có số chữ ‘a’ bất kỳ và theo sau bởi ‘b’
print("\n#7. Các từ có số chữ ‘a’ bất kỳ và theo sau bởi ‘b’")
for i in ln:
    print(re.findall(r'\w*a*b\w*', i))

#8. Domain địa chỉ mail (ví dụ: abc@gmail.com, in gmail.com )
print("\n8. Domain địa chỉ mail (ví dụ: abc@gmail.com, in gmail.com )")
for i in ln:
    print(re.findall(r'@([\w.-]+)', i))

#9. Nội dung giữa cặp tag <head> </head> (gợi ý: sử dụng open và read để mở và đọc file)
print("\nNội dung giữa cặp tag <head> </head> (gợi ý: sử dụng open và read để mở và đọc file)")
with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()
kq = re.findall(r'<head>(.*?)</head>', html, re.DOTALL)
for i in kq:
    print(i.strip())

# B. Viết chương trình kiểm tra một câu có đúng cú pháp hay không?
#1. Câu được bắt đầu bằng ký tự in hoa, theo sau bởi ký tự thường
print("1. Câu được bắt đầu bằng ký tự in hoa, theo sau bởi ký tự thường")

s1 = input("nhap cau: ")
if re.match(r'^[A-Z][a-z]', s1):
    print("True")
else:
    print("False")

# 2. Kết thúc bằng dấu chấm hoặc sau một ký tự in hoa
print("2. Kết thúc bằng dấu chấm hoặc sau một ký tự in hoa")
s2 = input("nhap cau: ")
if re.search(r'.*(\.|[A-Z])$', s2):
    print(True)
else:
    print(False)

# 3. Các từ cách nhau bằng một khoảng trắng, không chấp nhận nhiều hơn 1 khoảng trắng liên tiếp
print("3. Các từ cách nhau bằng một khoảng trắng, không chấp nhận nhiều hơn 1 khoảng trắng liên tiếp")
s3 = input("nhap cau: ")
if not re.search(r' {2,}', s3):
    print("True")
else:
    print("False")

# 4. Không tồn tại hai ký tự liên tiếp viết hoa
print("4. Không tồn tại hai ký tự liên tiếp viết hoa")
s = input("nhap cau: ")
if not re.search(r'[A-Z]{2}', s):
    print("True")
else:
    print("Flase")

# C. Viết chương trình in ra các từ thỏa một trong các trường hợp sau:
# 1. Các từ có chứa các ký tự thường ‘a-z’ và số từ ‘0-9’
print("1.1. Các từ có chứa các ký tự thường ‘a-z’ và số từ ‘0-9’")
a1 = input("nhap cau: ")
print(re.findall(r'\b[a-z0-9]+\b', a1))

# 2. Các từ có chứa ký tự ‘a’ theo sau bởi b (b xuất hiện ít nhất 0 lần)
print("2. Các từ có chứa ký tự ‘a’ theo sau bởi b (b xuất hiện ít nhất 0 lần)")
a2 = input("nhap cau: ")
print(re.findall(r'\w*a+b*\w*', a2))

#3. Các từ bắt đầu bằng ‘a’, theo sau là ký tự bất kỳ và kết thúc bằng ‘b’
print("3. Các từ bắt đầu bằng ‘a’, theo sau là ký tự bất kỳ và kết thúc bằng ‘b’")
a3 = input("nhap cau: ")
print(re.findall(r'a+\w*b', a3))

# 4. Các từ chỉ chứa ký tự thường ‘a-z’ và ‘_’
print("4. Các từ chỉ chứa ký tự thường ‘a-z’ và ‘_’")
a4 = input("nhap cau:  ")
print(re.findall(r'\b[a-z_]+\b', a4))

# 5. Các từ có chiều dài là 5
print("5. Các từ có chiều dài là 5")
a5 = input("nhap cua: ")
print(re.findall(r'\b\w{5}\b', a5))

# 6. Các từ có chứa ký tự ‘h’
print("6. Các từ có chứa ký tự ‘h’")
a6 = input("nhap chuoi: ")
print(re.findall(r'\b\w*h\w*\b', a6))

# 7. Các từ bắt đầu là số từ 0-9
print("Các từ bắt đầu là số từ 0-9")
a7 = input("nhap cau: ")
print(re.findall(r'\b[0-9]\w*\b', a7))

# 8. Các từ có chứa dấu ‘_’ và thay bằng khoảng trắng
print("8. Các từ có chứa dấu ‘_’ và thay bằng khoảng trắng")
a8 = input("nhap cau: ")
print(re.sub(r'_', ' ', a8))

# 9. Có chứa định dạng mm-dd-yy, và chuyển thành định dạng dd-mm-yy
print("9. Có chứa định dạng mm-dd-yy, và chuyển thành định dạng dd-mm-yy")
a9 = input("nhap ngay: ")
print(re.sub(r'(\d{2})-(\d{2})-(\d{2})', r'\2-\1-\3', a9))