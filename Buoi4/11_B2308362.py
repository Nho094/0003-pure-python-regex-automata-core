# # 1. Viết hàm hoán đổi 2 ký tự đầu tiên của 2 chuỗi đơn và sinh ra chuỗi mới từ 2 chuỗi kết quả (cách nhau bằng khoảng trắng).

# a1 = input("Nhap chuoi thu nhat: ")
# b1 = input("Nhap chuoi thu hai: ")

# def swap2(a, b):
#     a_new = a[:2] + b[2:] 
#     b_new = b[:2] + a[2:]

#     print(f"{a_new} {b_new}")

# swap2(a1, b1)

# # 2. Viết hàm loại bỏ các ký tự tại vị trí index chẵn của một chuỗi cho trước
# a2 = input("Nhap chuoi: ")
# def eliminate_index(a):
#     print(a[1::2])
# eliminate_index(a2)

# #3. Viết hàm đếm số lần xuất hiện của các từ trong câu
# a3 = input("Nhap cau: ")
# def count_word(a):
#     L = []
#     k = ""
#     for i in  a:
#         if i!= " ":
#             k = k+i
#         else:
#             L.append(k)
#             k = ""
#     if(k!= ""):
#         L.append(k)
    
#     d = {}
#     for w in L:
#         if w in d:
#             d[w] += 1
#         else: 
#             d[w] = 1
#     print(d)

# count_word(a3)

# #4. Viết hàm mã hóa một chuỗi bằng cách dịch chuyển các ký tự sang trái 3 bước. Ví dụ: d->a, e->b, f->c
# a4 = input("Nhap chuoi: ")
# def dich_chuyen_ky_tu(a):
#     a_new_4 = ""
#     for i in a:
#         i = chr(ord(i) - 3)
#         a_new_4 += i
#     print(a_new_4)

# dich_chuyen_ky_tu(a4)

# #5. Viết hàm kiểm tra một chuỗi hợp lệ hay không? (có được sinh từ bộ chữ cái nhập) Vídụ: bộ chữ cái nhập S = {0,1,2}
# S5 = input("Nhap bo chu cai: ")
# a5 = input("Nhap chuoi: ")

# def kiem_tra_chuoi(st, S):
#     for c in st:
#         if c not in S:
#             return False
#     return True

# if kiem_tra_chuoi(a5, S5):
#     print("Chuoi hop le")
# else:
#     print("Chuoi khong hop le")

# # 6. Viết hàm chuyển một chuỗi thành danh sách
# a6 = input("Nhap chuoi: ")
# def chuyen_chuoi_thanh_danh_sach(a):
#     L = []
#     k = ""
#     for i in a:
#         if i != " ":
#             k=k+i
#         else: 
#             L.append(k)
#             k = ""
#     if(k!= ""):
#         L.append(k)

#     print(L)
# chuyen_chuoi_thanh_danh_sach(a6)

# # 7. Viết hàm in ra ký tự không lặp lại đầu tiên trong chuỗi Ví dụ:
# a7 = input("Nhap chuoi: ")
# def kiemtrakhonglaplai(a):
#     for c in a:
#         if a.count(c) == 1:
#             print("ky tu khong lap dau tien:", c)
#             break
# kiemtrakhonglaplai(a7)

# # 8. Viết hàm loại bỏ khoảng trắng trong chuỗi cho trước:
# a8 = input("Nhap chuoi: ")
# def loai_bo_khoang_trang(a):
#     return a.replace(" ", "")
# print(loai_bo_khoang_trang(a8))

# # 9. Viết hàm in ra từ được lặp lại đầu tiên trong chuỗi
# a9 = input("Nhap chuoi: ")
# def tu_lap_dau_tien(s):
#     d = set()
#     for w in s.split():
#         if w in d:
#             return w
#         d.add(w)
#     return False

# print(tu_lap_dau_tien(a9))

# # 10.Viết hàm tìm độ dài tối đa của chuỗi con gồm các số 0 liên tiếp trong chuỗi nhị phân cho trước.
# a10 = input("Nhap chuoi nhi phan: ")
# def do_dai_toi_da(a):
#     max = 0
#     dem = 0
#     for i in a:
#         if(i == '0'):
#             dem = dem+1
#         else:
#             if(max < dem):
#                 max = dem
#             dem = 0
#     if max < dem:
#         max = dem
#     return max

# print(do_dai_toi_da(a10))

