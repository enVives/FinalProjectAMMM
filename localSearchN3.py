import yaml
import time

class localSearch():

    def __init__(self,config):

        self.config = config
        with open(self.config["inputData"], "r", encoding="utf-8") as inp:
            input_lines = inp.readlines()
        with open(self.config["solutionFile"], "r", encoding="utf-8") as inp:
            solution_lines = inp.readlines()

        self.input = {}

        for i in input_lines:
            line = i.split(";")
            if(len(line) > 1):
                key,value = line[0].split("=")

                if key[0] not in ("P", "E"):
                    self.input[key] = int(value)
                else:
                    value = list(map(int,value.strip("[] ").split(" ")))
                    self.input[key[0]] = value

        self.s = [0] * self.input['N ']

        for j in solution_lines:
            line = j.strip("\n").split(" ")
            if(len(line) > 1):
                first,last = list(map(int,line))
                first -= 1
                last -= 1
                while (first <= last):
                    self.s[first] = 1
                    first += 1

        print(self.input)


    def total_energy_profit(self, solution):
        e = 0
        p = 0

        for i in range(len(solution)):
            if solution[i] == 1:
                e += self.input['E '][i]
                p += self.input['P '][i]

        return e,p


    def is_feasible(self,neighbor):
        i = 0
        e,p = self.total_energy_profit(neighbor)

        while i < len(neighbor):
            ones = 0
            while i < len(neighbor) and neighbor[i] == 1:
                ones += 1
                i += 1

            if ones > 0:
                if ones > self.input['U '] or ones < self.input['L ']:
                    return False
            else:
                i += 1
        
        if (p < self.input['T ']):
            return False
        
        return True

    
    def task_exchange(self,ones,zeros,solution):
        aux = solution.copy()
        e_solution,p_solution = self.total_energy_profit(solution)

        for i in ones:
            for j in zeros:
                aux[i] = 0
                aux[j] = 1

                if self.input['E '][j] < self.input['E '][i]:
                    if (self.is_feasible(aux)):
                        e_neighbor, p_neighbor = self.total_energy_profit(aux)
                        if  e_neighbor < e_solution:
                            return aux

                aux[i] = 1
                aux[j] = 0
        
        return solution


    def solve(self):

        spaces = []
        tasks = []

        for i in range(len(self.s)):
            if self.s[i] == 0:
                spaces.append(i)
            else:
                tasks.append(i)

        # list1 = [1,1,1,0,0,1,1]
        # list2 = [1,1,1,1,1,1,0]

        # print(self.is_feasible(list1))
        # print(self.is_feasible(list2))

        iterations = 0
        candidate = self.s.copy()
        t,_ = self.total_energy_profit(candidate)

        while time.time() < self.config["endTime"]:

            iterations += 1
            candidate = self.task_exchange(tasks,spaces,candidate)
            e,p = self.total_energy_profit(candidate)

            if e < t:
                print(candidate)
                return