import sys
import yaml

class Main:

    def __init__(self, config):
        self.config = config

    def run(self):
        try:
            algorithm = self.config["solver"]
            if algorithm == "Greedy":
                if self.config["localSearch"]:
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