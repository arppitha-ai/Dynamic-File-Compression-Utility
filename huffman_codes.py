def generate_codes(node, current_code="", codes=None):

    if codes is None:
        codes = {}

    if node is None:
        return codes

    if node.char is not None:
        codes[node.char] = current_code

    generate_codes(node.left, current_code + "0", codes)

    generate_codes(node.right, current_code + "1", codes)

    return codes