# # thuc hanh buoi 2
# # Cau 1: xây dựng DFA và kiểm tra 1 chuỗi nhập từ bàn phím
# class DFA(object):
#     def __init__(self, states, alphabet, transition_function, start_state, accept_state, current_state):
#         self.states = states
#         self.alphabet = alphabet
#         self.transition_function = transition_function
#         self.start_state = start_state
#         self.accept_state = accept_state
#         self.current_state = current_state
#         return
    
#     def transition_to_state_with_input(self, input_value):
#         if((self.current_state, input_value) not in self.transition_function.keys()):
#             self.current_state = None
#             return
        
#         self.current_state = self.transition_function[(self.current_state, input_value)]
#         return

#     def in_accept_state(self):
#         return self.current_state in accept_state
    
#     def go_to_initial_state(self):
#         self.current_state = self.start_state
#         return

#     def run_with_input_list(self, input_list):
#         self.go_to_initial_state()
#         for inp in input_list:
#             self.transition_to_state_with_input(inp)
#             continue
#         return self.in_accept_state()

# L = input("Nhap chuoi can kiem tra: ")

# start_state = int(input("Nhap trang thai bat dau: "))
# accept_state = {int(input("Nhap trang thai ket thuc: "))}

# alphabet = set(input("Nhap bang chu cai(cach nhau boi spcae)): ").split())

# n = int(input("Nhập sl ham chuyen: "))

# tf = {}
# states = {start_state} | accept_state

# print("Nhap cac ham chuyen theo dang: trạng_thái ký_tự trạng_thái_mới")
# for _ in range(n):
#     s, symbol, nxt = input().split()
#     s = int(s)
#     nxt = int(nxt)

#     tf[(s, symbol)] = nxt
#     states.add(s)
#     states.add(nxt)

# current_state = None
# dfa1 = DFA(states, alphabet, tf, start_state, accept_state, current_state)

# print(dfa1.go_to_initial_state())
# print(dfa1.run_with_input_list(L))

# # Cau 2: Dựa trên DFA đã xây dựng, mở rộng xây dựng lớp NFA và kiểm tra 1 chuỗi có thuộc
# # ngôn ngữ sinh bởi NFA đã cho
# class NFA(object):
#     def __init__(self, states, alphabet, transition_function, start_state, accept_states, current_state):
#         self.states = states
#         self.alphabet = alphabet
#         self.transition_function = transition_function
#         self.start_state = start_state
#         self.accept_states = accept_states
#         self.current_states = current_state

#     def transition_to_state_with_input(self, input_value):
#         next_states = set()
#         for state in self.current_states:
#             if (state, input_value) in self.transition_function:next_states.update(self.transition_function[(state, input_value)])
#         self.current_states = next_states

#     def go_to_initial_state(self):
#         self.current_states = {self.start_state}

#     def in_accept_state(self):
#         return len(self.current_states.intersection(self.accept_states)) > 0


#     def run_with_input_list(self, input_list):
#         self.go_to_initial_state()
#         for inp in input_list:
#             self.transition_to_state_with_input(inp)
#             if len(self.current_states) == 0:
#                 return False
#         return self.in_accept_state()
    
# # dong 1: chuoi
# # dong 2: trang thai bat dau va ket thuc
# # dong 3 : bo ky tu nhap
# # dong 4: cac ham chuyen
# with open("11_B2308362_Buoi2.txt", "r", encoding="utf-8") as f:
#     lines = f.readlines()
# # L = list(lines[0].strip())  
# L = input("Nhap chuoi can kiem tra: ")

# start_state, accept_state = map(int, lines[1].split())
# accept_state = {accept_state} 

# alphabet = set(lines[2].split())

# tf = {}
# states = set()

# for line in lines[3:]:
#     s, symbol, nxt = line.split()
#     s = int(s)
#     nxt = int(nxt)
#     if (s, symbol) not in tf:
#         tf[(s, symbol)] = set()
#     tf[(s, symbol)].add(nxt)
#     states.add(s)
#     states.add(nxt)

# current_state = {start_state}
# nfa1 = NFA(states, alphabet, tf, start_state, accept_state, current_state)

# print(nfa1.go_to_initial_state())
# print(nfa1.run_with_input_list(L))

# # thuc hanh buoi 3
# # Bai tap
# #A. Đọc file txt, và xây dựng btcq để tìm và in:
# import re

# with open("11_B2308362_Buoi3.txt", "r", encoding="utf-8") as f:
#     ln = f.readlines()  

