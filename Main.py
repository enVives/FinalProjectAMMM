import sys
import yaml
from localSearchN3 import localSearch

class Main:

    def __init__(self, config):
        self.config = config

    def run(self):
        try:
            algorithm = self.config["solver"]
            if algorithm == "Greedy":
                if self.config["localSearch"]:
                    solver = localSearch(self.config) #solució de prova
                    solver.solve()
                    return
                else:
                    return
            else: #GRASP CASE
                return
        except Exception as e:
            print('Exception:', e)
            return 1


if __name__ == '__main__':

    with open("config.yaml", "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    main = Main(config)
    sys.exit(main.run())