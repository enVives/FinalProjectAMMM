import yaml
import random
import numpy as np
import sys
import os

class InstanceGenerator:

    def __init__(self,config):
        self.config = config

    def run(self):
        n = self.config["N"]
        p = []
        e = []
        t = 0
        total_profit = 0

        e = np.minimum(np.random.geometric(0.4, n), 10) #maximum 10 energy

        for i in range(n):
            profit = random.randint(1,9)
            total_profit += profit
            p.append(profit)

        t = round(self.config["T"] * total_profit)

        dir_list = os.listdir("InstanceGeneration/instances/")
        filename = "instance."+str(len(dir_list))
        
        p_str = " ".join(map(str, p))
        e_str = " ".join(map(str, e.tolist()))


        with open("InstanceGeneration/instances/"+filename+".dat","w",encoding="utf-8") as file:
            file.write("\n")
            file.write("N = "+str(n)+";\n")
            file.write("L = "+str(self.config["L"])+";\n")
            file.write("U = "+str(self.config["U"])+";\n")
            file.write("T = "+str(t)+";\n")
            file.write("\n")
            file.write("P = ["+p_str+"];\n")
            file.write("E = ["+e_str+"];")
        return

if __name__ == '__main__':
    with open("InstanceGeneration/config.yaml", "r", encoding="utf-8") as file:
            config = yaml.safe_load(file)

    generator = InstanceGenerator(config)
    sys.exit(generator.run())