# # 1. Các dòng bắt đầu bằng ‘t’ hoặc ‘h’, và có chứa ‘re’ (sử dụng phương thức re.match())
# print("1.Các dòng bắt đầu bằng ‘t’ hoặc ‘h’, và có chứa ‘re’ (sử dụng phương thức re.match())")
# for i in ln:
#     if(re.match('t', i, re.IGNORECASE) or re.match('h', i, re.IGNORECASE) or re.search('re', i, re.IGNORECASE)):
#         print(i)

# # 2.Các dòng có chiều dài tối thiểu 20 kí tự
# print("\n2.Các dòng có chiều dài tối thiểu 20 kí tự")
# for i in ln:
#     if(len(i) >= 20):
#         print(i)

# # 3.Các dòng kết thúc bởi cặp dấu ‘?!’
# print("\n3.Các dòng kết thúc bởi cặp dấu ‘?!’")
# for i in ln:
#     if(re.search(r'\?!', i)):
#         print(i)    

# #4. Các dòng chứa những ký tự: a, r, s, m, l (không cần liên tục)
# print("\n4.Các dòng chứa những ký tự: a, r, s, m, l (không cần liên tục)")
# for i in ln:
#     if(re.search(r'a', i) and re.search(r'r', i) and re.search(r's', i) and re.search(r'm', i) and re.search(r'l', i)):
#         print(i)

# #5. Nội dung file ko chứa các dấu ‘,’ và ‘.’
# print("\n5.Nội dung file ko chứa các dấu ‘,’ và ‘.’")
# for i in ln:
#     if(not re.search(r'\.|,', i)):
#         print(i)

# #6. Các dòng có chứa chữ “mouse”
# print("\n#6. Các dòng có chứa chữ “mouse”")
# for i in ln:
#     if(re.search("mouse", i)):
#         print(i)

# #7. Các từ có số chữ ‘a’ bất kỳ và theo sau bởi ‘b’
# print("\n#7. Các từ có số chữ ‘a’ bất kỳ và theo sau bởi ‘b’")
# for i in ln:
#     print(re.findall(r'\w*a*b\w*', i))

# #8. Domain địa chỉ mail (ví dụ: abc@gmail.com, in gmail.com )
# print("\n8. Domain địa chỉ mail (ví dụ: abc@gmail.com, in gmail.com )")
# for i in ln:
#     print(re.findall(r'@([\w.-]+)', i))

# #9. Nội dung giữa cặp tag <head> </head> (gợi ý: sử dụng open và read để mở và đọc file)
# print("\nNội dung giữa cặp tag <head> </head> (gợi ý: sử dụng open và read để mở và đọc file)")
# with open("index.html", "r", encoding="utf-8") as f:
#     html = f.read()
# kq = re.findall(r'<head>(.*?)</head>', html, re.DOTALL)
# for i in kq:
#     print(i.strip())

# # B. Viết chương trình kiểm tra một câu có đúng cú pháp hay không?
# #1. Câu được bắt đầu bằng ký tự in hoa, theo sau bởi ký tự thường
# print("1. Câu được bắt đầu bằng ký tự in hoa, theo sau bởi ký tự thường")

# s1 = input("nhap cau: ")
# if re.match(r'^[A-Z][a-z]', s1):
#     print("True")
# else:
#     print("False")

# # 2. Kết thúc bằng dấu chấm hoặc sau một ký tự in hoa
# print("2. Kết thúc bằng dấu chấm hoặc sau một ký tự in hoa")
# s2 = input("nhap cau: ")
# if re.search(r'.*(\.|[A-Z])$', s2):
#     print(True)
# else:
#     print(False)

# # 3. Các từ cách nhau bằng một khoảng trắng, không chấp nhận nhiều hơn 1 khoảng trắng liên tiếp
# print("3. Các từ cách nhau bằng một khoảng trắng, không chấp nhận nhiều hơn 1 khoảng trắng liên tiếp")
# s3 = input("nhap cau: ")
# if not re.search(r' {2,}', s3):
#     print("True")
# else:
#     print("False")

# # 4. Không tồn tại hai ký tự liên tiếp viết hoa
# print("4. Không tồn tại hai ký tự liên tiếp viết hoa")
# s = input("nhap cau: ")
# if not re.search(r'[A-Z]{2}', s):
#     print("True")
# else:
#     print("Flase")

