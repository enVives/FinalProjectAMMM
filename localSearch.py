import yaml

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

        print(self.input)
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

        print(self.s)





    def greedy_construction(self):
        return

    def task_exchange(self):
        return
    def solve(self):
        # print(self.input)
        # print(self.solution)
        return