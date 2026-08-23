import argparse



parser = argparse.ArgumentParser()

parser.add_argument("--name", default="hamza")
parser.add_argument("--age", default="21")


args = parser.parse_args()

print(args.name, args.age)