# # C. Viết chương trình in ra các từ thỏa một trong các trường hợp sau:
# # 1. Các từ có chứa các ký tự thường ‘a-z’ và số từ ‘0-9’
# print("1.1. Các từ có chứa các ký tự thường ‘a-z’ và số từ ‘0-9’")
# a1 = input("nhap cau: ")
# print(re.findall(r'\b[a-z0-9]+\b', a1))

# # 2. Các từ có chứa ký tự ‘a’ theo sau bởi b (b xuất hiện ít nhất 0 lần)
# print("2. Các từ có chứa ký tự ‘a’ theo sau bởi b (b xuất hiện ít nhất 0 lần)")
# a2 = input("nhap cau: ")
# print(re.findall(r'\w*a+b*\w*', a2))

# #3. Các từ bắt đầu bằng ‘a’, theo sau là ký tự bất kỳ và kết thúc bằng ‘b’
# print("3. Các từ bắt đầu bằng ‘a’, theo sau là ký tự bất kỳ và kết thúc bằng ‘b’")
# a3 = input("nhap cau: ")
# print(re.findall(r'a+\w*b', a3))

# # 4. Các từ chỉ chứa ký tự thường ‘a-z’ và ‘_’
# print("4. Các từ chỉ chứa ký tự thường ‘a-z’ và ‘_’")
# a4 = input("nhap cau:  ")
# print(re.findall(r'\b[a-z_]+\b', a4))

# # 5. Các từ có chiều dài là 5
# print("5. Các từ có chiều dài là 5")
# a5 = input("nhap cua: ")
# print(re.findall(r'\b\w{5}\b', a5))

# # 6. Các từ có chứa ký tự ‘h’
# print("6. Các từ có chứa ký tự ‘h’")
# a6 = input("nhap chuoi: ")
# print(re.findall(r'\b\w*h\w*\b', a6))

# # 7. Các từ bắt đầu là số từ 0-9
# print("Các từ bắt đầu là số từ 0-9")
# a7 = input("nhap cau: ")
# print(re.findall(r'\b[0-9]\w*\b', a7))

# # 8. Các từ có chứa dấu ‘_’ và thay bằng khoảng trắng
# print("8. Các từ có chứa dấu ‘_’ và thay bằng khoảng trắng")
# a8 = input("nhap cau: ")
# print(re.sub(r'_', ' ', a8))

# # 9. Có chứa định dạng mm-dd-yy, và chuyển thành định dạng dd-mm-yy
# print("9. Có chứa định dạng mm-dd-yy, và chuyển thành định dạng dd-mm-yy")
# a9 = input("nhap ngay: ")
# print(re.sub(r'(\d{2})-(\d{2})-(\d{2})', r'\2-\1-\3', a9))

# # D. Sử dụng biểu thức chính quy để giải quyết bài tập ở bài thực hành số 1
# import re
# # 1. Viết hàm hoán đổi 2 ký tự đầu tiên của 2 chuỗi đơn và sinh ra chuỗi mới từ 2 chuỗi kết quả (cách nhau bằng khoảng trắng).
# a = input("Nhap chuoi 1: ")
# b = input("Nhap chuoii 2: ")

# def swap2(a, b):
#     print(b[:2] + a[2:], a[:2] + b[2:])
# swap2(a, b)

# # 2. Viết hàm loại bỏ các ký tự tại vị trí index chẵn của một chuỗi cho trước
# s = input("Nhap chuoi: ")
# print(re.sub(r'(.)(.?)', r'\2', s))

# #3. Viết hàm đếm số lần xuất hiện của các từ trong câu
# s = input("Nhap cau: ")
# words = re.findall(r'\b\w+\b', s)
# d = {}
# for w in words:
#     d[w] = d.get(w, 0) + 1
# print(d)

# #4. Viết hàm mã hóa một chuỗi bằng cách dịch chuyển các ký tự sang trái 3 bước. Ví dụ: d->a, e->b, f->c
# s = input("Nhap chuoi: ")

# def caesar(text):
#     kq = ""
#     for c in text:
#         if re.match(r'[a-z]', c):
#             kq += chr((ord(c)-ord('a')-3)%26 + ord('a'))
#         elif re.match(r'[A-Z]', c):
#             kq += chr((ord(c)-ord('A')-3)%26 + ord('A'))
#         else:
#             kq += c
#     return kq

# print(caesar(s))

