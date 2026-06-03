def read_file(filepath):

    with open(filepath, "r") as file:
        return file.read()


def save_file(filepath, data):

    with open(filepath, "w") as file:
        file.write(data)