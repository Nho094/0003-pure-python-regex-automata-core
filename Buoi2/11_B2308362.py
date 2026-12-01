# # Thuc hanh buoi 2
# # Cau 1 : Đọc tất cả các dòng trong file đưa vào danh sách, đọc cả ký tự xuống dòng; 
# mỗi dòng là 1 danh sách, mỗi phần tử trong danh sách là một ký tự.
# from itertools import islice
# f = open("11_B2308362.txt", "r")
# L = f.readlines()
# f.close()
# print(L)

# for i in range(len(L)):
#     line = list(islice(L[i], len(L[i])))
#     print(line)


# # Cau 2: xây dựng Automata hữu hạn đơn định (DFA) và kiểm tra 1 chuỗi có thuộc ngôn ngữ sinh bởi DFA đã cho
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

# # dong 1: chuoi
# # dong 2: trang thai bat dau va ket thuc
# # dong 3 : bo ky tu nhap
# # dong 4: cac ham chuyen
# with open("11_B2308362.txt", "r", encoding="utf-8") as f:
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
#     tf[(s, symbol)] = nxt
#     states.add(s)
#     states.add(nxt)

# current_state = None
# dfa1 = DFA(states, alphabet, tf, start_state, accept_state, current_state)

# print(dfa1.go_to_initial_state())
# print(dfa1.run_with_input_list(L))

# Cau 3: Dựa trên DFA đã xây dựng, mở rộng xây dựng lớp NFA và kiểm tra 1 chuỗi có thuộc
# ngôn ngữ sinh bởi NFA đã cho
class NFA(object):
    def __init__(self, states, alphabet, transition_function, start_state, accept_states, current_state):
        self.states = states
        self.alphabet = alphabet
        self.transition_function = transition_function
        self.start_state = start_state
        self.accept_states = accept_states
        self.current_states = current_state

    def transition_to_state_with_input(self, input_value):
        next_states = set()
        for state in self.current_states:
            if (state, input_value) in self.transition_function:next_states.update(self.transition_function[(state, input_value)])
        self.current_states = next_states

    def go_to_initial_state(self):
        self.current_states = {self.start_state}

    def in_accept_state(self):
        return len(self.current_states.intersection(self.accept_states)) > 0


    def run_with_input_list(self, input_list):
        self.go_to_initial_state()
        for inp in input_list:
            self.transition_to_state_with_input(inp)
            if len(self.current_states) == 0:
                return False
        return self.in_accept_state()
    
# dong 1: chuoi
# dong 2: trang thai bat dau va ket thuc
# dong 3 : bo ky tu nhap
# dong 4: cac ham chuyen
with open("11_B2308362.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()
# L = list(lines[0].strip())  
L = input("Nhap chuoi can kiem tra: ")

start_state, accept_state = map(int, lines[1].split())
accept_state = {accept_state} 

alphabet = set(lines[2].split())

tf = {}
states = set()

for line in lines[3:]:
    s, symbol, nxt = line.split()
    s = int(s)
    nxt = int(nxt)
    if (s, symbol) not in tf:
        tf[(s, symbol)] = set()
    tf[(s, symbol)].add(nxt)
    states.add(s)
    states.add(nxt)

current_state = {start_state}
nfa1 = NFA(states, alphabet, tf, start_state, accept_state, current_state)

print(nfa1.go_to_initial_state())
print(nfa1.run_with_input_list(L))