# #5. Viết hàm kiểm tra một chuỗi hợp lệ hay không? (có được sinh từ bộ chữ cái nhập) Vídụ: bộ chữ cái nhập S = {0,1,2}
# S = input("Nhap bo chu cai: ")
# st = input("Nhap chuoi: ")

# pattern = "^[" + re.escape(S) + "]+$"

# if re.fullmatch(pattern, st):
#     print("Chuoi hop le")
# else:
#     print("Chuoi ko hop le")


# # 6. Viết hàm chuyển một chuỗi thành danh sách
# s = input("Nhap chuoi: ")
# print(re.findall(r'\S+', s))


# # 7. Viết hàm in ra ký tự không lặp lại đầu tiên trong chuỗi Ví dụ:

# s = input("Nhap chuoi: ")
# for c in s:
#     if len(re.findall(re.escape(c), s)) == 1:
#         print(c)
#         break


# # 8. Viết hàm loại bỏ khoảng trắng trong chuỗi cho trước:
# s = input("Nhap chuoi: ")
# print(re.sub(r'\s+', '', s))


# # 9. Viết hàm in ra từ được lặp lại đầu tiên trong chuỗi
# s = input("Nhap cau: ")
# seen = set()
# for w in re.findall(r'\b\w+\b', s):
#     if w in seen:
#         print(w)
#         break
#     seen.add(w)


# # 10.Viết hàm tìm độ dài tối đa của chuỗi con gồm các số 0 liên tiếp trong chuỗi nhị phân cho trước.
# s = input("Nhap chuoi nhi phan: ")
# ds = re.findall(r'0+', s)

# if ds:
#     print(max(len(x) for x in ds))
# else:
#     print(0)

# Thuc hanh buoi 4
    
# 1. Kiểm tra văn phạm tuyến tính trái/ tuyến tính phải (Gợi ý: đọc file lưu cấu trúc của văn
# phạm đã ch, và kiểm tra)
import re

with open("11_B2308362_Buoi4.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()

left = True
right = True
for line in lines:
    line = line.strip()
    if not line:
        continue
    left_side, right_side = line.split("->")
    left_side = left_side.strip()
    right_side = right_side.strip()
    productions = right_side.split("|")
    for p in productions:
        if p == "ε":
            continue
        elif re.fullmatch(r"[a-z]", p):
            continue
        elif re.fullmatch(r"[a-z][A-Z]", p):
            left = False
        elif re.fullmatch(r"[A-Z][a-z]", p):
            right = False
        else:
            left = False
            right = False

if left:
    print("Van pham tuyen tinh trai")
elif right:
    print("Van pham tuyen tinh phai")
else:
    print("Khong phai van pham tuyen tinh")

# 2. Kiểm tra văn phạm chính quy.

left = True
right = True
for line in lines:
    line = line.replace(" ", "").strip()
    if not line:
        continue
    left_side, right_side = line.split("->")
    if not re.fullmatch(r"[A-Z]", left_side):
        print("Khong phai van pham chinh quy")
        exit()
    productions = right_side.split("|")
    for p in productions:
        if p == "ε":
            continue
        elif re.fullmatch(r"[a-z]", p):
            continue
        elif re.fullmatch(r"[a-z][A-Z]", p):
            left = False
        elif re.fullmatch(r"[A-Z][a-z]", p):
            right = False

        else:
            left = False
            right = False

if left or right:
    print("Van pham chinh quy")
else:
    print("Khong phai van pham chinh quy")

# 3. Kiểm tra chuỗi nhập có thuộc văn phạm đã cho hay không?
transition = {}
states = set()
start_state = "S"
accept_state = "F"     

states.add(start_state)
states.add(accept_state)

for line in lines:
    line = line.replace(" ", "").strip()
    left, right = line.split("->")
    states.add(left)
    for p in right.split("|"):
        # A -> aB
        if re.fullmatch(r"[a-z][A-Z]", p):
            terminal = p[0]
            nxt = p[1]
            transition.setdefault((left, terminal), set()).add(nxt)
            states.add(nxt)
        elif re.fullmatch(r"[a-z]", p):
            transition.setdefault((left, p), set()).add(accept_state)
        elif p == "ε":

            transition.setdefault((left, ""), set()).add(accept_state)

s = input("Nhap chuoi: ")
current = {start_state}
for c in s:
    nxt = set()
    for st in current:
        if (st, c) in transition:
            nxt.update(transition[(st, c)])
    current = nxt

if accept_state in current:
    print("Chuoi thuoc van pham")
else:
    print("Chuoi khong thuoc van pham")